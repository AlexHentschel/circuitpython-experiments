"""Host tests for build_package.py on a tiny fake repository, fake stubs and the real ``mpy-cross``.

Set the environment variable ``MPY_CROSS`` to the mpy-cross binary's path; without it these tests are skipped. The fake repository holds
a three-file library; the fake site-packages holds two stub packages, ``circuitpython_typing`` and a pin file.
"""

import json
import os
import subprocess
from pathlib import Path

import pytest

import build_package as bp

MPY_CROSS = os.environ.get("MPY_CROSS")
pytestmark = pytest.mark.skipif(not MPY_CROSS, reason="set MPY_CROSS to the mpy-cross binary to run the build tests")


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args], check=True,
                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def put(path: Path, content="") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    return path


@pytest.fixture
def repo(tmp_path):
    r = tmp_path / "repo"
    r.mkdir()
    git(r, "init", "-q")
    put(r / "lib" / "leds.py", "def on():\n    \"\"\"Switch on.\"\"\"\n    return 1\n")
    put(r / "lib" / "pkg" / "__init__.py", "from .core import go\n")
    put(r / "lib" / "pkg" / "core.py", "def go():\n    return 'go'\n")
    put(r / "lib" / "pkg" / "README.md", "docs")
    put(r / "lib" / "pkg" / "LICENSE", "MIT")
    put(r / "README.md", "root readme")
    git(r, "add", "-A")
    git(r, "commit", "-q", "-m", "one")
    # an untracked file in the working tree must never reach the package
    put(r / "lib" / "untracked.py", "x = 1\n")
    return r


@pytest.fixture
def site_packages(tmp_path):
    sp = tmp_path / "sp"
    put(sp / "circuitpython_stubs-9.9.9.dist-info" / "top_level.txt", "alarm-stubs\nboard-stubs\nboard_definitions\nfoo-stubs\n")
    put(sp / "alarm-stubs" / "__init__.pyi", "x: int\n")
    put(sp / "alarm-stubs" / "__pycache__" / "junk.pyc", "x")
    put(sp / "foo-stubs" / "__init__.pyi", "y: int\n")
    put(sp / "board-stubs" / "__init__.pyi", "generic\n")
    put(sp / "adafruit_circuitpython_typing-1.2.3.dist-info" / "METADATA", "")
    put(sp / "circuitpython_typing" / "__init__.py", "")
    put(sp / "board_definitions" / "mine" / "__init__.pyi", "BUTTON_A: int\n")
    return sp


@pytest.fixture
def bundle(tmp_path):
    b = tmp_path / "bundle"
    put(b / "asyncio" / "__init__.mpy", "AA")
    put(b / "asyncio" / "core.mpy", "BBB")
    put(b / "asyncio" / "core.py", "must not ship")
    put(b / "adafruit_ticks.mpy", "CCCC")
    put(b / "not_requested.mpy", "no")
    return b


def build(tmp_path, repo, site_packages, bundle, name="out", *extra):
    out = tmp_path / name
    args = [str(out), "--exp16", str(repo), "--commit", "HEAD", "--mpy-cross", MPY_CROSS, "--site-packages", str(site_packages),
            "--board", "mine", *extra]
    if bundle is not None:
        args += ["--bundle-lib", str(bundle)]
    return bp.main(args), out


def listing(out):
    return sorted(p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file())


