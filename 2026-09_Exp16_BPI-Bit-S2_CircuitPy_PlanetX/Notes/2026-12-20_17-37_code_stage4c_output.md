Power-cycled Nazha (not disconnecting the BPI-Bit-S2 board)
ran `2026-09_Exp16_BPI-Bit-S2_CircuitPy_PlanetX/code_stage4c.py` based on git commit db25d1150a1cb130ded4fe653fe12f0d5c8e2eea

---

Code stopped by auto-reload. Reloading soon.
soft reboot
code.py output:
I2C devices that answer on the Nezha2 bus: ['0x10'] (0x10 is the motor controller)
Nezha motor controller firmware version: V 1.0.2 (raw 01 00 02)
Stage 4c: motor test bench. Motors on M3, M4.
C (blue) go, D (red) stop, B next, A previous. The experiments:
  E0: rest readings, one small turn per motor
  E1: start at 20/50/100 percent, one motor at a time
  E2: both motors: start at different speeds
  E3: both motors: turn at different speeds with gather
  E4: leak test: a fast turn starts while a slow turn runs
  E5: raw frames: speed limit with a motor number
  E6: raw frames: port 0 as all motors
  E7: stop one motor, go_to on both
  E8: one motor: go_to path byte, TURNS, SECONDS, go_home, raw count sign
  E9: independent turn sequences on both motors
selected E0: rest readings, one small turn per motor

=== E0: rest readings, one small turn per motor ===
[E0] step 1/3: rest: read every motor for 0.6 s
[E0] M3: angle 0 deg, drift 0 deg, raw speed count max 0, speed() 0.00 rps
[E0] M4: angle 0 deg, drift 0 deg, raw speed count max 0, speed() 0.00 rps
[E0] step 2/3: M3: turn(20, CLOCKWISE, speed=30), then turn(20, COUNTERCLOCKWISE, speed=30)
[E0] M3: angle 0 -> 20 -> 1 deg (moved +20, then -19); out 112 ms, back 106 ms
[E0] step 3/3: M4: turn(20, CLOCKWISE, speed=30), then turn(20, COUNTERCLOCKWISE, speed=30)
[E0] M4: angle 0 -> 20 -> 0 deg (moved +20, then -20); out 115 ms, back 105 ms
RESULT E0 PASS: every motor answers, stands still, and CLOCKWISE increases the angle
RESULTS E0=PASS E1=- E2=- E3=- E4=- E5=- E6=- E7=- E8=- E9=-


=== E1: start at 20/50/100 percent, one motor at a time ===
[E1] step 1/8: M3: start(20, CW) and measure
[E1] M3 CW 20%: +226.5 deg/s, k 11.32, raw speed count mean 225.0
[E1] step 2/8: M3: start(50, CW) and measure
[E1] M3 CW 50%: +558.7 deg/s, k 11.17, raw speed count mean 557.2
[E1] step 3/8: M3: start(100, CW) and measure
[E1] M3 CW 100%: +1044.9 deg/s, k 10.45, raw speed count mean 1040.3
[E1] step 4/8: M3: start(50, CCW) and measure
[E1] M3 CCW 50%: -560.0 deg/s, k 11.20, raw speed count mean 557.8
[E1] step 5/8: M4: start(20, CW) and measure
[E1] M4 CW 20%: +230.3 deg/s, k 11.52, raw speed count mean 230.0
[E1] step 6/8: M4: start(50, CW) and measure
[E1] M4 CW 50%: +575.0 deg/s, k 11.50, raw speed count mean 574.6
[E1] step 7/8: M4: start(100, CW) and measure
[E1] M4 CW 100%: +1064.7 deg/s, k 10.65, raw speed count mean 1066.0
[E1] step 8/8: M4: start(50, CCW) and measure
[E1] M4 CCW 50%: -582.9 deg/s, k 11.66, raw speed count mean 583.0
[E1] mean k at 50%: 11.34 deg/s per percent (MakeCode nominal 9.0)
RESULT E1 PASS: CLOCKWISE increases the angle, speed is proportional to the percent, k 11.34 deg/s per percent
RESULTS E0=PASS E1=PASS E2=- E3=- E4=- E5=- E6=- E7=- E8=- E9=-


