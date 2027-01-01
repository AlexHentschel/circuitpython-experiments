"""Run the compiled bytecode bench on the board and stream its output to a log. Local only.

Usage: BOARD_PORT=/dev/cu.usbmodem... python run_bench.py <log path>
Needs /bench_all.mpy (or /$BENCH_MODULE.mpy) on the drive. Ctrl-C to the REPL, then raw REPL ``import bench_all`` (no reboot), capture until BENCH_END.
"""
import os
import sys

import run_serial as rs

log_path = sys.argv[1]
ser = rs.open_port()
try:
    rs.interrupt_to_prompt(ser, rs.Budget(), allow_one_reboot=False)
    rs.raw_exec_stream(ser, "import %s\n" % os.environ.get("BENCH_MODULE", "bench_all"), 1500.0, log_path)
finally:
    ser.close()
