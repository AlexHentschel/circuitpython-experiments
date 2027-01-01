"""Copy one experiment's library (``lib/``) or its code (``code.py`` and the other listed files) to a CircuitPython board's drive.

Usage, from the Tutor workspace (the script finds the workspace from its own location: ``.tutor-support/scripts/`` is two levels
below it):

```
python3 .tutor-support/scripts/copy_to_board.py <experiment> --part lib|code|all [--drive PATH] [--dry-run]
```

``--part lib`` sends the experiment's library entries (task "Copy library to board"); ``--part code`` sends ``code.py`` and the other
non-library entries (task "Copy code to board"); ``--part all``, the default, sends both. The student deploys the library rarely and
the code often, so the two are separate tasks. ``--part code`` notes when library files of the experiment are missing on the board or
differ from it.

The experiment is the folder ``projects/<experiment>/``. What is sent comes from its ``.vscode/cpfiles.txt``, in CircuitPython
Sync's format: one entry per line, ``source`` or ``source -> /destination``, ``#`` starts a comment line, and a line that starts
with ``lib/`` selects a library entry (a file or a folder) to send. With no ``lib/`` line the whole ``lib/`` folder is sent. With no
manifest at all, ``code.py`` and the whole ``lib/`` are sent. The manifest must send exactly one ``code.py``.

Rules the script keeps:

- It writes nothing unless the drive holds ``boot_out.txt`` (the mark of a CircuitPython board). The board's identity and the
  CircuitPython version are printed first, so a wrong drive is visible before anything is written.
- It sends only files that are missing on the board, differ in size, or have a modification time more than 2 seconds apart (the
  board's FAT file system stores times in 2 second steps), and keeps the modification times, so a second run finds nothing to do.
- It never sends ``__pycache__``, ``.DS_Store``, ``README.md``, ``*.pyc`` or ``._*`` files.
- Shadow check, before anything is sent: CircuitPython can load a ``.py`` where an ``.mpy`` of the same module is meant (same name in
  the same folder, or a module file next to a package folder of that name). The script lists every such pair on the board and asks
  once whether to remove the stale file (the one it is not sending). Any answer other than ``y`` keeps the board as it is and prints a
  warning. A stale package *folder* is only reported, never removed. With ``--dry-run`` it only reports.
- It deletes nothing else on the board.

Standard library only; Python 3.9 or later.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import sys
from pathlib import Path, PurePosixPath
from typing import Callable, Dict, List, Optional, Sequence, Set, Tuple

DEFAULT_DRIVE = Path("/Volumes/CIRCUITPY")
MTIME_TOLERANCE_S = 2.0
EXCLUDED_NAMES = frozenset({"__pycache__", ".DS_Store", "README.md"})
EXCLUDED_SUFFIXES = (".pyc",)
ROOT_NAMES_WITHOUT_SHADOW = frozenset({"code", "boot", "main"})
IDENTITY_LINES = 4

Entry = Tuple[Path, str]  # (source file on this machine, destination relative to the board's root, POSIX form)


class CopyError(Exception):
    """The request cannot be carried out; nothing has been written."""


def is_excluded(name: str) -> bool:
    """True for a file or folder name that is never sent."""
    return name in EXCLUDED_NAMES or name.startswith("._") or name.endswith(EXCLUDED_SUFFIXES)


def default_workspace() -> Path:
    """The workspace folder: two levels above this script's folder (``.tutor-support/scripts/``)."""
    return Path(__file__).resolve().parents[2]


def parse_manifest(text: str) -> List[Tuple[str, Optional[str]]]:
    """Return ``[(source, destination or None), ...]`` for the active lines of a ``cpfiles.txt`` text.

    Raises CopyError for a trailing comment on an active line: CircuitPython Sync would take it as part of the file name.
    """
    entries: List[Tuple[str, Optional[str]]] = []
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if "#" in line:
            raise CopyError(f"cpfiles.txt line {number}: a comment after an entry is not supported (put it on its own line): {line}")
        if "->" in line:
            source, destination = (part.strip() for part in line.split("->", 1))
            entries.append((source, destination.lstrip("/")))
        else:
            entries.append((line, None))
    return entries


def clean_relative(value: str, what: str) -> str:
    """Return ``value`` as a normalised relative POSIX path; raise CopyError if it leaves the folder or is empty."""
    path = PurePosixPath(value.replace("\\", "/"))
    if path.is_absolute() or ".." in path.parts or not path.parts or str(path) == ".":
        raise CopyError(f"{what} must be a path inside the experiment folder: {value!r}")
    return path.as_posix()


def walk_files(folder: Path) -> List[Path]:
    """Return every sendable file below ``folder``, sorted, skipping excluded names and the folders holding them."""
    found: List[Path] = []
    for dirpath, dirnames, filenames in os.walk(folder):
        dirnames[:] = sorted(d for d in dirnames if not is_excluded(d))
        found.extend(Path(dirpath) / f for f in sorted(filenames) if not is_excluded(f))
    return found


