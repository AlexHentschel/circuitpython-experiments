"""Host tests for copy_to_board.py: a fake drive (a temporary folder with boot_out.txt) and a fake workspace; no board is touched.

Each test names the behaviour of the plan's section 3 step 3 that it pins down: refusal, manifest parsing, skipping unchanged files,
the shadow cases with the answers y, N and none, --dry-run, and "nothing outside the listed files is touched".
"""

import os
from pathlib import Path

import pytest

import copy_to_board as ctb
from conftest import BOOT_OUT, snapshot, write


def run(workspace, drive, *extra, answer=None, experiment="hello"):
    """Run main() against the fakes; ``answer`` is what the one question gets (None: no answer, i.e. end of input). Return (code, asked)."""
    asked = []

    def ask(prompt):
        asked.append(prompt)
        if answer is None:
            raise EOFError
        return answer

    code = ctb.main([experiment, "--drive", str(drive), "--workspace", str(workspace), *extra], ask=ask)
    return code, asked


def files_on(drive):
    return {k for k, v in snapshot(drive).items() if v is not None}


# --- refusal and identity -----------------------------------------------------------------------------------------------------------


def test_refuses_a_drive_without_boot_out(workspace, tmp_path, capsys):
    """A folder that is not a CircuitPython drive: exit 1, a clear message, nothing written."""
    other = tmp_path / "USB"
    other.mkdir()
    before = snapshot(other)
    code, asked = run(workspace, other)
    assert code == 1 and asked == []
    assert "boot_out.txt" in capsys.readouterr().err
    assert snapshot(other) == before


def test_refuses_a_missing_drive(workspace, tmp_path, capsys):
    code, _ = run(workspace, tmp_path / "nowhere")
    assert code == 1
    assert "does not look like a CircuitPython drive" in capsys.readouterr().err


def test_prints_the_board_identity_before_anything_else(workspace, drive, capsys):
    run(workspace, drive)
    lines = capsys.readouterr().out.splitlines()
    assert lines[0].startswith("# drive:")
    assert any("BPI-Bit-S2" in line for line in lines[:4])
    assert "# CircuitPython version: 10.3.2" in lines[:6]
    assert min(i for i, line in enumerate(lines) if "copying:" in line) > 4


def test_unknown_experiment_lists_the_known_ones(workspace, drive, capsys):
    code, _ = run(workspace, drive, experiment="nope")
    assert code == 1
    assert "found: hello" in capsys.readouterr().err
    assert files_on(drive) == {"boot_out.txt"}


@pytest.mark.parametrize("name", ["_new-experiment", "../x", ".hidden", "a/b"])
def test_rejects_names_that_are_not_experiments(workspace, drive, name):
    code, _ = run(workspace, drive, experiment=name)
    assert code == 1 and files_on(drive) == {"boot_out.txt"}


# --- manifest parsing ---------------------------------------------------------------------------------------------------------------


def plan(workspace, text=None):
    exp = workspace / "projects" / "hello"
    manifest = exp / ".vscode" / "cpfiles.txt"
    if text is not None:
        write(manifest, text)
    return {dest: src.name for src, dest in ctb.plan_entries(exp)}


def test_no_manifest_means_code_py_plus_the_whole_lib_without_junk(workspace):
    assert plan(workspace) == {
        "code.py": "code.py",
        "lib/planetx/motor.mpy": "motor.mpy",
        "lib/planetx/__init__.mpy": "__init__.mpy",
        "lib/display/__init__.mpy": "__init__.mpy",
    }


def test_code_py_is_sent_last(workspace):
    exp = workspace / "projects" / "hello"
    assert [d for _, d in ctb.plan_entries(exp)][-1] == "code.py"


def test_comments_and_blank_lines_are_ignored(workspace):
    assert set(plan(workspace, "# a comment\n\n   \n  # indented comment\ncode.py\n")) == {
        "code.py", "lib/planetx/motor.mpy", "lib/planetx/__init__.mpy", "lib/display/__init__.mpy"}


def test_an_arrow_sends_a_file_under_another_name(workspace):
    write(workspace / "projects" / "hello" / "other.py", "print(2)")
    assert plan(workspace, "other.py -> /code.py\n")["code.py"] == "other.py"


def test_lib_lines_select_library_entries(workspace):
    got = plan(workspace, "code.py\nlib/planetx\n")
    assert set(got) == {"code.py", "lib/planetx/motor.mpy", "lib/planetx/__init__.mpy"}
    got = plan(workspace, "code.py\nlib/display/__init__.mpy\n")
    assert set(got) == {"code.py", "lib/display/__init__.mpy"}


