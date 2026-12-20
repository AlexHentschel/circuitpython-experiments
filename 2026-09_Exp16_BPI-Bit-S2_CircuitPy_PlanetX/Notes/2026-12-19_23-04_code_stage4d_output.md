Power-cycled Nazha (not disconnecting the BPI-Bit-S2 board)
ran `2026-09_Exp16_BPI-Bit-S2_CircuitPy_PlanetX/code_stage4d.py` based on git commit 10e9140b0f0db6b769aa89f3400b97457e4b8280

---


Code stopped by auto-reload. Reloading soon.
soft reboot
code.py output:
I2C devices that answer on the Nezha2 bus: ['0x10'] (0x10 is the motor controller)
Stage 4d: motor read bench. Motors on M3 and M4. C (blue) go, D (red) stop, B next, A previous. The experiments:
  M0: settle sweep: how short can the wait be
  M1: reply buffer: one for all motors or one per motor
  M2: a command in the window between request and reply
  M3: requests that are never read
  M4: polling versus a move in progress
  M5: library capacity: pollers, spinner, ticker
  M6: ports without a motor
  M7: interrupted read and its retry
  M8: a second frame right after an absolute move
  M9: the zero command, and a second frame right after it
  M10: absolute move after many turns: unwind or nearest
  M11: where the zero command goes: power-on pose or a fixed home (first after a power cycle)
  M12: zero command by eye: a pointer on M3, four rounds, one per Nezha power cycle
  M13: zero command details: turns dropped or kept, path byte 3, stop on the way home
  M14: pause of about 3 ms after a command inside a read (can kill the reads)
Run order (the bench selects the next one itself): M0, M1, M3, M4, M5, M6, M10, M2, M7, M8, M9. The last two can kill the reads (Nezha off and on).
selected M0: settle sweep: how short can the wait be
selected M14: pause of about 3 ms after a command inside a read (can kill the reads)
selected M13: zero command details: turns dropped or kept, path byte 3, stop on the way home

=== M13: zero command details: turns dropped or kept, path byte 3, stop on the way home ===
[M13] motor 3 reads 0; turning it 1187 degrees first
[M13] motor 4 reads 0; turning it 1187 degrees first
[M13] (a) from 18722 tenths: zero command, first samples [(10, 696, 23), (58, 534, 180), (199, 3, 312)], end count 0: turns dropped (count 0)
[M13] (a) from -18722 tenths: zero command, first samples [(10, -702, 1), (57, -553, 195), (200, 0, 341)], end count 0: turns dropped (count 0)
[M13] (b) path byte 3 from 897 to the angle 180: end -1802 (range -1802 to 863): went DOWN the long way: 3 forces the falling direction
[M13] (b) path byte 3 from 300 to the angle 90: end -2700 (range -2700 to 300): went DOWN the long way: 3 forces the falling direction
[M13] (c) zero command from 1500, stop after 100 ms, then the count every 100 ms: [248, -1, -1, 0, 0, 0, 0, 0, 0, 0]: the shaft went on home
RESULT M13 INFO: (a) from 18722 tenths: zero command, first samples [(10, 696, 23), (58, 534, 180), (199, 3, 312)], end count 0: turns dropped (count 0) | (a) from -18722 tenths: zero command, first samples [(10, -702, 1), (57, -553, 195), (200, 0, 341)], end count 0: turns dropped (count 0) | (b) path byte 3 from 897 to the angle 180: end -1802 (range -1802 to 863): went DOWN the long way: 3 forces the falling direction | (b) path byte 3 from 300 to the angle 90: end -2700 (range -2700 to 300): went DOWN the long way: 3 forces the falling direction | (c) zero command from 1500, stop after 100 ms, then the count every 100 ms: [248, -1, -1, 0, 0, 0, 0, 0, 0, 0]: the shaft went on home
RESULTS M0=- M1=- M2=- M3=- M4=- M5=- M6=- M7=- M8=- M9=- M10=- M11=- M12=- M13=INFO M14=-

selected M14: pause of about 3 ms after a command inside a read (can kill the reads)
selected M13: zero command details: turns dropped or kept, path byte 3, stop on the way home
selected M14: pause of about 3 ms after a command inside a read (can kill the reads)

=== M14: pause of about 3 ms after a command inside a read (can kill the reads) ===
[M14] seed 38417
[M14] 3500 us: counted 30 of 30 (too long 0): right 30, zero 0, other 0, error 0; real pause min 3570 us, median 3570 us, max 3692 us
[M14] 3000 us: counted 57 of 60 (too long 3): right 57, zero 0, other 0, error 0; real pause min 3051 us, median 3082 us, max 3173 us
RESULT M14 ERROR: the reads died in row 2500 us, trial 11, motor 4, stop (real pause 2624 us; second reply 0): motor 3 reads angle 0 twice in a row. Switch the Nezha off and on, press Ctrl-D in the serial console, then go on with the experiments that have not run yet
RESULTS M0=- M1=- M2=- M3=- M4=- M5=- M6=- M7=- M8=- M9=- M10=- M11=- M12=- M13=INFO M14=ERROR