def plan_entries(experiment: Path) -> List[Entry]:
    """Return the files to send for ``experiment`` (a folder), in sending order, ``code.py`` last.

    Raises CopyError for a manifest problem, a missing source, a duplicate destination (compared without letter case, as the
    board's FAT is) or a manifest that does not send exactly one ``code.py``.
    """
    manifest = experiment / ".vscode" / "cpfiles.txt"
    lines = parse_manifest(manifest.read_text()) if manifest.is_file() else [("code.py", None)]
    file_lines = [(s, d) for s, d in lines if not (s == "lib" or s.startswith("lib/"))]
    lib_lines = [(s, d) for s, d in lines if s == "lib" or s.startswith("lib/")]
    whole_lib = not lib_lines
    if whole_lib:
        lib_lines = [("lib/", None)]

    entries: List[Entry] = []
    problems: List[str] = []
    for source, destination in file_lines:
        rel = clean_relative(source, "a source")
        if is_excluded(PurePosixPath(rel).name):
            print(f"skipped (never sent): {rel}")
            continue
        path = experiment / rel
        if path.is_dir():
            problems.append(f"{rel} is a folder; only lib/ entries may be folders")
        elif not path.is_file():
            problems.append(f"source missing: {rel}")
        else:
            entries.append((path, clean_relative(destination, "a destination") if destination else rel))
    for source, destination in lib_lines:
        if destination is not None:
            raise CopyError(f"lib entries keep their path; no '->' allowed: {source} -> {destination}")
        rel = clean_relative(source.rstrip("/") or "lib", "a source")
        path = experiment / rel
        if path.is_file():
            entries.append((path, rel))
        elif path.is_dir():
            entries.extend((f, f.relative_to(experiment).as_posix()) for f in walk_files(path))
        elif whole_lib:
            continue  # no lib/ folder and no lib entry asked for: an experiment without libraries
        else:
            problems.append(f"source missing: {rel}")
    if problems:
        raise CopyError("; ".join(problems))

    seen: Dict[str, str] = {}
    for source, destination in entries:
        key = destination.lower()
        if key in seen and seen[key] != str(source):
            raise CopyError(f"two sources for /{destination}: {seen[key]} and {source}")
        seen[key] = str(source)
    unique = {d.lower(): (s, d) for s, d in entries}
    entries = list(unique.values())
    code_entries = [e for e in entries if e[1].lower() == "code.py"]
    if len(code_entries) != 1:
        raise CopyError("the manifest must send exactly one code.py (use `file.py -> /code.py` to pick another file)")
    entries.sort(key=lambda e: (e[1].lower() == "code.py", e[1]))
    return entries


def is_library(destination: str) -> bool:
    """True for a board destination inside ``lib/`` (compared without letter case, as the board's FAT is)."""
    return destination.lower().startswith("lib/")


def read_identity(drive: Path) -> List[str]:
    """Return the first lines of the drive's ``boot_out.txt``; raise CopyError unless the drive is a CircuitPython board."""
    boot_out = drive / "boot_out.txt"
    if not drive.is_dir() or not boot_out.is_file():
        raise CopyError(f"{drive} does not look like a CircuitPython drive (no boot_out.txt). Nothing was written.")
    lines = [line.strip() for line in boot_out.read_text(errors="replace").splitlines() if line.strip()]
    return lines[:IDENTITY_LINES]


def needs_copy(source: Path, destination: Path) -> bool:
    """True when the board file is missing, differs in size, or its modification time is more than 2 seconds from the source's."""
    if not destination.is_file():
        return True
    src, dst = source.stat(), destination.stat()
    return src.st_size != dst.st_size or abs(src.st_mtime - dst.st_mtime) > MTIME_TOLERANCE_S


def find_shadows(entries: Sequence[Entry], drive: Path) -> Tuple[List[Path], List[Path], List[str]]:
    """Find what on the board shadows, or is shadowed by, a module about to be sent.

    Returns (stale files to offer for removal, stale package folders to only report, warnings about pairs inside the set being sent).
    A stale file is a board ``.py`` or ``.mpy`` that the script is not sending but that competes with one it is sending.
    """
    sending = {dest.lower() for _, dest in entries}
    stale_files: Set[Path] = set()
    stale_dirs: Set[Path] = set()
    internal: List[str] = []
    for _, dest in entries:
        path = PurePosixPath(dest)
        if path.suffix in (".py", ".mpy") and not (len(path.parts) == 1 and path.stem in ROOT_NAMES_WITHOUT_SHADOW):
            other = path.with_suffix(".mpy" if path.suffix == ".py" else ".py")
            if other.as_posix().lower() in sending:
                if path.suffix == ".py":  # report each pair once
                    internal.append(f"both {path.as_posix()} and {other.as_posix()} are being sent; the .py will load")
            elif (drive / other.as_posix()).is_file():
                stale_files.add(drive / other.as_posix())
            package_dir = path.with_suffix("")
            if (drive / package_dir.as_posix()).is_dir() and not any(s.startswith(package_dir.as_posix().lower() + "/") for s in sending):
                stale_dirs.add(drive / package_dir.as_posix())
        for i in range(1, len(path.parts)):  # every folder on the way is a package; a module file of that name competes with it
            package = PurePosixPath(*path.parts[:i])
            if i == 1 and package.name.lower() == "lib":
                continue
            for suffix in (".py", ".mpy"):
                module = package.with_name(package.name + suffix)
                if module.as_posix().lower() not in sending and (drive / module.as_posix()).is_file():
                    stale_files.add(drive / module.as_posix())
    return sorted(stale_files), sorted(stale_dirs), internal