def test_a_trailing_comment_on_an_entry_is_an_error(workspace):
    with pytest.raises(ctb.CopyError, match="comment after an entry"):
        plan(workspace, "code.py # the program\n")


def test_two_sources_for_one_destination_is_an_error(workspace):
    write(workspace / "projects" / "hello" / "a.py", "1")
    write(workspace / "projects" / "hello" / "b.py", "2")
    with pytest.raises(ctb.CopyError, match="two sources"):
        plan(workspace, "a.py -> /code.py\nb.py -> /CODE.PY\n")


def test_no_code_py_is_an_error(workspace):
    write(workspace / "projects" / "hello" / "a.py", "1")
    with pytest.raises(ctb.CopyError, match="exactly one code.py"):
        plan(workspace, "a.py\n")


def test_a_missing_source_is_an_error_and_nothing_is_written(workspace, drive, capsys):
    write(workspace / "projects" / "hello" / ".vscode" / "cpfiles.txt", "code.py\nmissing.py\n")
    code, _ = run(workspace, drive)
    assert code == 1 and "source missing: missing.py" in capsys.readouterr().err
    assert files_on(drive) == {"boot_out.txt"}


def test_paths_that_leave_the_experiment_are_errors(workspace):
    with pytest.raises(ctb.CopyError):
        plan(workspace, "../other/code.py\n")
    with pytest.raises(ctb.CopyError):
        plan(workspace, "code.py -> /../boot.py\n")


def test_an_arrow_on_a_lib_line_is_an_error(workspace):
    with pytest.raises(ctb.CopyError, match="keep their path"):
        plan(workspace, "code.py\nlib/planetx -> /lib/x\n")


def test_an_experiment_without_a_lib_folder_sends_just_code_py(workspace):
    import shutil
    shutil.rmtree(workspace / "projects" / "hello" / "lib")
    assert plan(workspace) == {"code.py": "code.py"}


# --- copying, skipping unchanged ----------------------------------------------------------------------------------------------------


def test_first_run_copies_everything_listed_and_never_the_junk(workspace, drive):
    code, _ = run(workspace, drive)
    assert code == 0
    assert files_on(drive) == {
        "boot_out.txt", "code.py", "lib/planetx/motor.mpy", "lib/planetx/__init__.mpy", "lib/display/__init__.mpy"}


def test_mtimes_are_kept_and_a_second_run_finds_nothing_to_do(workspace, drive, capsys):
    run(workspace, drive)
    src = workspace / "projects" / "hello" / "lib" / "planetx" / "motor.mpy"
    assert abs((drive / "lib" / "planetx" / "motor.mpy").stat().st_mtime - src.stat().st_mtime) < 1
    capsys.readouterr()
    before = snapshot(drive)
    code, _ = run(workspace, drive)
    out = capsys.readouterr().out
    assert code == 0 and "0 copied, 4 unchanged" in out and "copying:" not in out
    assert snapshot(drive) == before


def test_a_changed_size_is_copied(workspace, drive):
    run(workspace, drive)
    write(workspace / "projects" / "hello" / "code.py", "print('hello, longer')\n", mtime=1_700_000_000.0)
    run(workspace, drive)
    assert (drive / "code.py").read_text() == "print('hello, longer')\n"


def test_an_mtime_beyond_two_seconds_is_copied_and_within_two_is_not(workspace, drive):
    run(workspace, drive)
    code_py = workspace / "projects" / "hello" / "code.py"
    write(code_py, "print('HI')\n", mtime=1_700_000_001.0)  # same size, 1 s later: within the tolerance
    (drive / "code.py").write_text("print('hi')\n")
    os.utime(drive / "code.py", (1_700_000_000.0, 1_700_000_000.0))
    run(workspace, drive)
    assert (drive / "code.py").read_text() == "print('hi')\n"
    os.utime(code_py, (1_700_000_010.0, 1_700_000_010.0))  # 10 s later: a real change
    run(workspace, drive)
    assert (drive / "code.py").read_text() == "print('HI')\n"


# --- shadow check -------------------------------------------------------------------------------------------------------------------


def seed_exp16_board(drive):
    """An Exp16-style board: the library as .py files, an old code.py, and files the script must leave alone."""
    for rel in ["lib/planetx/motor.py", "lib/planetx/__init__.py", "lib/display/__init__.py", "lib/buttons.py"]:
        write(drive / rel, "OLD PY")
    write(drive / "code.py", "old program")
    write(drive / "lib/adafruit_ticks.mpy", "bundle")
    write(drive / "settings.toml", "KEY=1")


