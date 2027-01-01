"""Import and memory probe (record B1). Host side; run with pyserial. Local only; never copied to the board.

Per repetition: one soft reboot (Ctrl-D) then Ctrl-C to the REPL, then in the raw REPL: free heap before and after importing each Exp16 library module,
in a fixed order, plus platform facts. Output lines: ``M,<module>,<free_before>,<free_after>,<delta>``; ``F,<key>,<value>`` for facts.

Usage: BOARD_PORT=/dev/cu.usbmodem... python mem_probe.py <outfile> [repetitions]
"""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "perf"))
import run_serial as rs  # noqa: E402

DEVICE = r'''
import gc, sys, os, microcontroller
gc.collect()
print("F,version,%s" % sys.version)
print("F,uname_release,%s" % os.uname().release)
try:
    print("F,cpu_architecture,%s" % microcontroller.cpu.architecture)
except Exception as e:
    print("F,cpu_architecture,unavailable (%s)" % type(e).__name__)
print("F,uid,%s" % "".join("%02X" % b for b in microcontroller.cpu.uid))
print("F,mem_free_start,%d" % gc.mem_free())
print("F,mem_alloc_start,%d" % gc.mem_alloc())
names = ["asyncio", "adafruit_ticks", "buttons", "leds", "display", "display.core", "display.icons", "display.icon_sets",
         "display.text_layout", "display.bitmap_codec", "display.geometry", "display.font_makecode_5", "planetx",
         "planetx.ports", "planetx.i2c", "planetx.motor", "planetx.neopixel", "planetx.button", "planetx.crash",
         "planetx.light", "planetx.direction"]
first = None
for name in names:
    gc.collect()
    before = gc.mem_free()
    if first is None:
        first = before
    try:
        __import__(name)
        status = "ok"
    except Exception as e:
        status = "ERR %s %s" % (type(e).__name__, e)
    gc.collect()
    after = gc.mem_free()
    print("M,%s,%d,%d,%d,%s" % (name, before, after, before - after, status))
print("F,mem_free_after_all,%d" % gc.mem_free())
print("F,mem_used_by_imports,%d" % (first - gc.mem_free()))
print("MEM_END")
'''


def main() -> None:
    out_path = sys.argv[1]
    reps = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    budget = rs.Budget()
    with open(out_path, "w", encoding="utf-8") as out:
        for rep in range(1, reps + 1):
            ser = rs.open_port()
            try:
                rs.interrupt_to_prompt(ser, budget, allow_one_reboot=False)
                budget.note_restart("Ctrl-D soft reboot for a clean heap, repetition %d" % rep)
                ser.write(b"\x04")
                ser.flush()
                rs._read_until(ser, b"REPL", 15.0)
                time.sleep(0.5)
                rs.interrupt_to_prompt(ser, budget, allow_one_reboot=False)
                stdout, stderr = rs.raw_exec(ser, DEVICE, 30.0)
            finally:
                ser.close()
            out.write("# repetition %d\n" % rep)
            out.write(stdout.decode("utf-8", "replace").replace("\r\n", "\n"))
            if stderr:
                out.write("# stderr: " + stderr.decode("utf-8", "replace") + "\n")
            out.flush()
            print("repetition", rep, "done", flush=True)


main()
