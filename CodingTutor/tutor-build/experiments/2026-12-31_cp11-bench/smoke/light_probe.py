"""Light sensor probe over the raw REPL (record B5). Host side; needs pyserial and BOARD_PORT. Never copied to the board.

The board waits 10 s, then reads the PlanetX light sensor on J1 50 times, 0.5 s apart, and prints ``L,<index>,<lux>,<raw u16>``.
Used to tell a covered sensor (lux near 0) from a floating or stuck input.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "perf"))
import run_serial as rs  # noqa: E402

DEVICE = r'''
import time
from planetx import Nezha2, PlanetXLightSensor
s = PlanetXLightSensor(port=Nezha2.J1)
print("L_BEGIN")
time.sleep(10)
for i in range(50):
    print("L,%d,%d,%d" % (i, s.lux(), s._adc.value))
    time.sleep(0.5)
print("L_END")
s.deinit()
'''

ser = rs.open_port()
try:
    rs.interrupt_to_prompt(ser, rs.Budget(), allow_one_reboot=False)
    out, err = rs.raw_exec(ser, DEVICE, 60.0)
finally:
    ser.close()
print(out.decode("utf-8", "replace"))
if err:
    print("STDERR", err.decode("utf-8", "replace"))
