"""Group A driver. Local only; never copied to CIRCUITPY.

Usage: run_A.py [--ctrl-c] SECTION [SECTION ...]

Sends each section of functional.py (all but A1 and PRE with the PRE text in front, one raw-REPL run each) (marker line ``#@@ NAME TIMEOUT_S``) through the raw REPL and prints the board's reply, appending it to
capture_A.log. ``--ctrl-c`` sends one Ctrl-C first (a second only if no ``>>>`` prompt came back) and reports how many were sent.
Never writes to the CIRCUITPY volume, never sends Ctrl-D, never toggles DTR/RTS. Section A1 is also run under CPython and compared.
"""

from __future__ import annotations

import io
import re
import os
import sys
import time
from contextlib import redirect_stdout
from pathlib import Path

import serial

HERE = Path(__file__).resolve().parent
PORT = os.environ["BOARD_PORT"]  # cp11 copy: port of the board under test
LOG = Path(os.environ.get("RUN_LOG", str(HERE / "capture_A.log")))  # cp11 copy: RUN_LOG sets the capture file


def sections() -> dict[str, tuple[int, str]]:
    out: dict[str, tuple[int, str]] = {}
    name = None
    buf: list[str] = []
    timeout = 0
    for line in (HERE / "functional.py").read_text(encoding="utf-8").splitlines(keepends=True):
        m = re.match(r"#@@ (\S+) (\d+)", line)
        if m:
            if name:
                out[name] = (timeout, "".join(buf))
            name, timeout, buf = m.group(1), int(m.group(2)), []
        else:
            buf.append(line)
    if name:
        out[name] = (timeout, "".join(buf))
    return out


def read_until(ser: serial.Serial, marker: bytes, timeout: float) -> bytes:
    end = time.monotonic() + timeout
    buf = bytearray()
    while time.monotonic() < end:
        n = ser.in_waiting
        if n:
            buf.extend(ser.read(n))
            if marker in buf:
                break
        else:
            time.sleep(0.02)
    return bytes(buf)


def read_for(ser: serial.Serial, seconds: float) -> bytes:
    end = time.monotonic() + seconds
    buf = bytearray()
    while time.monotonic() < end:
        n = ser.in_waiting
        if n:
            buf.extend(ser.read(n))
        else:
            time.sleep(0.02)
    return bytes(buf)


def ctrl_c(ser: serial.Serial) -> int:
    sent = 0
    ser.reset_input_buffer()
    for _ in range(2):
        ser.write(b"\x03")
        ser.flush()
        sent += 1
        text = read_until(ser, b">>>", 4.0)
        if b">>>" in text:
            log(f"CTRL-C x{sent} -> prompt\n{text.decode('utf-8', 'replace')}")
            return sent
    raise SystemExit("no REPL prompt after two Ctrl-C; ask Alex to reset the board (no retry loop)")


def log(text: str) -> None:
    with LOG.open("a", encoding="utf-8") as f:
        f.write(text if text.endswith("\n") else text + "\n")


def raw_exec(ser: serial.Serial, source: str, timeout: float) -> tuple[str, str]:
    ser.write(b"\x01")
    ser.flush()
    banner = read_until(ser, b"raw REPL", 3.0)
    if b"raw REPL" not in banner:
        ser.write(b"\x02")
        raise SystemExit("raw REPL not entered:\n" + banner.decode("utf-8", "replace"))
    payload = source.encode("utf-8")
    if not payload.endswith(b"\n"):
        payload += b"\n"
    for i in range(0, len(payload), 128):
        ser.write(payload[i : i + 128])
        ser.flush()
        time.sleep(0.01)
    ser.write(b"\x04")
    ser.flush()
    end = time.monotonic() + timeout
    buf = bytearray()
    while time.monotonic() < end:
        n = ser.in_waiting
        if n:
            buf.extend(ser.read(n))
            if buf.count(b"\x04") >= 2:
                break
        else:
            time.sleep(0.02)
    else:
        log("STREAM_TIMEOUT")
    ser.write(b"\x02")
    ser.flush()
    read_for(ser, 0.3)
    text = bytes(buf)
    ok = text.find(b"OK")
    parts = text[ok + 2 :].split(b"\x04") if ok >= 0 else [text, b""]
    return parts[0].decode("utf-8", "replace"), (parts[1].decode("utf-8", "replace") if len(parts) > 1 else "")


def host_a1(source: str) -> str:
    buf = io.StringIO()
    with redirect_stdout(buf):
        exec(compile(source, "A1", "exec"), {})
    return buf.getvalue()


def main(argv: list[str]) -> None:
    do_ctrl_c = "--ctrl-c" in argv
    names = [a for a in argv if not a.startswith("--")]
    secs = sections()
    ser = serial.Serial(PORT, 115200, timeout=0.05, write_timeout=2)
    try:
        if do_ctrl_c:
            print(f"Ctrl-C sent: {ctrl_c(ser)}", flush=True)
        for name in names:
            timeout, src = secs[name]
            if name not in ("A1", "PRE", "B1D", "GAP"):
                src = secs["PRE"][1] + src  # a raw-REPL run starts with fresh globals, so every section carries the setup
            log(f"\n##### {name} at {time.strftime('%H:%M:%S')}")
            stdout, stderr = raw_exec(ser, src, timeout)
            log(stdout)
            print(stdout, end="" if stdout.endswith("\n") else "\n", flush=True)
            if stderr.strip():
                log("STDERR:\n" + stderr)
                print("STDERR:\n" + stderr, flush=True)
            if name == "A1":
                device = {ln.split(",")[1]: ln.split(",", 3)[3] for ln in stdout.splitlines() if ln.startswith("A1,")}
                host = {ln.split(",")[1]: ln.split(",", 3)[3] for ln in host_a1(src).splitlines() if ln.startswith("A1,")}
                diff = [k for k in host if device.get(k) != host[k]]
                for k in diff:
                    msg = f"A1,{k},DIFF,device={device.get(k)} cpython={host[k]}"
                    log(msg)
                    print(msg)
                verdict = f"A1,verdict,INFO,{len(diff)} of {len(host)} cases differ from CPython: {diff}"
                log(verdict)
                print(verdict)
    finally:
        ser.close()


if __name__ == "__main__":
    main(sys.argv[1:])
