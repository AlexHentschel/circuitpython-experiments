"""Host tests for new_experiment.py: the template and the shipped library are copied into a new, self-contained experiment folder."""

import pytest

import new_experiment as ne
from conftest import snapshot, write


@pytest.fixture
def ws(tmp_path):
    root = tmp_path / "ws"
    write(root / "projects" / "_new-experiment" / "code.py", "print('hello')")
    write(root / "projects" / "_new-experiment" / ".vscode" / "cpfiles.txt", "code.py\n")
    write(root / ".tutor-support" / "board-lib" / "planetx" / "motor.mpy", "MPY")
    write(root / ".tutor-support" / "board-lib" / "leds.mpy", "MPY")
    return root


def test_makes_the_template_and_the_library(ws):
    target = ne.new_experiment(ws, "hello-motor")
    assert (target / "code.py").read_text() == "print('hello')"
    assert (target / ".vscode" / "cpfiles.txt").is_file()
    assert (target / "lib" / "planetx" / "motor.mpy").read_text() == "MPY" and (target / "lib" / "leds.mpy").is_file()


def test_no_lib_leaves_lib_out(ws):
    assert not (ne.new_experiment(ws, "plain", with_lib=False) / "lib").exists()


def test_never_overwrites(ws):
    ne.new_experiment(ws, "one")
    before = snapshot(ws)
    with pytest.raises(ValueError, match="already exists"):
        ne.new_experiment(ws, "one")
    assert snapshot(ws) == before


@pytest.mark.parametrize("name", ["", "_x", ".x", "a/b", "../x", "a b"])
def test_rejects_bad_names(ws, name):
    with pytest.raises(ValueError):
        ne.new_experiment(ws, name)
    assert not (ws / "projects" / "x").exists()


def test_main_exit_codes(ws, capsys):
    assert ne.main(["two", "--workspace", str(ws)]) == 0
    assert ne.main(["two", "--workspace", str(ws)]) == 1
    assert "already exists" in capsys.readouterr().err