def test_answer_y_removes_the_stale_py_files_and_only_those(workspace, drive, capsys):
    seed_exp16_board(drive)
    code, asked = run(workspace, drive, answer="y")
    out = capsys.readouterr().out
    assert code == 0 and len(asked) == 1
    assert "removed: lib/planetx/motor.py" in out and "3 removed" in out
    assert files_on(drive) == {
        "boot_out.txt", "code.py", "settings.toml", "lib/adafruit_ticks.mpy", "lib/buttons.py",
        "lib/planetx/motor.mpy", "lib/planetx/__init__.mpy", "lib/display/__init__.mpy"}
    assert (drive / "lib" / "buttons.py").read_text() == "OLD PY"  # not shadowing anything we send: left alone


@pytest.mark.parametrize("answer", ["N", "", "no", "maybe", None])
def test_any_answer_but_y_keeps_the_board_and_warns(workspace, drive, answer, capsys):
    seed_exp16_board(drive)
    code, asked = run(workspace, drive, answer=answer)
    out = capsys.readouterr().out
    assert code == 0 and len(asked) == 1
    assert (drive / "lib" / "planetx" / "motor.py").exists() and (drive / "lib" / "planetx" / "motor.mpy").exists()
    assert "WARNING: stale files were kept" in out and "lib/planetx/motor.py" in out
    assert "copying: lib/planetx/motor.mpy" in out  # it copies anyway


def test_the_question_is_asked_once_for_all_stale_files(workspace, drive):
    seed_exp16_board(drive)
    _, asked = run(workspace, drive, answer="y")
    assert len(asked) == 1 and "3 stale" in asked[0]


def test_a_mpy_on_the_board_is_stale_against_a_py_being_sent(workspace, drive):
    write(workspace / "projects" / "hello" / "lib" / "greeting.py", "def hello(): ...")
    write(drive / "lib" / "greeting.mpy", "OLD MPY")
    run(workspace, drive, answer="y")
    assert not (drive / "lib" / "greeting.mpy").exists() and (drive / "lib" / "greeting.py").exists()


def test_a_module_file_next_to_a_package_being_sent_is_stale(workspace, drive):
    write(drive / "lib" / "planetx.py", "OLD")
    write(drive / "lib" / "display.mpy", "OLD")
    run(workspace, drive, answer="y")
    assert not (drive / "lib" / "planetx.py").exists() and not (drive / "lib" / "display.mpy").exists()
    assert (drive / "lib" / "planetx" / "motor.mpy").exists()


def test_a_package_folder_next_to_a_module_being_sent_is_reported_never_removed(workspace, drive, capsys):
    write(workspace / "projects" / "hello" / "lib" / "greeting.py", "def hello(): ...")
    write(drive / "lib" / "greeting" / "__init__.py", "OLD PACKAGE")
    code, asked = run(workspace, drive, answer="y")
    out = capsys.readouterr().out
    assert code == 0 and asked == []  # a folder alone is never offered for removal
    assert (drive / "lib" / "greeting" / "__init__.py").exists()
    assert "folder lib/greeting/ (only reported" in out and "WARNING: a package folder and a module" in out


def test_both_extensions_in_the_set_being_sent_warn_and_both_are_sent(workspace, drive, capsys):
    write(workspace / "projects" / "hello" / "lib" / "same.py", "1")
    write(workspace / "projects" / "hello" / "lib" / "same.mpy", "2")
    code, asked = run(workspace, drive)
    out = capsys.readouterr().out
    assert code == 0 and asked == []
    assert "both lib/same.py and lib/same.mpy are being sent; the .py will load" in out
    assert (drive / "lib" / "same.py").exists() and (drive / "lib" / "same.mpy").exists()


def test_a_code_mpy_on_the_board_is_not_a_shadow(workspace, drive):
    write(drive / "code.mpy", "x")
    _, asked = run(workspace, drive, answer="y")
    assert asked == [] and (drive / "code.mpy").exists()


def test_shadows_are_found_with_a_different_letter_case(workspace, drive):
    write(drive / "lib" / "planetx" / "MOTOR.py", "OLD")
    run(workspace, drive, answer="y")
    assert not any(p.name == "MOTOR.py" for p in (drive / "lib" / "planetx").iterdir())


# --- dry run and the limits of what is touched --------------------------------------------------------------------------------------