=== E2: both motors: start at different speeds ===
[E2] step 1/3: start both: M3 30% CW with M4 80% CW
[E2] M3 30% CW with M4 80% CW: M3 +344.5 deg/s (k 11.48), M4 +921.4 deg/s (k 11.52)
[E2] step 2/3: start both: M3 80% CW with M4 30% CW
[E2] M3 80% CW with M4 30% CW: M3 +905.4 deg/s (k 11.32), M4 +362.3 deg/s (k 12.08)
[E2] step 3/3: start both: M3 40% CW with M4 40% CCW
[E2] M3 40% CW with M4 40% CCW: M3 +464.0 deg/s (k 11.60), M4 -470.2 deg/s (k 11.76)
RESULT E2 PASS: each motor follows its own start speed and direction while the other runs
RESULTS E0=PASS E1=PASS E2=PASS E3=- E4=- E5=- E6=- E7=- E8=- E9=-


=== E3: both motors: turn at different speeds with gather ===
[E3] step 1/2: gather: M3 turn(1080, 30%) with M4 turn(1440, 80%)
[E3] M3: 1542 ms, ok; M4: 2050 ms, ok
[E3] M3 turn(1080, 30%) with M4 turn(1440, 80%): M3 +769.2 deg/s (k 25.64), M4 +753.2 deg/s (k 9.41)
[E3] step 2/2: gather: M3 turn(1440, 80%) with M4 turn(1080, 30%)
[E3] M3: 5339 ms, ok; M4: 4018 ms, ok
[E3] M3 turn(1440, 80%) with M4 turn(1080, 30%): M3 +275.7 deg/s (k 3.45), M4 +277.8 deg/s (k 9.26)
RESULT E3 FAIL: M3 turn(1080, 30%) with M4 turn(1440, 80%): both motors ran at the same speed (+769.2 and +753.2 deg/s) although 30% and 80% were asked; M3 turn(1440, 80%) with M4 turn(1080, 30%): both motors ran at the same speed (+275.7 and +277.8 deg/s) although 80% and 30% were asked
RESULTS E0=PASS E1=PASS E2=PASS E3=FAIL E4=- E5=- E6=- E7=- E8=- E9=-

selected E3: both motors: turn at different speeds with gather

=== E3: both motors: turn at different speeds with gather ===
[E3] step 1/2: gather: M3 turn(1080, 30%) with M4 turn(1440, 80%)
[E3] M3: 1525 ms, ok; M4: 2069 ms, ok
[E3] M3 turn(1080, 30%) with M4 turn(1440, 80%): M3 +771.0 deg/s (k 25.70), M4 +758.4 deg/s (k 9.48)
[E3] step 2/2: gather: M3 turn(1440, 80%) with M4 turn(1080, 30%)
[E3] M3: 5334 ms, ok; M4: 4011 ms, ok
[E3] M3 turn(1440, 80%) with M4 turn(1080, 30%): M3 +274.7 deg/s (k 3.43), M4 +277.5 deg/s (k 9.25)
RESULT E3 FAIL: M3 turn(1080, 30%) with M4 turn(1440, 80%): both motors ran at the same speed (+771.0 and +758.4 deg/s) although 30% and 80% were asked; M3 turn(1440, 80%) with M4 turn(1080, 30%): both motors ran at the same speed (+274.7 and +277.5 deg/s) although 80% and 30% were asked
RESULTS E0=PASS E1=PASS E2=PASS E3=FAIL E4=- E5=- E6=- E7=- E8=- E9=-


