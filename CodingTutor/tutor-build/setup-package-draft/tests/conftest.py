"""Shared fixtures: the scripts under test are imported from ../scripts; every test works in pytest's temporary folders."""

import os
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

BOOT_OUT = "Adafruit CircuitPython 10.3.2 on 2026-11-11; BPI-Bit-S2 with ESP32S2\nBoard ID:bpi_bit_s2\nUID:0740D10F0B4B\n"


def write(path: Path, content: str = "x", mtime: float = 1_700_000_000.0) -> Path:
    """Write a text file (making folders) and set its modification time."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    os.utime(path, (mtime, mtime))
    return path


def snapshot(root: Path) -> dict:
    """Map every file below root to (bytes, mtime in ns), and every folder to None: what a test compares before and after."""
    state = {}
    for p in sorted(root.rglob("*")):
        state[p.relative_to(root).as_posix()] = (p.read_bytes(), p.stat().st_mtime_ns) if p.is_file() else None
    return state


@pytest.fixture
def workspace(tmp_path):
    """A Tutor workspace with one experiment: code.py, lib/planetx/motor.mpy, lib/display/__init__.mpy, a README.md and a cache folder."""
    ws = tmp_path / "ws"
    exp = ws / "projects" / "hello"
    write(exp / "code.py", "print('hi')\n")
    write(exp / "lib" / "planetx" / "motor.mpy", "MPY-motor")
    write(exp / "lib" / "planetx" / "__init__.mpy", "MPY-init")
    write(exp / "lib" / "display" / "__init__.mpy", "MPY-display")
    write(exp / "lib" / "README.md", "docs")
    write(exp / "lib" / ".DS_Store", "finder")
    write(exp / "lib" / "planetx" / "__pycache__" / "motor.cpython-313.pyc", "cache")
    write(exp / "lib" / "planetx" / "motor.pyc", "cache")
    write(exp / "lib" / "planetx" / "._motor.mpy", "apple")
    return ws


@pytest.fixture
def drive(tmp_path):
    """A fake CIRCUITPY drive: boot_out.txt only."""
    d = tmp_path / "CIRCUITPY"
    write(d / "boot_out.txt", BOOT_OUT)
    return d