def test_dry_run_writes_removes_and_asks_nothing(workspace, drive, capsys):
    seed_exp16_board(drive)
    before = snapshot(drive)
    code, asked = run(workspace, drive, "--dry-run", answer="y")
    out = capsys.readouterr().out
    assert code == 0 and asked == []
    assert snapshot(drive) == before
    assert "would copy: lib/planetx/motor.mpy" in out and "would ask whether to remove 3 stale" in out and "nothing was written" in out


def test_nothing_outside_the_listed_files_is_touched(workspace, drive):
    seed_exp16_board(drive)
    write(drive / "lib" / "other_project" / "thing.mpy", "KEEP")
    write(drive / "lib" / "keep.py", "KEEP")
    write(drive / "notes.txt", "KEEP")
    untouched = {k: v for k, v in snapshot(drive).items()
                 if k in {"boot_out.txt", "settings.toml", "notes.txt", "lib/keep.py", "lib/other_project/thing.mpy",
                          "lib/adafruit_ticks.mpy", "lib/buttons.py"}}
    run(workspace, drive, answer="y")
    after = snapshot(drive)
    for name, state in untouched.items():
        assert after[name] == state, name


def test_summary_counts(workspace, drive, capsys):
    seed_exp16_board(drive)
    run(workspace, drive, answer="y")
    assert "# summary: 4 copied, 0 unchanged, 3 removed, 0 warning(s)" in capsys.readouterr().out


# --- the two parts: library and code (tasks "Copy library to board" and "Copy code to board") -----------------------------------


def test_part_lib_sends_only_the_library(workspace, drive, capsys):
    code, _ = run(workspace, drive, "--part", "lib")
    assert code == 0
    assert files_on(drive) == {"boot_out.txt", "lib/planetx/motor.mpy", "lib/planetx/__init__.mpy", "lib/display/__init__.mpy"}
    assert "# summary: 3 copied, 0 unchanged, 0 removed, 0 warning(s)" in capsys.readouterr().out


def test_part_code_sends_code_and_other_files_not_the_library(workspace, drive, capsys):
    write(workspace / "projects" / "hello" / "message.txt", "hi")
    write(workspace / "projects" / "hello" / ".vscode" / "cpfiles.txt", "code.py\nmessage.txt\n")
    code, _ = run(workspace, drive, "--part", "code")
    out = capsys.readouterr().out
    assert code == 0
    assert files_on(drive) == {"boot_out.txt", "code.py", "message.txt"}
    assert "# summary: 2 copied, 0 unchanged" in out


def test_part_code_notes_library_files_missing_on_the_board(workspace, drive, capsys):
    run(workspace, drive, "--part", "code")
    out = capsys.readouterr().out
    assert 'NOTE: 3 library file(s) of this experiment are missing on the board or differ from it: run "Copy library to board"' in out


def test_no_note_once_the_library_is_on_the_board(workspace, drive, capsys):
    run(workspace, drive, "--part", "lib")
    capsys.readouterr()
    run(workspace, drive, "--part", "code")
    assert "NOTE:" not in capsys.readouterr().out


def test_part_lib_asks_the_shadow_question_and_part_code_does_not(workspace, drive):
    seed_exp16_board(drive)
    _, asked = run(workspace, drive, "--part", "code", answer="y")
    assert asked == []
    _, asked = run(workspace, drive, "--part", "lib", answer="y")
    assert len(asked) == 1


def test_part_lib_without_a_lib_folder_sends_nothing_and_says_so(workspace, drive, capsys):
    import shutil
    shutil.rmtree(workspace / "projects" / "hello" / "lib")
    code, _ = run(workspace, drive, "--part", "lib")
    out = capsys.readouterr().out
    assert code == 0 and files_on(drive) == {"boot_out.txt"}
    assert "NOTE: this experiment has no library files to send" in out


def test_both_parts_together_equal_the_default(workspace, drive, tmp_path):
    run(workspace, drive, "--part", "lib")
    run(workspace, drive, "--part", "code")
    other = tmp_path / "CIRCUITPY2"
    write(other / "boot_out.txt", BOOT_OUT)
    run(workspace, other)
    assert files_on(drive) == files_on(other)


def test_a_bad_manifest_stops_either_part(workspace, drive, capsys):
    write(workspace / "projects" / "hello" / ".vscode" / "cpfiles.txt", "code.py # the program\n")
    for part in ("lib", "code"):
        code, _ = run(workspace, drive, "--part", part)
        assert code == 1
    assert files_on(drive) == {"boot_out.txt"}