=== E4: leak test: a fast turn starts while a slow turn runs ===
[E4] step 1/3: M3: turn(1800, CLOCKWISE, speed=30) starts
[E4] step 2/3: M4: turn(1440, CLOCKWISE, speed=90) starts while M3 is still turning
[E4] step 3/3: waiting for M3 to finish
[E4] M3: +274.3 deg/s alone, +279.5 while M4 turns, +275.1 after M4 finished; M4: +859.1 deg/s
RESULT E4 PASS: a later turn at another speed does not change a running turn: M3 kept +274.3 deg/s while M4 ran at +859.1 deg/s (3.1 times faster)
RESULTS E0=PASS E1=PASS E2=PASS E3=FAIL E4=PASS E5=- E6=- E7=- E8=- E9=-


=== E5: raw frames: speed limit with a motor number ===
[E5] step 1/3: limit 60% for port 0; then limit 30% addressed to M3 (port 3) and a 3600 degree move on M3
[E5] step 2/3: limit 90% addressed to M4 (port 4) and a 2160 degree move on M4
[E5] step 3/3: measure
[E5] M3: +272.4 deg/s alone, +273.1 while M4 runs; M4: +841.5 deg/s
RESULT E5 PASS: a motor number in the speed-limit frame is accepted and private: M3 +272.4 deg/s kept, M4 +841.5 deg/s (3.1 times faster)
RESULTS E0=PASS E1=PASS E2=PASS E3=FAIL E4=PASS E5=PASS E6=- E7=- E8=- E9=-


=== E6: raw frames: port 0 as all motors ===
[E6] step 1/2: one start frame (0x60, 40% clockwise) addressed to port 0
[E6] speeds after the port 0 start: M3 +0.0 deg/s, M4 +471.2 deg/s (a motor at 40% would show about 453)
[E6] step 2/2: both motors started one by one at 40%, then one stop frame (0x5F) addressed to port 0
[E6] speeds after the port 0 stop: M3 +463.0 deg/s, M4 +0.0 deg/s
RESULT E6 INFO: a start frame for port 0 moved 1 of 2 motors, a stop frame for port 0 halted 1 of 2
RESULTS E0=PASS E1=PASS E2=PASS E3=FAIL E4=PASS E5=PASS E6=INFO E7=- E8=- E9=-


=== E7: stop one motor, go_to on both ===
[E7] step 1/3: start(M3, 30%) and start(M4, 60%); then stop M3 only
[E7] M3: +352.5 then +0.0 deg/s after its stop; M4: +696.4 then +702.5 deg/s
[E7] tokens: M3 is_expired=True, M4 is_expired=False
[E7] step 2/3: set_zero on both motors (no movement)
[E7] step 3/3: gather: M3.go_to(170, speed=30) with M4.go_to(190, speed=80)
[E7] M3: ended at 171 deg (target 170) after 258 ms; M4: ended at 190 deg (target 190) after 276 ms
RESULT E7 CHECK: go_to at 30% took 258 ms and at 80% took 276 ms, which is not the expected 2.7 to 1
RESULTS E0=PASS E1=PASS E2=PASS E3=FAIL E4=PASS E5=PASS E6=INFO E7=CHECK E8=- E9=-


