Power-cycled Nazha (not disconnecting the BPI-Bit-S2 board)
ran `2026-09_Exp16_BPI-Bit-S2_CircuitPy_PlanetX/code_stage4d.py` based on git commit 10e9140b0f0db6b769aa89f3400b97457e4b8280

---


=== M13: zero command details: turns dropped or kept, path byte 3, stop on the way home ===
[M13] motor 3 reads 0; turning it 200 degrees first
[M13] motor 4 reads 0; turning it 200 degrees first
[M13] (a) from 18722 tenths: zero command, first samples [(9, 668, 6), (57, 516, 213), (201, 5, 303)], end count 0: turns dropped (count 0)
[M13] (a) from -18722 tenths: zero command, first samples [(9, -713, 11), (57, -558, 168), (201, 0, 329)], end count 0: turns dropped (count 0)
[M13] (b) path byte 3 from 900 to the angle 180: end -1802 (range -1805 to 900): went DOWN the long way: 3 forces the falling direction
[M13] (b) path byte 3 from 302 to the angle 90: end -2700 (range -2700 to 302): went DOWN the long way: 3 forces the falling direction
[M13] (c) zero command from 1500, stop after 100 ms, then the count every 100 ms: [253, -1, -1, 0, 0, 0, 0, 0, 0, 0]: the shaft went on home
RESULT M13 INFO: (a) from 18722 tenths: zero command, first samples [(9, 668, 6), (57, 516, 213), (201, 5, 303)], end count 0: turns dropped (count 0) | (a) from -18722 tenths: zero command, first samples [(9, -713, 11), (57, -558, 168), (201, 0, 329)], end count 0: turns dropped (count 0) | (b) path byte 3 from 900 to the angle 180: end -1802 (range -1805 to 900): went DOWN the long way: 3 forces the falling direction | (b) path byte 3 from 302 to the angle 90: end -2700 (range -2700 to 302): went DOWN the long way: 3 forces the falling direction | (c) zero command from 1500, stop after 100 ms, then the count every 100 ms: [253, -1, -1, 0, 0, 0, 0, 0, 0, 0]: the shaft went on home
RESULTS M0=- M1=- M2=- M3=- M4=- M5=- M6=- M7=- M8=- M9=- M10=- M11=- M12=- M13=INFO M14=ERROR




---


Power-cycled Nazha (not disconnecting the BPI-Bit-S2 board)
ran `2026-09_Exp16_BPI-Bit-S2_CircuitPy_PlanetX/code_stage4d.py` based on git commit 10e9140b0f0db6b769aa89f3400b97457e4b8280

---

=== M14: pause of about 3 ms after a command inside a read (can kill the reads) ===
[M14] motor 3 reads 0; turning it 200 degrees first
[M14] motor 4 reads 0; turning it 200 degrees first
[M14] seed 23
[M14] 3500 us: counted 30 of 30 (too long 0): right 30, zero 0, other 0, error 0; real pause min 3540 us, median 3570 us, max 3692 us
[M14] 3000 us: counted 57 of 60 (too long 3): right 57, zero 0, other 0, error 0; real pause min 3051 us, median 3082 us, max 3173 us
[M14] 2500 us: counted 30 of 30 (too long 0): right 30, zero 0, other 0, error 0; real pause min 2532 us, median 2563 us, max 2655 us
RESULT M14 INFO: seed 23; reads alive in every row; 3500 us: counted 30 of 30 (too long 0): right 30, zero 0, other 0, error 0; real pause min 3540 us, median 3570 us, max 3692 us | 3000 us: counted 57 of 60 (too long 3): right 57, zero 0, other 0, error 0; real pause min 3051 us, median 3082 us, max 3173 us | 2500 us: counted 30 of 30 (too long 0): right 30, zero 0, other 0, error 0; real pause min 2532 us, median 2563 us, max 2655 us
RESULTS M0=- M1=- M2=- M3=- M4=- M5=- M6=- M7=- M8=- M9=- M10=- M11=- M12=- M13=INFO M14=INFO


