# Nezha zero-read bug: probe scripts

Board and host scripts that reproduce the experiments of the "Board findings: the zero-read bug" section in
[`Notes/hardware/EF05071_smart-brick-motor.md`](../../Notes/hardware/EF05071_smart-brick-motor.md). That note holds the background, the conclusions and the
run catalogue (every run with its exact command); this folder holds the tools.

| File | Runs on | Purpose |
|---|---|---|
| `pacing_probe.py` | the BPI-Bit-S2, deployed as `/code.py` | serves commands over USB serial; sends frame patterns to the Nezha motor controller (`0x10`) with chosen pauses and reports whether the angle and speed reads die (command list in its docstring) |
| `pause_tools_bench.py` | the BPI-Bit-S2, deployed as `/code.py` | no bus traffic; measures the cost and resolution of `supervisor.ticks_ms()`, `time.monotonic_ns()`, `time.sleep` and `asyncio.sleep_ms`; start it by sending `go` |
| `probe_ctl.py` | the host | sends one command line over USB serial, prints the board's answer up to the `END` line, optionally appends it to a log file |
| `probe_host_dry_run.py` | the host | runs `pacing_probe.py` against a fake controller to check the script logic after an edit (it cannot show the bug) |

## Run it

Needs: BPI-Bit-S2 with CircuitPython 10.3.0, Nezha2 expansion board with two EF05071 smart motors on M3 and M4 (nothing on the shafts), pyserial on the host.

1. Power the Nezha and connect the motors, then give the BPI-Bit-S2 USB power. Copy `pacing_probe.py` to the board as `code.py`.
2. `python scripts/nezha_zero_read_probe/probe_ctl.py "reset" --log probe.log` must print `... ok: V 1.0.x ...`. If it prints `DEAD`, power-cycle the Nezha (not only the board) and send `reset` again.
3. `rot 3 1187 1` and `rot 4 1187 1` turn each motor 3 full turns plus 107 degrees (nonzero angles, new rest position).
4. Send the commands of the catalogue, for example `pat PAIR_RS 0 0 20 0` (expected: the reads die at pair 1, `RESULT ... KILLED THE READS`) or `sweep 0 1000 20` (expected: `SURVIVED`). Put tests that
   probably do not kill first and one that does last; every kill needs a Nezha power cycle before the next run.

Keep the shafts clear, and do not repeat the same small movement hundreds of times: the pair kinds vary amount and direction on purpose.

[`MAKECODE.md`](MAKECODE.md) describes how to trigger the bug from a micro:bit with raw MakeCode I2C blocks (not yet run) and why the vendor's own blocks cannot.
