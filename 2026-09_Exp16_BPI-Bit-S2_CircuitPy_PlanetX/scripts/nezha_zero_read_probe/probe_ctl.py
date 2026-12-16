"""Send one command line to a board script that serves commands over USB serial and print its output up to the ``END`` line.

Works with ``pacing_probe.py`` and ``pause_tools_bench.py`` (command ``go``). Needs pyserial (``pip install pyserial``).

Usage:
    python probe_ctl.py "pat PAIR_RO 0 0 200 0"
    python probe_ctl.py "sweep 0 500 20" --timeout 400 --log probe.log

The port is the first ``/dev/cu.usbmodem*`` (macOS) or ``/dev/ttyACM*`` (Linux) unless ``--port`` names one (on Windows, for example ``COM5``). Every
call opens the port, sends the command, collects lines until one starts with ``END `` or the timeout passes, closes the port and appends the exchange
to the ``--log`` file if one is given. Exit status 0 when an ``END`` line arrived, 1 when the timeout passed first.
"""

import argparse
import datetime
import glob
import sys
import time

import serial


def find_port() -> str:
    for pattern in ("/dev/cu.usbmodem*", "/dev/ttyACM*"):
        matches = sorted(glob.glob(pattern))
        if matches:
            return matches[0]
    sys.exit("no serial port found; pass --port")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", help="one command line for the board script, for example 'canary'")
    parser.add_argument("--timeout", type=float, default=120.0, help="seconds to wait for the END line (default 120)")
    parser.add_argument("--port", help="serial port (default: first USB serial port found)")
    parser.add_argument("--log", help="append the exchange to this file")
    args = parser.parse_args()

    port = serial.Serial(args.port or find_port(), 115200, timeout=0.2)
    port.reset_input_buffer()
    port.write((args.command + "\r\n").encode())
    deadline = time.time() + args.timeout
    buffer = b""
    lines = []
    finished = False
    while time.time() < deadline and not finished:
        chunk = port.read(4096)
        if not chunk:
            continue
        buffer += chunk
        while b"\n" in buffer:
            raw, buffer = buffer.split(b"\n", 1)
            line = raw.decode("utf-8", "replace").rstrip("\r")
            lines.append(line)
            print(line, flush=True)
            if line.startswith("END "):
                finished = True
    port.close()
    if args.log:
        with open(args.log, "a", encoding="utf-8") as log:
            log.write(f"### {datetime.datetime.now().isoformat(timespec='seconds')} {args.command}\n" + "\n".join(lines) + "\n")
    if not finished:
        print("(no END line within the timeout)")
    return 0 if finished else 1


if __name__ == "__main__":
    sys.exit(main())
