"""Serial capture for the hands-on runs (smoke, motor bench). Local only; never copied to the board. Never toggles DTR/RTS.

Usage: BOARD_PORT=... python capture.py <log path> <timeout_s> <end marker> [--reboot]
``--reboot`` sends one Ctrl-D first (soft reboot, runs code.py; needed when the board sits in the REPL, because a file write does not start code.py there).
Stops at the first line that contains the end marker, or at the timeout (then prints CAPTURE_TIMEOUT).
"""
import os
import sys
import time

import serial

log_path, timeout_s, marker = sys.argv[1], float(sys.argv[2]), sys.argv[3].encode()
ser = serial.Serial(os.environ["BOARD_PORT"], 115200, timeout=0.05, write_timeout=2)
if "--reboot" in sys.argv:
    ser.write(b"\x03")
    ser.flush()
    time.sleep(0.4)
    ser.write(b"\x04")
    ser.flush()
buf = bytearray()
end = time.monotonic() + timeout_s
with open(log_path, "wb") as log:
    while time.monotonic() < end:
        n = ser.in_waiting
        if n:
            chunk = ser.read(n)
            buf.extend(chunk)
            log.write(chunk)
            log.flush()
            sys.stdout.buffer.write(chunk)
            sys.stdout.buffer.flush()
            if marker in buf:
                time.sleep(1.0)
                tail = ser.read(ser.in_waiting)
                log.write(tail)
                sys.stdout.buffer.write(tail)
                break
        else:
            time.sleep(0.02)
    else:
        print("\nCAPTURE_TIMEOUT", flush=True)
ser.close()
