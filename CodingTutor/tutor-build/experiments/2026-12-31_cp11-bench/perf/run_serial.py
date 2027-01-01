"""Drive the attached board's REPL from the shell.

Local only. This file is never copied to CIRCUITPY.

Budget (this task, Alex 2026-11-16): at most 10 write sessions to the drive
and 20 board restarts. A write session is one copy onto /Volumes/CIRCUITPY.
A restart is a soft reboot (Ctrl-D in the friendly REPL) or a reload caused
by a drive write. Ctrl-C is an interrupt, not a restart. If the board goes
silent, this script uses at most one restart, then returns a stuck status
so the caller can stop and ask for a replug.
"""

from __future__ import annotations

import os
import sys
import time

import serial

PORT = os.environ["BOARD_PORT"]  # cp11 copy: port of the board under test
BAUD = 115200


class BoardStuck(RuntimeError):
    pass


class Budget:
    def __init__(self) -> None:
        self.restarts = 0
        self.restart_limit = 20

    def note_restart(self, why: str) -> None:
        self.restarts += 1
        print(f"RESTART {self.restarts}/{self.restart_limit}: {why}", flush=True)
        if self.restarts > self.restart_limit:
            raise BoardStuck(f"restart budget exceeded ({why})")


def open_port() -> serial.Serial:
    # Do not toggle DTR/RTS after open. The read-only capture left the
    # running program in place, so a plain open is not a reset on this port.
    ser = serial.Serial(PORT, BAUD, timeout=0.05, write_timeout=2)
    return ser


def _read_for(ser: serial.Serial, seconds: float) -> bytes:
    end = time.monotonic() + seconds
    chunks = []
    while time.monotonic() < end:
        waiting = ser.in_waiting
        if waiting:
            chunks.append(ser.read(waiting))
        else:
            time.sleep(0.02)
    return b"".join(chunks)


def _read_until(ser: serial.Serial, marker: bytes, timeout: float) -> bytes:
    end = time.monotonic() + timeout
    buf = bytearray()
    while time.monotonic() < end:
        waiting = ser.in_waiting
        if waiting:
            buf.extend(ser.read(waiting))
            if marker in buf:
                return bytes(buf)
        else:
            time.sleep(0.02)
    return bytes(buf)


def interrupt_to_prompt(ser: serial.Serial, budget: Budget, allow_one_reboot: bool) -> bytes:
    """Ctrl-C until a friendly prompt. One soft reboot only if that fails."""
    ser.reset_input_buffer()
    ser.write(b"\x03")
    ser.flush()
    time.sleep(0.3)
    ser.write(b"\x03")
    ser.flush()
    text = _read_until(ser, b">>>", 4.0)
    if b">>>" in text:
        return text
    if not allow_one_reboot:
        raise BoardStuck("no REPL prompt after Ctrl-C:\n" + text.decode("utf-8", "replace"))
    print("no prompt after Ctrl-C; one soft reboot", flush=True)
    budget.note_restart("Ctrl-D soft reboot after Ctrl-C got no prompt")
    ser.write(b"\x04")
    ser.flush()
    text = _read_until(ser, b">>>", 20.0)
    if b">>>" not in text:
        raise BoardStuck("board silent after one soft reboot:\n" + text.decode("utf-8", "replace"))
    # Land on a quiet prompt. A second Ctrl-C stops code.py if the reboot ran it.
    ser.write(b"\x03")
    ser.flush()
    more = _read_until(ser, b">>>", 6.0)
    return text + more


def raw_exec_stream(ser: serial.Serial, source: str, timeout: float, log_path: str) -> bytes:
    """Run source in raw REPL and print output as it arrives. Does not reboot."""
    ser.write(b"\x01")
    ser.flush()
    banner = _read_until(ser, b"raw REPL", 3.0)
    if b"raw REPL" not in banner:
        ser.write(b"\x02")
        ser.flush()
        raise BoardStuck("raw REPL not entered:\n" + banner.decode("utf-8", "replace"))
    payload = source.encode("utf-8")
    if not payload.endswith(b"\n"):
        payload += b"\n"
    ser.write(payload)
    ser.write(b"\x04")
    ser.flush()
    end = time.monotonic() + timeout
    buf = bytearray()
    log = open(log_path, "wb")
    try:
        while time.monotonic() < end:
            waiting = ser.in_waiting
            if waiting:
                chunk = ser.read(waiting)
                buf.extend(chunk)
                log.write(chunk)
                log.flush()
                sys.stdout.buffer.write(chunk)
                sys.stdout.buffer.flush()
                if b"BENCH_END" in buf and buf.count(b"\x04") >= 2:
                    break
                if buf.count(b"\x04") >= 2 and b"BENCH_BEGIN" in buf:
                    break
            else:
                time.sleep(0.05)
        else:
            print("\nSTREAM_TIMEOUT", flush=True)
    finally:
        log.close()
    ser.write(b"\x02")
    ser.flush()
    _read_for(ser, 0.3)
    return bytes(buf)


def raw_exec(ser: serial.Serial, source: str, timeout: float) -> tuple[bytes, bytes]:
    """Run source in raw REPL. Returns (stdout, stderr). Does not reboot."""
    ser.write(b"\x01")
    ser.flush()
    banner = _read_until(ser, b"raw REPL", 3.0)
    if b"raw REPL" not in banner:
        ser.write(b"\x02")
        ser.flush()
        raise BoardStuck("raw REPL not entered:\n" + banner.decode("utf-8", "replace"))
    payload = source.encode("utf-8")
    if not payload.endswith(b"\n"):
        payload += b"\n"
    ser.write(payload)
    ser.write(b"\x04")
    ser.flush()
    buf = _read_until(ser, b"\x04", timeout)
    # A successful raw reply is: OK <stdout> \x04 <stderr> \x04
    # Keep reading briefly for the closing marker if stderr is still coming.
    if buf.count(b"\x04") < 2:
        buf += _read_for(ser, 0.4)
    ser.write(b"\x02")  # back to friendly REPL; not a reboot
    ser.flush()
    _read_for(ser, 0.3)
    if not buf.startswith(b"OK") and b"OK" not in buf[:16]:
        return buf, b""
    ok_at = buf.find(b"OK")
    rest = buf[ok_at + 2 :]
    parts = rest.split(b"\x04")
    stdout = parts[0] if parts else b""
    stderr = parts[1] if len(parts) > 1 else b""
    return stdout, stderr
