"""Run ``pacing_probe.py`` on the host against a fake Nezha controller, to check the script logic before it goes on the board.

Usage: python probe_host_dry_run.py scripts/nezha_zero_read_probe/pacing_probe.py "ping" "canary" "pat PAIR_RO 0 0 3 0"

The fake answers like a healthy controller (one reply buffer, the last request wins; a move advances the angle by 6 degrees per read; the speed read
returns 300 while a move is pending). It cannot reproduce the zero-read bug or timing, so a pass here says only that the script runs. The real
sleeps are kept, so a command takes as long as on the board (a canary about 1.5 s, a pair 0.35 s).
"""

import builtins
import sys
import time
import types


class FakeController:
    def __init__(self):
        self.angle = {3: 1000, 4: 1000}  # tenths of a degree, nonzero so the probe's zero checks work
        self.target = {}
        self.direction = {}
        self.pending = None

    def advance(self, port):
        if self.target.get(port, 0) > 0:
            step = min(60, self.target[port])
            self.target[port] -= step
            self.angle[port] = (self.angle[port] + self.direction[port] * step) % 3600


class FakeI2C:
    def __init__(self, *args, **kwargs):
        self.controller = FakeController()

    def deinit(self):
        pass

    def try_lock(self):
        return True

    def unlock(self):
        pass

    def scan(self):
        return [0x10]

    def writeto(self, address, frame):
        controller = self.controller
        port, opcode = frame[2], frame[4]
        if opcode == 0x70:
            controller.target[port] = (frame[5] << 8 | frame[7]) * 10
            controller.direction[port] = 1 if frame[3] == 1 else -1
        elif opcode == 0x5F:
            controller.target[port] = 0
        elif opcode in (0x46, 0x47, 0x88):
            controller.pending = (opcode, port)

    def readfrom_into(self, address, buffer):
        controller = self.controller
        opcode, port = controller.pending
        if opcode == 0x46:
            controller.advance(port)
            buffer[:] = (controller.angle[port] & 0xFFFFFFFF).to_bytes(4, "little")
        elif opcode == 0x47:
            buffer[:] = (300 if controller.target.get(port, 0) > 0 else 0).to_bytes(2, "little")
        else:
            buffer[:] = bytes([1, 0, 3])


def main() -> None:
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    path, commands = sys.argv[1], iter(sys.argv[2:])
    board = types.ModuleType("board")
    board.IO19, board.IO20 = 19, 20
    microcontroller = types.ModuleType("microcontroller")
    microcontroller.delay_us = lambda us: time.sleep(us / 1e6)
    busio = types.ModuleType("busio")
    busio.I2C = FakeI2C
    sys.modules.update({"board": board, "microcontroller": microcontroller, "busio": busio})

    def fake_input():
        try:
            return next(commands)
        except StopIteration:
            raise SystemExit(0) from None

    builtins.input = fake_input
    exec(compile(open(path, encoding="utf-8").read(), path, "exec"), {"__name__": "__main__"})


if __name__ == "__main__":
    main()
