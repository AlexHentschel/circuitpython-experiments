"""Build the Tutor's support package for a student's workspace: the compiled board library, the editor's stubs and sources, the scripts.

The package is the content of a student's Tutor workspace that the student does not edit (``.tutor-support/``) plus the workspace
skeleton (``.vscode/`` settings and task, the template experiment). Layout and reasoning: ``tutor-build/beta-layout-build-plan.md``.

Usage (all paths are arguments; nothing is read from the machine's own configuration):

```
python3 build_package.py --exp16 PATH_TO_EXP16_REPOSITORY --mpy-cross PATH_TO_MPY_CROSS \\
    --site-packages PATH_TO_SITE_PACKAGES --bundle-lib PATH_TO_BUNDLE_LIB OUTPUT_FOLDER
```

What it does, in order:

1. Extracts ``lib/`` of the repository at one commit with ``git archive``. The repository's working tree and checked-out branch are
   never read or changed.
2. Compiles every ``.py`` of it with ``mpy-cross -O3`` into ``.tutor-support/board-lib/`` (same relative paths), copies the
   ``.py`` sources and the ``LICENSE`` files along into ``.tutor-support/library-sources/``, and adds the prebuilt bundle ``.mpy``
   files (``--bundle-lib``, default names ``asyncio`` and ``adafruit_ticks``) to ``board-lib/`` unchanged.
3. Fills ``.tutor-support/editor-stubs/`` from the ``circuitpython-stubs`` and ``circuitpython_typing`` packages found in
   ``--site-packages`` and from the pin file of ``--board``.
4. Copies the workspace skeleton and the scripts that run on the student's machine.
5. Checks the result and writes ``.tutor-support/MANIFEST.json`` (no timestamps and no machine paths, so two builds of the same
   inputs give the same file).

Any failed check ends the run with exit code 1 and a message; the output folder is then incomplete and is not cleaned up
(build into a new folder next time). Standard library only; Python 3.9 or later.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path, PurePosixPath
from typing import Dict, List, Optional, Tuple

DEFAULT_COMMIT = "cecfb45"
DEFAULT_BOARD = "bpi_bit_s2"
DEFAULT_MAX_BOARD_LIB_KB = 450
DEFAULT_BUNDLE_NAMES = ("asyncio", "adafruit_ticks")
SUPPORT_DIR = ".tutor-support"
MANIFEST_FORMAT = 1

SCRIPT_DIR = Path(__file__).resolve().parent
PACKAGE_DRAFT_DIR = SCRIPT_DIR.parent
SKELETON_DIR = PACKAGE_DRAFT_DIR / "workspace-skeleton"
SHIPPED_SCRIPTS = ("copy_to_board.py", "new_experiment.py")

EXCLUDED_DIR_NAMES = frozenset({"__pycache__"})
EXCLUDED_FILE_NAMES = frozenset({".DS_Store", "README.md"})
EXCLUDED_FILE_SUFFIXES = (".pyc",)


class BuildError(Exception):
    """A build step or check failed; the message says what and where."""


def is_excluded(path: Path) -> bool:
    """True for a file or folder name that is never shipped: caches, Finder files, READMEs, AppleDouble sidecars."""
    name = path.name
    return (
        name in EXCLUDED_DIR_NAMES
        or name in EXCLUDED_FILE_NAMES
        or name.startswith("._")
        or name.endswith(EXCLUDED_FILE_SUFFIXES)
    )


def is_license(path: Path) -> bool:
    """True for a licence file (``LICENSE``, ``LICENSE.txt``, ...)."""
    return path.name.upper().startswith("LICENSE")


def run(command: List[str], what: str, cwd: Optional[Path] = None) -> "subprocess.CompletedProcess[bytes]":
    """Run a command and return the result, or raise BuildError with the command's own message."""
    try:
        result = subprocess.run(command, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except OSError as error:
        raise BuildError(f"{what}: cannot run {command[0]}: {error}") from error
    if result.returncode != 0:
        message = result.stderr.decode("utf-8", "replace").strip() or result.stdout.decode("utf-8", "replace").strip()
        raise BuildError(f"{what}: {' '.join(command[:3])} ... failed (exit {result.returncode}): {message}")
    return result


def sha256_of(path: Path) -> str:
    """Return the hex SHA-256 of a file's bytes."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def list_files(root: Path) -> List[Path]:
    """Return every file below ``root`` as a path relative to it, sorted by its POSIX form."""
    return sorted((p.relative_to(root) for p in root.rglob("*") if p.is_file()), key=lambda p: p.as_posix())


def prepare_output(output: Path) -> None:
    """Create the output folder; refuse one that already holds anything."""
    if output.exists():
        if not output.is_dir() or any(output.iterdir()):
            raise BuildError(f"the output folder {output} exists and is not empty; build into a new folder")
    output.mkdir(parents=True, exist_ok=True)


def extract_lib(repo: Path, commit: str, destination: Path) -> str:
    """Extract ``lib/`` of ``commit`` into ``destination`` (as ``destination/lib``) and return the full commit hash."""
    full = run(["git", "-C", str(repo), "rev-parse", "--verify", f"{commit}^{{commit}}"], "git rev-parse").stdout
    full_hash = full.decode().strip()
    archive = run(["git", "-C", str(repo), "archive", "--format=tar", full_hash, "lib"], "git archive").stdout
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        for member in tar.getmembers():
            name = PurePosixPath(member.name)
            if name.is_absolute() or ".." in name.parts:
                raise BuildError(f"git archive: unsafe path in the archive: {member.name}")
            if not (member.isfile() or member.isdir()):
                raise BuildError(f"git archive: unexpected entry type for {member.name}")
        if hasattr(tarfile, "data_filter"):
            tar.extractall(destination, filter="data")
        else:  # Python before 3.9.17: the members were checked above
            tar.extractall(destination)
    if not (destination / "lib").is_dir():
        raise BuildError(f"commit {commit} has no lib/ folder")
    return full_hash


def mpy_cross_version(mpy_cross: Path) -> str:
    """Return the first line printed by ``mpy-cross --version``."""
    out = run([str(mpy_cross), "--version"], "mpy-cross --version")
    text = (out.stdout or out.stderr).decode("utf-8", "replace").strip()
    return text.splitlines()[0] if text else "unknown"


def compile_library(lib_root: Path, mpy_cross: Path, board_lib: Path, library_sources: Path) -> Tuple[List[str], List[str]]:
    """Compile and copy the extracted library; return (compiled relative paths of the sources, skipped relative paths)."""
    sources: List[str] = []
    skipped: List[str] = []
    for rel in list_files(lib_root):
        parts = [lib_root.joinpath(*rel.parts[: i + 1]) for i in range(len(rel.parts))]
        if any(is_excluded(part) for part in parts):
            skipped.append(rel.as_posix())
            continue
        source = lib_root / rel
        if source.suffix == ".py":
            target = board_lib / rel.with_suffix(".mpy")
            target.parent.mkdir(parents=True, exist_ok=True)
            # -s embeds the library-relative name, so a board traceback shows planetx/motor.py and a rebuild gives the same bytes.
            run([str(mpy_cross), "-O3", "-s", rel.as_posix(), "-o", str(target), str(source)], f"mpy-cross {rel.as_posix()}")
            (library_sources / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, library_sources / rel)
            sources.append(rel.as_posix())
        elif is_license(rel):
            for base in (board_lib, library_sources):
                (base / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, base / rel)
        else:
            skipped.append(rel.as_posix())
    return sources, skipped


def copy_bundle(bundle_lib: Path, names: List[str], board_lib: Path) -> List[str]:
    """Copy the named prebuilt bundle entries (``.mpy`` and licence files only) into ``board_lib``; return their relative paths."""
    copied: List[str] = []
    for name in names:
        candidates = [bundle_lib / name, bundle_lib / f"{name}.mpy"]
        found = [c for c in candidates if c.exists()]
        if not found:
            raise BuildError(f"bundle entry {name!r} not found in {bundle_lib} (looked for {name}/ and {name}.mpy)")
        entry = found[0]
        files = [entry] if entry.is_file() else sorted(p for p in entry.rglob("*") if p.is_file())
        for file in files:
            rel = file.relative_to(bundle_lib)
            if any(is_excluded(Path(part)) for part in rel.parts) or not (file.suffix == ".mpy" or is_license(file)):
                continue
            target = board_lib / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(file, target)
            copied.append(rel.as_posix())
    return copied


def read_dist_version(site_packages: Path, dist_prefix: str) -> Optional[str]:
    """Return the version of the installed distribution named like ``dist_prefix`` (from its ``.dist-info`` folder name)."""
    for info in sorted(site_packages.glob(f"{dist_prefix}-*.dist-info")):
        return info.name[len(dist_prefix) + 1 : -len(".dist-info")]
    return None


def fill_editor_stubs(site_packages: Path, board: str, destination: Path) -> Tuple[str, str, int]:
    """Fill ``destination`` with the editor stubs; return (stubs version, typing version, number of stub modules)."""
    stubs_version = read_dist_version(site_packages, "circuitpython_stubs")
    if stubs_version is None:
        raise BuildError(f"no circuitpython_stubs-*.dist-info in {site_packages}")
    top_level = next(site_packages.glob("circuitpython_stubs-*.dist-info")) / "top_level.txt"
    names = sorted(
        line.strip()
        for line in top_level.read_text().splitlines()
        if line.strip().endswith("-stubs") and line.strip() != "board-stubs"
    )
    if not names:
        raise BuildError(f"{top_level} lists no <module>-stubs packages")
    for name in names:
        source = site_packages / name
        if not source.is_dir():
            raise BuildError(f"stub package {name} is listed in {top_level.name} but missing in {site_packages}")
        shutil.copytree(
            source,
            destination / name[: -len("-stubs")],
            ignore=shutil.ignore_patterns("__pycache__", ".DS_Store", "*.pyc"),
        )
    typing_source = site_packages / "circuitpython_typing"
    if not typing_source.is_dir():
        raise BuildError(f"circuitpython_typing not found in {site_packages}")
    shutil.copytree(typing_source, destination / "circuitpython_typing", ignore=shutil.ignore_patterns("__pycache__", ".DS_Store", "*.pyc"))
    pins = site_packages / "board_definitions" / board / "__init__.pyi"
    if not pins.is_file():
        raise BuildError(f"no pin file for board {board!r}: {pins} is missing")
    (destination / "board").mkdir()
    shutil.copyfile(pins, destination / "board" / "__init__.pyi")
    typing_version = read_dist_version(site_packages, "adafruit_circuitpython_typing") or "unknown"
    return stubs_version, typing_version, len(names)


def copy_skeleton_and_scripts(output: Path) -> List[str]:
    """Copy the workspace skeleton into ``output`` and the shipped scripts into ``.tutor-support/scripts/``; return the relative paths."""
    if not SKELETON_DIR.is_dir():
        raise BuildError(f"workspace skeleton not found: {SKELETON_DIR}")
    copied: List[str] = []
    for rel in list_files(SKELETON_DIR):
        if any(is_excluded(Path(part)) for part in rel.parts):
            continue
        target = output / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SKELETON_DIR / rel, target)
        copied.append(rel.as_posix())
    scripts_dir = output / SUPPORT_DIR / "scripts"
    scripts_dir.mkdir(parents=True, exist_ok=True)
    for name in SHIPPED_SCRIPTS:
        source = SCRIPT_DIR / name
        if not source.is_file():
            raise BuildError(f"shipped script not found: {source}")
        shutil.copyfile(source, scripts_dir / name)
        copied.append(f"{SUPPORT_DIR}/scripts/{name}")
    return copied


def describe(root: Path, rels: List[str]) -> List[Dict[str, object]]:
    """Return ``{"path", "bytes", "sha256"}`` for each relative path under ``root``."""
    return [{"path": rel, "bytes": (root / rel).stat().st_size, "sha256": sha256_of(root / rel)} for rel in sorted(rels)]


def package_sizes(files: List[Dict[str, object]]) -> Dict[str, int]:
    """Return the byte total per top-level package or module of the given board-lib files (relative to ``board-lib/``)."""
    sizes: Dict[str, int] = {}
    for entry in files:
        parts = PurePosixPath(str(entry["path"])).parts
        key = parts[0] if len(parts) > 1 else PurePosixPath(parts[0]).stem
        sizes[key] = sizes.get(key, 0) + int(entry["bytes"])  # type: ignore[arg-type]
    return dict(sorted(sizes.items()))


def run_checks(board_lib: Path, library_sources: Path, py_sources: List[str], bundle: List[str], limit_bytes: int) -> List[str]:
    """Return one message per failed check; an empty list means the package passes.

    ``bundle`` lists the prebuilt bundle files (relative to ``board-lib/``); they have no source here and are exempt from the source check.
    """
    problems: List[str] = []
    lib_files = list_files(board_lib)
    stray_py = [p.as_posix() for p in lib_files if p.suffix == ".py"]
    if stray_py:
        problems.append(f"board-lib/ holds .py files: {', '.join(stray_py)}")
    for rel in py_sources:
        compiled = board_lib / PurePosixPath(rel).with_suffix(".mpy")
        if not compiled.is_file():
            problems.append(f"{rel} was not compiled (board-lib/{compiled.relative_to(board_lib).as_posix()} is missing)")
        if not (library_sources / rel).is_file():
            problems.append(f"{rel} has no source in library-sources/")
    for p in lib_files:
        if p.suffix == ".mpy" and p.as_posix() not in bundle and not (library_sources / p.with_suffix(".py")).is_file():
            problems.append(f"board-lib/{p.as_posix()} has no source in library-sources/")
    total = sum((board_lib / p).stat().st_size for p in lib_files)
    if total > limit_bytes:
        problems.append(f"board-lib/ is {total} bytes, over the limit of {limit_bytes} bytes")
    return problems


def build(args: argparse.Namespace) -> int:
    """Run the whole build; return the exit code."""
    output = Path(args.output).resolve()
    repo = Path(args.exp16).resolve()
    mpy_cross = Path(args.mpy_cross).resolve()
    site_packages = Path(args.site_packages).resolve()
    for label, path in (("repository", repo), ("mpy-cross", mpy_cross), ("site-packages", site_packages)):
        if not path.exists():
            raise BuildError(f"{label} not found: {path}")
    bundle_lib = Path(args.bundle_lib).resolve() if args.bundle_lib else None
    if bundle_lib is not None and not bundle_lib.is_dir():
        raise BuildError(f"bundle folder not found: {bundle_lib}")

    prepare_output(output)
    support = output / SUPPORT_DIR
    board_lib = support / "board-lib"
    library_sources = support / "library-sources"
    editor_stubs = support / "editor-stubs"
    for folder in (board_lib, library_sources, editor_stubs):
        folder.mkdir(parents=True)

    with tempfile.TemporaryDirectory(prefix="tutor-build-") as temp:
        commit = extract_lib(repo, args.commit, Path(temp))
        py_sources, skipped = compile_library(Path(temp) / "lib", mpy_cross, board_lib, library_sources)
    if not py_sources:
        raise BuildError(f"commit {args.commit} has no .py file in lib/")
    bundle = copy_bundle(bundle_lib, list(args.bundle_names), board_lib) if bundle_lib else []
    stubs_version, typing_version, stub_modules = fill_editor_stubs(site_packages, args.board, editor_stubs)
    skeleton_files = copy_skeleton_and_scripts(output)

    limit_bytes = int(args.max_board_lib_kb * 1024)
    problems = run_checks(board_lib, library_sources, py_sources, bundle, limit_bytes)

    board_files = describe(board_lib, [p.as_posix() for p in list_files(board_lib)])
    bundle_set = set(bundle)
    for entry in board_files:
        path = str(entry["path"])
        entry["kind"] = "bundle" if path in bundle_set else ("license" if is_license(Path(path)) else "compiled")
    source_files = describe(library_sources, [p.as_posix() for p in list_files(library_sources)])
    stub_files = list_files(editor_stubs)
    sizes = package_sizes(board_files)
    board_total = sum(int(e["bytes"]) for e in board_files)  # type: ignore[arg-type]
    manifest = {
        "format": MANIFEST_FORMAT,
        "source": {"repository": "Exp16", "commit": commit, "folder": "lib"},
        "tools": {
            "mpy_cross": mpy_cross_version(mpy_cross),
            "mpy_cross_flags": "-O3",
            "circuitpython_stubs": stubs_version,
            "circuitpython_typing": typing_version,
        },
        "board": args.board,
        "board_lib": {"files": board_files, "package_bytes": sizes, "total_bytes": board_total, "limit_bytes": limit_bytes},
        "library_sources": {"files": source_files, "total_bytes": sum(int(e["bytes"]) for e in source_files)},  # type: ignore[arg-type]
        "editor_stubs": {
            "stub_packages": stub_modules,
            "files": len(stub_files),
            "total_bytes": sum((editor_stubs / p).stat().st_size for p in stub_files),
            "sha256_of_listing": hashlib.sha256(
                "\n".join(f"{p.as_posix()} {sha256_of(editor_stubs / p)}" for p in stub_files).encode()
            ).hexdigest(),
        },
        "workspace_files": describe(output, skeleton_files),
        "skipped_from_lib": skipped,
        "totals": {
            "board_lib_files": len(board_files),
            "board_lib_bytes": board_total,
            "library_source_files": len(source_files),
            "compiled_py_files": len(py_sources),
            "bundle_files": len(bundle),
            "problems": len(problems),
        },
    }
    (support / "MANIFEST.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")

    print(f"commit {commit}; {manifest['tools']['mpy_cross']}")  # type: ignore[index]
    print(f"compiled {len(py_sources)} .py files; {len(bundle)} bundle files; {len(source_files)} source files")
    print(f"editor-stubs: {stub_modules} stub packages + circuitpython_typing + board/ ({manifest['editor_stubs']['total_bytes']} bytes)")  # type: ignore[index]
    print(f"board-lib: {len(board_files)} files, {board_total} bytes (limit {limit_bytes}); per package:")
    for name, size in sizes.items():
        print(f"  {name:<20} {size:>8}")
    if problems:
        for message in problems:
            print(f"CHECK FAILED: {message}", file=sys.stderr)
        print(f"ERROR: {len(problems)} check(s) failed; {output} is incomplete.", file=sys.stderr)
        return 1
    print(f"OK: package built in {output}")
    return 0


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    """Parse the command line."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("output", help="output folder; must not exist or must be empty")
    parser.add_argument("--exp16", required=True, help="path to the Exp16 git repository (read only; only `git archive` is run on it)")
    parser.add_argument("--commit", default=DEFAULT_COMMIT, help=f"commit to build lib/ from (default {DEFAULT_COMMIT})")
    parser.add_argument("--mpy-cross", required=True, help="path to the mpy-cross binary")
    parser.add_argument("--site-packages", required=True, help="a site-packages folder with circuitpython-stubs and circuitpython_typing")
    parser.add_argument("--board", default=DEFAULT_BOARD, help=f"board whose pin file becomes board/__init__.pyi (default {DEFAULT_BOARD})")
    parser.add_argument("--bundle-lib", help="a lib/ folder holding the prebuilt bundle .mpy files to ship unchanged")
    parser.add_argument("--bundle-names", nargs="+", default=list(DEFAULT_BUNDLE_NAMES), help="entries of --bundle-lib to ship")
    parser.add_argument("--max-board-lib-kb", type=float, default=DEFAULT_MAX_BOARD_LIB_KB, help="limit for board-lib/ in KiB (default 450)")
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    """Entry point; returns the exit code."""
    args = parse_args(argv)
    try:
        return build(args)
    except BuildError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
