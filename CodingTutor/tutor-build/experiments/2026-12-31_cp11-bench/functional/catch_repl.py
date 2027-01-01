"""Wait for Alex to press the board's reset button, then try to reach the REPL early. Local only; writes nothing to the board volume.

Waits (up to 120 s) until the serial port disappears and comes back, which is what a reset does. Then, for at most 20 s, sends Ctrl-C every
0.2 s until a ``>>>`` prompt arrives. Logs every byte count and the number of Ctrl-C sent to capture_A.log. One run only; no Ctrl-D, no DTR/RTS toggling.
"""

from __future__ import annotations

import os
import time

import serial

PORT = os.environ["BOARD_PORT"]  # cp11 copy: port of the board under test
LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "capture_A.log")


def log(msg: str) -> None:
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%H:%M:%S')} {msg}\n")
    print(msg, flush=True)


t_end = time.monotonic() + 120
log("catch_repl: waiting for the port to vanish (reset)")
while os.path.exists(PORT):
    if time.monotonic() > t_end:
        log("catch_repl: port never vanished; no reset seen")
        raise SystemExit(1)
    time.sleep(0.02)
log("catch_repl: port gone; waiting for it to return")
while not os.path.exists(PORT):
    if time.monotonic() > t_end:
        log("catch_repl: port did not return")
        raise SystemExit(1)
    time.sleep(0.02)

ser = None
while ser is None:
    try:
        ser = serial.Serial(PORT, 115200, timeout=0.05, write_timeout=1)
    except (serial.SerialException, OSError):
        if time.monotonic() > t_end:
            raise SystemExit("could not open port")
        time.sleep(0.05)
log("catch_repl: port open")

sent = 0
buf = bytearray()
deadline = time.monotonic() + 20
got_prompt = False
while time.monotonic() < deadline and not got_prompt:
    ser.write(b"\x03")
    ser.flush()
    sent += 1
    t1 = time.monotonic() + 0.2
    while time.monotonic() < t1:
        n = ser.in_waiting
        if n:
            buf.extend(ser.read(n))
        else:
            time.sleep(0.01)
    if b">>>" in buf:
        got_prompt = True
ser.close()
log(f"catch_repl: Ctrl-C sent={sent} prompt={got_prompt}")
log("catch_repl: received:\n" + bytes(buf).decode("utf-8", "replace"))