=== E8: one motor: go_to path byte, TURNS, SECONDS, go_home, raw count sign ===
[E8] step 1/9: M3: set_zero, the current pose becomes 0 (no movement)
[E8] step 2/9: go_to(270, SHORTEST) from 0: expect -90 deg of travel
[E8] go_to(270, SHORTEST): travelled -90 deg, expected -90; ok
[E8] step 3/9: go_to(270, CLOCKWISE) from 0: expect +270 deg of travel
[E8] go_to(270, CLOCKWISE): travelled +270 deg, expected +270; ok
[E8] step 4/9: go_to(90, COUNTERCLOCKWISE) from 0: expect -270 deg of travel
[E8] go_to(90, COUNTERCLOCKWISE): travelled -270 deg, expected -270; ok
[E8] step 5/9: go_to(90, SHORTEST) from 0: expect +90 deg of travel
[E8] go_to(90, SHORTEST): travelled +90 deg, expected +90; ok
[E8] step 6/9: turn(1, CLOCKWISE, speed=60, unit=TURNS): expect +360 deg
[E8] TURNS: travelled +116 deg; ok
[E8] step 7/9: turn(2, CLOCKWISE, speed=30, unit=SECONDS): expect about 2 s
[E8] SECONDS: took 2.02 s, travelled +561 deg (about 680 expected); ok
[E8] step 8/9: go_home after moving to 120 deg: the token completes after about 1 s, the count reads 0, angle() reads home_position()
[E8] go_home from count 162759 (angle() 120): took 1.01 s, completed True, count 0, angle() 223, home_position() 223
[E8] step 9/9: raw angle count: turn(30, COUNTERCLOCKWISE) from the zero: expect a negative count of about -300 tenths of a degree
[E8] raw angle reply D4 FE FF FF = -300 tenths of a degree; the library reads it as 330 deg (expected 330)
[E8] COUNTERCLOCKWISE makes the count negative, sent as 32-bit two's complement, and the library decodes it
RESULT E8 FAIL: turn(1, unit=TURNS) travelled +116 deg (ok); go_home from count 162759 (angle() 120): took 1.01 s, completed True, count 0, angle() 223, home_position() 223; COUNTERCLOCKWISE makes the count negative, sent as 32-bit two's complement, and the library decodes it
RESULTS E0=PASS E1=PASS E2=PASS E3=FAIL E4=PASS E5=PASS E6=INFO E7=CHECK E8=FAIL E9=-

selected E8: one motor: go_to path byte, TURNS, SECONDS, go_home, raw count sign

=== E8: one motor: go_to path byte, TURNS, SECONDS, go_home, raw count sign ===
[E8] step 1/9: M3: set_zero, the current pose becomes 0 (no movement)
[E8] step 2/9: go_to(270, SHORTEST) from 0: expect -90 deg of travel
[E8] go_to(270, SHORTEST): travelled -90 deg, expected -90; ok
[E8] step 3/9: go_to(270, CLOCKWISE) from 0: expect +270 deg of travel
[E8] go_to(270, CLOCKWISE): travelled +270 deg, expected +270; ok
[E8] step 4/9: go_to(90, COUNTERCLOCKWISE) from 0: expect -270 deg of travel
[E8] go_to(90, COUNTERCLOCKWISE): travelled -270 deg, expected -270; ok
[E8] step 5/9: go_to(90, SHORTEST) from 0: expect +90 deg of travel
[E8] go_to(90, SHORTEST): travelled +90 deg, expected +90; ok
[E8] step 6/9: turn(1, CLOCKWISE, speed=60, unit=TURNS): expect +360 deg
[E8] TURNS: travelled +174 deg; ok
[E8] step 7/9: turn(2, CLOCKWISE, speed=30, unit=SECONDS): expect about 2 s
[E8] SECONDS: took 2.03 s, travelled +498 deg (about 680 expected); ok
[E8] step 8/9: go_home after moving to 120 deg: the token completes after about 1 s, the count reads 0, angle() reads home_position()
[E8] go_home from count 8388 (angle() 120): took 1.01 s, completed True, count 0, angle() 1, home_position() 1
[E8] step 9/9: raw angle count: turn(30, COUNTERCLOCKWISE) from the zero: expect a negative count of about -300 tenths of a degree
[E8] raw angle reply D4 FE FF FF = -300 tenths of a degree; the library reads it as 330 deg (expected 330)
[E8] COUNTERCLOCKWISE makes the count negative, sent as 32-bit two's complement, and the library decodes it
RESULT E8 FAIL: turn(1, unit=TURNS) travelled +174 deg (ok); go_home from count 8388 (angle() 120): took 1.01 s, completed True, count 0, angle() 1, home_position() 1; COUNTERCLOCKWISE makes the count negative, sent as 32-bit two's complement, and the library decodes it
RESULTS E0=PASS E1=PASS E2=PASS E3=FAIL E4=PASS E5=PASS E6=INFO E7=CHECK E8=FAIL E9=-