def test_builds_the_layout_and_the_manifest(tmp_path, repo, site_packages, bundle):
    code, out = build(tmp_path, repo, site_packages, bundle)
    assert code == 0
    s = out / ".tutor-support"
    assert sorted(p.relative_to(s / "board-lib").as_posix() for p in (s / "board-lib").rglob("*") if p.is_file()) == [
        "adafruit_ticks.mpy", "asyncio/__init__.mpy", "asyncio/core.mpy", "leds.mpy", "pkg/LICENSE", "pkg/__init__.mpy", "pkg/core.mpy"]
    assert sorted(p.relative_to(s / "library-sources").as_posix() for p in (s / "library-sources").rglob("*") if p.is_file()) == [
        "leds.py", "pkg/LICENSE", "pkg/__init__.py", "pkg/core.py"]
    assert (s / "editor-stubs" / "alarm" / "__init__.pyi").is_file() and (s / "editor-stubs" / "foo" / "__init__.pyi").is_file()
    assert (s / "editor-stubs" / "board" / "__init__.pyi").read_text() == "BUTTON_A: int\n"  # the board's pins, not the generic file
    assert not (s / "editor-stubs" / "alarm" / "__pycache__").exists()
    assert (s / "editor-stubs" / "circuitpython_typing" / "__init__.py").is_file()
    assert (s / "scripts" / "copy_to_board.py").is_file() and (s / "scripts" / "new_experiment.py").is_file()
    assert (out / ".vscode" / "settings.json").is_file() and (out / "projects" / "_new-experiment" / "code.py").is_file()
    manifest = json.loads((s / "MANIFEST.json").read_text())
    assert manifest["source"]["commit"] == subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], stdout=subprocess.PIPE,
                                                           text=True).stdout.strip()
    assert manifest["tools"]["circuitpython_stubs"] == "9.9.9" and manifest["tools"]["circuitpython_typing"] == "1.2.3"
    assert manifest["totals"]["compiled_py_files"] == 3 and manifest["totals"]["bundle_files"] == 3
    assert manifest["editor_stubs"]["stub_packages"] == 2
    kinds = {e["path"]: e["kind"] for e in manifest["board_lib"]["files"]}
    assert kinds["leds.mpy"] == "compiled" and kinds["asyncio/core.mpy"] == "bundle" and kinds["pkg/LICENSE"] == "license"


def test_the_working_tree_and_the_other_bundle_entries_never_ship(tmp_path, repo, site_packages, bundle):
    _, out = build(tmp_path, repo, site_packages, bundle)
    names = listing(out)
    assert not any("untracked" in n or "not_requested" in n or "README" in n or "asyncio/core.py" in n for n in names)


def test_two_builds_give_the_same_manifest(tmp_path, repo, site_packages, bundle):
    _, a = build(tmp_path, repo, site_packages, bundle, "a")
    _, b = build(tmp_path, repo, site_packages, bundle, "b")
    assert (a / ".tutor-support" / "MANIFEST.json").read_text() == (b / ".tutor-support" / "MANIFEST.json").read_text()
    assert listing(a) == listing(b)


def test_the_manifest_holds_no_machine_path(tmp_path, repo, site_packages, bundle):
    _, out = build(tmp_path, repo, site_packages, bundle)
    text = (out / ".tutor-support" / "MANIFEST.json").read_text()
    assert str(tmp_path) not in text and "/Users/" not in text


def test_refuses_a_non_empty_output_folder(tmp_path, repo, site_packages, bundle, capsys):
    put(tmp_path / "out" / "something.txt", "x")
    code, _ = build(tmp_path, repo, site_packages, bundle)
    assert code == 1 and "not empty" in capsys.readouterr().err
    assert listing(tmp_path / "out") == ["something.txt"]


def test_an_existing_empty_output_folder_is_fine(tmp_path, repo, site_packages, bundle):
    (tmp_path / "out").mkdir()
    assert build(tmp_path, repo, site_packages, bundle)[0] == 0


def test_a_syntax_error_in_the_library_fails_loudly(tmp_path, repo, site_packages, bundle, capsys):
    put(repo / "lib" / "broken.py", "def (:\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "two")
    code, _ = build(tmp_path, repo, site_packages, bundle)
    assert code == 1 and "broken.py" in capsys.readouterr().err


def test_the_size_limit_fails_the_build(tmp_path, repo, site_packages, bundle, capsys):
    code, out = build(tmp_path, repo, site_packages, bundle, "out", "--max-board-lib-kb", "0.01")
    err = capsys.readouterr().err
    assert code == 1 and "over the limit" in err and "incomplete" in err


def test_a_missing_bundle_entry_fails(tmp_path, repo, site_packages, bundle, capsys):
    (bundle / "adafruit_ticks.mpy").unlink()
    code, _ = build(tmp_path, repo, site_packages, bundle)
    assert code == 1 and "adafruit_ticks" in capsys.readouterr().err


def test_a_missing_pin_file_fails(tmp_path, repo, site_packages, bundle, capsys):
    code, _ = build(tmp_path, repo, site_packages, bundle, "out", "--board", "unknown_board")
    assert code == 1 and "pin file" in capsys.readouterr().err


def test_an_unknown_commit_fails(tmp_path, repo, site_packages, bundle, capsys):
    out = tmp_path / "out"
    code = bp.main([str(out), "--exp16", str(repo), "--commit", "deadbeef", "--mpy-cross", MPY_CROSS, "--site-packages", str(site_packages)])
    assert code == 1 and "rev-parse" in capsys.readouterr().err