def copy_file(source: Path, destination: Path) -> None:
    """Copy bytes and the modification time (not extended attributes: a FAT drive would get ``._`` sidecar files)."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, destination)
    stat = source.stat()
    os.utime(destination, ns=(stat.st_atime_ns, stat.st_mtime_ns))


def main(argv: Optional[Sequence[str]] = None, ask: Callable[[str], str] = input) -> int:
    """Run the copy; ``ask`` answers the one removal question (a test passes its own). Returns the exit code."""
    parser = argparse.ArgumentParser(description="Copy one experiment's lib/ or its code to a CircuitPython board.")
    parser.add_argument("experiment", help="name of the folder under projects/")
    parser.add_argument("--part", choices=("lib", "code", "all"), default="all",
                        help="lib: the library entries; code: code.py and the other files; all: both (default)")
    parser.add_argument("--drive", type=Path, default=DEFAULT_DRIVE, help=f"the board's drive (default {DEFAULT_DRIVE})")
    parser.add_argument("--dry-run", action="store_true", help="report what would happen; write and remove nothing")
    parser.add_argument("--workspace", type=Path, default=None, help="the Tutor workspace (default: found from this script's location)")
    args = parser.parse_args(argv)

    workspace = (args.workspace or default_workspace()).resolve()
    drive: Path = args.drive
    try:
        name = args.experiment
        if not name or "/" in name or "\\" in name or name.startswith((".", "_")):
            raise CopyError(f"not an experiment name: {name!r}")
        experiment = workspace / "projects" / name
        if not experiment.is_dir():
            known = sorted(p.name for p in (workspace / "projects").glob("*") if p.is_dir() and not p.name.startswith(("_", ".")))
            raise CopyError(f"no experiment folder projects/{name}/ (found: {', '.join(known) or 'none'})")
        identity = read_identity(drive)
        print(f"# drive: {drive}")
        for line in identity:
            print(f"# board: {line}")
        match = re.search(r"CircuitPython (\S+)", identity[0]) if identity else None
        print(f"# CircuitPython version: {match.group(1) if match else 'unknown'}")
        entries = plan_entries(experiment)
    except CopyError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1

    library = [e for e in entries if is_library(e[1])]
    notes: List[str] = []
    if args.part == "lib":
        entries = library
        print(f"# part: library ({len(entries)} file(s))")
        if not entries:
            notes.append("this experiment has no library files to send")
    elif args.part == "code":
        entries = [e for e in entries if not is_library(e[1])]
        print(f"# part: code ({len(entries)} file(s))")
        pending = sum(1 for source, dest in library if needs_copy(source, drive / dest))
        if pending:
            notes.append(f'{pending} library file(s) of this experiment are missing on the board or differ from it: run "Copy library to board"')

    stale_files, stale_dirs, internal = find_shadows(entries, drive)
    warnings: List[str] = list(internal)
    removed = 0
    if stale_files or stale_dirs:
        print("# shadow check: these board entries compete with files being sent:")
        for path in stale_files:
            print(f"#   file   {path.relative_to(drive).as_posix()}")
        for path in stale_dirs:
            print(f"#   folder {path.relative_to(drive).as_posix()}/ (only reported; folders are never removed)")
        if stale_dirs:
            warnings.append("a package folder and a module of the same name are both on the board; remove the folder by hand if it is stale")
    if stale_files:
        if args.dry_run:
            print(f"# dry run: would ask whether to remove {len(stale_files)} stale file(s)")
        else:
            try:
                answer = ask(f"Remove the {len(stale_files)} stale file(s) listed above from the board? [y/N] ")
            except EOFError:
                answer = ""
            if answer.strip().lower() in ("y", "yes"):
                for path in stale_files:
                    path.unlink()
                    print(f"removed: {path.relative_to(drive).as_posix()}")
                    removed += 1
            else:
                warnings.append(
                    "stale files were kept: a .py file loads instead of an .mpy of the same name, so the old code may run: "
                    + ", ".join(p.relative_to(drive).as_posix() for p in stale_files)
                )

    copied = unchanged = 0
    for source, dest in entries:
        target = drive / dest
        if needs_copy(source, target):
            print(f"{'would copy' if args.dry_run else 'copying'}: {dest}")
            if not args.dry_run:
                copy_file(source, target)
            copied += 1
        else:
            unchanged += 1

    verb = "would be copied" if args.dry_run else "copied"
    print(f"# summary: {copied} {verb}, {unchanged} unchanged, {removed} removed, {len(warnings)} warning(s)")
    for message in warnings:
        print(f"WARNING: {message}")
    for message in notes:
        print(f"NOTE: {message}")
    if args.dry_run:
        print("# dry run: nothing was written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