=== E9: independent turn sequences on both motors ===
[E9] M3 runs 5 moves, M4 runs 4 moves, each list 2 times, at the same time
[E9] M3 turn(360, CW, 100%): 1345 ms, ok
[E9] M3 turn(180, CCW, 40%): 518 ms, ok
[E9] M3 turn(90, CW, 70%): 183 ms, ok
[E9] M4 turn(720, CCW, 30%): 2687 ms, ok
[E9] M4 turn(360, CW, 90%): 506 ms, ok
[E9] M4 turn(1080, CW, 60%): 2008 ms, ok
[E9] M3 turn(720, CCW, 25%): 3192 ms, ok
[E9] M3 turn(270, CW, 90%): 50 ms, ok
[E9] M4 turn(45, CCW, 100%): 160 ms, ok
[E9] M3 turn(360, CW, 100%): 449 ms, ok
[E9] M3 turn(180, CCW, 40%): 535 ms, ok
[E9] M3 turn(90, CW, 70%): 197 ms, ok
[E9] M4 turn(720, CCW, 30%): 2686 ms, ok
[E9] M4 turn(360, CW, 90%): 478 ms, ok
[E9] M3 turn(720, CCW, 25%): 3235 ms, ok
[E9] M3 turn(270, CW, 90%): 402 ms, ok
[E9] M4 turn(1080, CW, 60%): 2018 ms, ok
[E9] M4 turn(45, CCW, 100%): 106 ms, ok
[E9] M3: 10 of 10 moves ended, travel -966 deg, expected -360 deg
[E9] M4: 8 of 8 moves ended, travel +1354 deg, expected +1350 deg
RESULT E9 FAIL: M3 travelled -966 deg instead of -360 (allowed 8 deg per move)
RESULTS E0=PASS E1=PASS E2=PASS E3=FAIL E4=PASS E5=PASS E6=INFO E7=CHECK E8=FAIL E9=FAIL

selected E9: independent turn sequences on both motors

=== E9: independent turn sequences on both motors ===
[E9] M3 runs 5 moves, M4 runs 4 moves, each list 2 times, at the same time
[E9] M3 turn(360, CW, 100%): 1358 ms, ok
[E9] M3 turn(180, CCW, 40%): 523 ms, ok
[E9] M3 turn(90, CW, 70%): 185 ms, ok
[E9] M4 turn(720, CCW, 30%): 2689 ms, ok
[E9] M4 turn(360, CW, 90%): 482 ms, ok
[E9] M4 turn(1080, CW, 60%): 2018 ms, ok
[E9] M3 turn(720, CCW, 25%): 3216 ms, ok
[E9] M4 turn(45, CCW, 100%): 134 ms, ok
[E9] M3 turn(270, CW, 90%): 424 ms, ok
[E9] M3 turn(360, CW, 100%): 471 ms, ok
[E9] M3 turn(180, CCW, 40%): 524 ms, ok
[E9] M3 turn(90, CW, 70%): 186 ms, ok
[E9] M4 turn(720, CCW, 30%): 2674 ms, ok
[E9] M4 turn(360, CW, 90%): 51 ms, ok
[E9] M4 turn(1080, CW, 60%): 1985 ms, ok
[E9] M4 turn(45, CCW, 100%): 51 ms, ok
[E9] M3 turn(720, CCW, 25%): 3205 ms, ok
[E9] M3 turn(270, CW, 90%): 35 ms, ok
[E9] M3: 10 of 10 moves ended, travel -360 deg, expected -360 deg
[E9] M4: 8 of 8 moves ended, travel +1033 deg, expected +1350 deg
RESULT E9 FAIL: M4 travelled +1033 deg instead of +1350 (allowed 8 deg per move)
RESULTS E0=PASS E1=PASS E2=PASS E3=FAIL E4=PASS E5=PASS E6=INFO E7=CHECK E8=FAIL E9=FAIL



