Power-cycled Nazha (not disconnecting the BPI-Bit-S2 board)
ran `2026-09_Exp16_BPI-Bit-S2_CircuitPy_PlanetX/code_stage4d.py` based on git commit fc4df6e1a47ef757464793076b5e4e06ef9b2ab8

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
  M15: a command for the same motor during the drive home
  M16: a stop during a relative move, in degrees, turns and seconds
  M17: the zero command from about half a turn: which side does the jump take
  M18: a read right after the zero command: how soon does it show the jump (can kill the reads)
Run order (the bench selects the next one itself): M0, M1, M3, M4, M5, M6, M10, M2, M7, M8, M9. The last two can kill the reads (Nezha off and on).
selected M0: settle sweep: how short can the wait be
selected M18: a read right after the zero command: how soon does it show the jump (can kill the reads)
selected M17: the zero command from about half a turn: which side does the jump take
selected M16: a stop during a relative move, in degrees, turns and seconds
selected M15: a command for the same motor during the drive home
selected M16: a stop during a relative move, in degrees, turns and seconds

=== M16: a stop during a relative move, in degrees, turns and seconds ===
[M16] motor 3 reads 0; turning it 1187 degrees first
[M16] motor 4 reads 0; turning it 1187 degrees first
[M16] 720 degrees, 30 %, direction 1, motor 3: turned +814 tenths before the stop, +922 in all (after the stop +108): halted
[M16] 720 degrees, 30 %, direction 1, motor 4: turned +811 tenths before the stop, +878 in all (after the stop +67): halted
[M16] 720 degrees, 30 %, direction 2, motor 3: turned -814 tenths before the stop, -925 in all (after the stop -111): halted
[M16] 720 degrees, 30 %, direction 2, motor 4: turned -812 tenths before the stop, -878 in all (after the stop -66): halted
[M16] 720 degrees, 100 %, direction 1, motor 3: turned +2831 tenths before the stop, +3242 in all (after the stop +411): halted
[M16] 720 degrees, 100 %, direction 1, motor 4: turned +2789 tenths before the stop, +3050 in all (after the stop +261): halted
[M16] 720 degrees, 100 %, direction 2, motor 3: turned -2828 tenths before the stop, -3239 in all (after the stop -411): halted
[M16] 720 degrees, 100 %, direction 2, motor 4: turned -2767 tenths before the stop, -3050 in all (after the stop -283): halted
[M16] 3 turns, 30 %, direction 1, motor 3: turned +800 tenths before the stop, +911 in all (after the stop +111): halted
[M16] 3 turns, 30 %, direction 1, motor 4: turned +805 tenths before the stop, +872 in all (after the stop +67): halted
[M16] 3 turns, 30 %, direction 2, motor 3: turned -800 tenths before the stop, -914 in all (after the stop -114): halted
[M16] 3 turns, 30 %, direction 2, motor 4: turned -803 tenths before the stop, -872 in all (after the stop -69): halted
[M16] 3 turns, 100 %, direction 1, motor 3: turned +2736 tenths before the stop, +3125 in all (after the stop +389): halted
[M16] 3 turns, 100 %, direction 1, motor 4: turned +2722 tenths before the stop, +2961 in all (after the stop +239): halted
[M16] 3 turns, 100 %, direction 2, motor 3: turned -2744 tenths before the stop, -3122 in all (after the stop -378): halted
[M16] 3 turns, 100 %, direction 2, motor 4: turned -2728 tenths before the stop, -2961 in all (after the stop -233): halted
[M16] 3 seconds, 30 %, direction 1, motor 3: turned +778 tenths before the stop, +889 in all (after the stop +111): halted
[M16] 3 seconds, 30 %, direction 1, motor 4: turned +778 tenths before the stop, +850 in all (after the stop +72): halted
[M16] 3 seconds, 30 %, direction 2, motor 3: turned -778 tenths before the stop, -889 in all (after the stop -111): halted
[M16] 3 seconds, 30 %, direction 2, motor 4: turned -778 tenths before the stop, -853 in all (after the stop -75): halted
[M16] 3 seconds, 100 %, direction 1, motor 3: turned +2600 tenths before the stop, +2981 in all (after the stop +381): halted
[M16] 3 seconds, 100 %, direction 1, motor 4: turned +2600 tenths before the stop, +2828 in all (after the stop +228): halted
[M16] 3 seconds, 100 %, direction 2, motor 3: turned -2592 tenths before the stop, -2981 in all (after the stop -389): halted
[M16] 3 seconds, 100 %, direction 2, motor 4: turned -2586 tenths before the stop, -2825 in all (after the stop -239): halted
RESULT M16 PASS: the stop halted every relative move (24 of 24) | 720 degrees, 30 %, direction 1, motor 3: turned +814 tenths before the stop, +922 in all (after the stop +108): halted | 720 degrees, 30 %, direction 1, motor 4: turned +811 tenths before the stop, +878 in all (after the stop +67): halted | 720 degrees, 30 %, direction 2, motor 3: turned -814 tenths before the stop, -925 in all (after the stop -111): halted | 720 degrees, 30 %, direction 2, motor 4: turned -812 tenths before the stop, -878 in all (after the stop -66): halted | 720 degrees, 100 %, direction 1, motor 3: turned +2831 tenths before the stop, +3242 in all (after the stop +411): halted | 720 degrees, 100 %, direction 1, motor 4: turned +2789 tenths before the stop, +3050 in all (after the stop +261): halted | 720 degrees, 100 %, direction 2, motor 3: turned -2828 tenths before the stop, -3239 in all (after the stop -411): halted | 720 degrees, 100 %, direction 2, motor 4: turned -2767 tenths before the stop, -3050 in all (after the stop -283): halted | 3 turns, 30 %, direction 1, motor 3: turned +800 tenths before the stop, +911 in all (after the stop +111): halted | 3 turns, 30 %, direction 1, motor 4: turned +805 tenths before the stop, +872 in all (after the stop +67): halted | 3 turns, 30 %, direction 2, motor 3: turned -800 tenths before the stop, -914 in all (after the stop -114): halted | 3 turns, 30 %, direction 2, motor 4: turned -803 tenths before the stop, -872 in all (after the stop -69): halted | 3 turns, 100 %, direction 1, motor 3: turned +2736 tenths before the stop, +3125 in all (after the stop +389): halted | 3 turns, 100 %, direction 1, motor 4: turned +2722 tenths before the stop, +2961 in all (after the stop +239): halted | 3 turns, 100 %, direction 2, motor 3: turned -2744 tenths before the stop, -3122 in all (after the stop -378): halted | 3 turns, 100 %, direction 2, motor 4: turned -2728 tenths before the stop, -2961 in all (after the stop -233): halted | 3 seconds, 30 %, direction 1, motor 3: turned +778 tenths before the stop, +889 in all (after the stop +111): halted | 3 seconds, 30 %, direction 1, motor 4: turned +778 tenths before the stop, +850 in all(after the stop +72): halted | 3 seconds, 30 %, direction 2, motor 3: turned -778 tenths before the stop, -889 in all (after the stop -111): halted | 3 seconds, 30 %, direction 2, motor 4: turned -778 tenths before the stop, -853 in all (after the stop -75): halted | 3 seconds, 100 %, direction 1, motor 3: turned +2600 tenths before the stop, +2981 in all (after the stop +381): halted | 3 seconds, 100 %, direction 1, motor 4: turned +2600 tenths before the stop, +2828 in all (after the stop +228): halted | 3 seconds, 100 %, direction 2, motor 3: turned -2592 tenths before the stop, -2981 in all (after the stop -389): halted | 3 seconds, 100 %, direction 2, motor 4: turned -2586 tenths before the stop, -2825 in all (after the stop -239): halted
RESULTS M0=- M1=- M2=- M3=- M4=- M5=- M6=- M7=- M8=- M9=- M10=- M11=- M12=- M13=- M14=- M15=- M16=PASS M17=- M18=-

selected M17: the zero command from about half a turn: which side does the jump take

=== M17: the zero command from about half a turn: which side does the jump take ===
[M17] motor 3: reached 1761 tenths from home; after the zero command the count jumped to -1023 and then rose (counts [-734, -128, 2, 3, 3, 0])
[M17] motor 4: reached -1761 tenths from home; after the zero command the count jumped to -1624 and then rose (counts [-948, -303, -17, -1, -1, 0])
[M17] motor 3: reached 1772 tenths from home; after the zero command the count jumped to -1024 and then rose (counts [-721, -121, 2, 3, 3, 0])
[M17] motor 4: reached -1772 tenths from home; after the zero command the count jumped to -1022 and then rose (counts [-884, -181, 3, 3, 3, 0])
[M17] motor 3: reached 1777 tenths from home; after the zero command the count jumped to -1024 and then rose (counts [-807, -160, 3, 2, 2, 0])
[M17] motor 4: reached -1777 tenths from home; after the zero command the count jumped to -1021 and then rose (counts [-745, -121, 3, 4, 3, 0])
[M17] motor 3: reached 1791 tenths from home; after the zero command the count jumped to -1029 and then rose (counts [-813, -156, 3, 2, 2, 0])
[M17] motor 4: reached -1788 tenths from home; after the zero command the count jumped to -1023 and then rose (counts [-776, -135, 4, 4, 4, 0])
[M17] motor 3: reached 1802 tenths from home; after the zero command the count jumped to -1027 and then rose (counts [-808, -150, 3, 3, 3, 0])
[M17] motor 4: reached -1797 tenths from home; after the zero command the count jumped to -1022 and then rose (counts [-751, -136, 3, 4, 4, 0])
[M17] motor 3: reached 1811 tenths from home; after the zero command the count jumped to -1025 and then rose (counts [-802, -146, 2, 3, 3, 0])
[M17] motor 4: reached -1811 tenths from home; after the zero command the count jumped to -1022 and then rose (counts [-789, -145, 4, 4, 3, 0])
[M17] motor 3: reached 1822 tenths from home; after the zero command the count jumped to -1624 and then rose (counts [-929, -295, -18, 2, 3, 0])
[M17] motor 4: reached -1822 tenths from home; after the zero command the count jumped to -1022 and then rose (counts [-755, -135, 5, 4, 3, 0])
[M17] motor 3: reached 1827 tenths from home; after the zero command the count jumped to -1624 and then rose (counts [-921, -288, -16, 2, 1, 0])
[M17] motor 4: reached -1833 tenths from home; after the zero command the count jumped to -1026 and then rose (counts [-801, -154, 5, 4, 4, 0])
[M17] motor 3: reached 1838 tenths from home; after the zero command the count jumped to -1624 and then rose (counts [-915, -271, -15, 1, 1, 0])
[M17] motor 4: reached -1841 tenths from home; after the zero command the count jumped to 1570 and then fell (counts [792, 205, 3, 0, 0, 0])
RESULT M17 INFO: reached count -> side of the jump: -1841->+, -1833->-, -1822->-, -1811->-, -1797->-, -1788->-, -1777->-, -1772->-, -1761->-, 1761->-, 1772->-, 1777->-, 1791->-, 1802->-, 1811->-, 1822->-, 1827->-, 1838->- | from +1761 tenths on, the jump went to the minus side; from -1841 tenths down, the jump went to the plus side
RESULTS M0=- M1=- M2=- M3=- M4=- M5=- M6=- M7=- M8=- M9=- M10=- M11=- M12=- M13=- M14=- M15=- M16=PASS M17=INFO M18=-

selected M18: a read right after the zero command: how soon does it show the jump (can kill the reads)
selected M17: the zero command from about half a turn: which side does the jump take
selected M16: a stop during a relative move, in degrees, turns and seconds
selected M15: a command for the same motor during the drive home

=== M15: a command for the same motor during the drive home ===
[M15] no second command (control), motor 3, from 1500: counts every 100 ms [241, 3, -1, -1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]; end 0: reached home after 199 ms and stayed: the command was ignored (or had no visible effect)
[M15] probe after 'no second command (control)', motor 3: now count 0, speed 0; other motor 897
[M15] probe: after a stop, count 0, speed 0
[M15] probe: after a 90 degree turn, count 900 (moved 900), other motor 897, version reply 01 00 03
[M15] no second command (control), motor 4, from -1500: counts every 100 ms [-282, -9, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]; end 0: reached home after 200 ms and stayed: the command was ignored (or had no visible effect)
[M15] probe after 'no second command (control)', motor 4: now count 0, speed 0; other motor 1800
[M15] probe: after a stop, count 0, speed 0
[M15] probe: after a 90 degree turn, count 900 (moved 900), other motor 1800, version reply 01 00 03
[M15] relative move of 90 degrees, count rising, motor 3, from 1502: counts every 100 ms [235, 1, -2, -3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]; end 0: reached home after 201 ms and stayed: the command was ignored (or had no visible effect)
[M15] probe after 'relative move of 90 degrees, count rising', motor 3: now count 0, speed 0; other motor 1800
[M15] probe: after a stop, count 0, speed 0
[M15] probe: after a 90 degree turn, count 897 (moved 897), other motor 1800, version reply 01 00 03
[M15] relative move of 90 degrees, count rising, motor 4, from -1500: counts every 100 ms [-263, -1, 3, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]; end 0: reached home after 201 ms and stayed: the command was ignored (or had no visible effect)
[M15] probe after 'relative move of 90 degrees, count rising', motor 4: now count 0, speed 0; other motor 1797
[M15] probe: after a stop, count 0, speed 0
[M15] probe: after a 90 degree turn, count 900 (moved 900), other motor 1797, version reply 01 00 03
[M15] absolute move to the angle 90, motor 3, from 1502: counts every 100 ms [235, 2, -1, -1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]; end 0: reached home after 201 ms and stayed: the command was ignored (or had no visible effect)
[M15] probe after 'absolute move to the angle 90', motor 3: now count 0, speed 0; other motor 1800
[M15] probe: after a stop, count 0, speed 0
[M15] probe: after a 90 degree turn, count 900 (moved 900), other motor 1800, version reply 01 00 03
[M15] absolute move to the angle 90, motor 4, from -1500: counts every 100 ms [-263, -2, 2, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]; end 0: reached home after 200 ms and stayed: the command was ignored (or had no visible effect)
[M15] probe after 'absolute move to the angle 90', motor 4: now count 0, speed 0; other motor 1800
[M15] probe: after a stop, count 0, speed 0
[M15] probe: after a 90 degree turn, count 900 (moved 900), other motor 1800, version reply 01 00 03
[M15] a second zero command, motor 3, from 1502: counts every 100 ms [230, 2, -1, -1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]; end 0: reached home after 200 ms and stayed: the command was ignored (or had no visible effect)
[M15] probe after 'a second zero command', motor 3: now count 0, speed 0; other motor 1802
[M15] probe: after a stop, count 0, speed 0
[M15] probe: after a 90 degree turn, count 900 (moved 900), other motor 1802, version reply 01 00 03
[M15] a second zero command, motor 4, from -1500: counts every 100 ms [-266, -1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]; end 0: reached home after 201 ms and stayed: the command was ignored (or had no visible effect)
[M15] probe after 'a second zero command', motor 4: now count 0, speed 0; other motor 1802
[M15] probe: after a stop, count 0, speed 0
[M15] probe: after a 90 degree turn, count 900 (moved 900), other motor 1802, version reply 01 00 03
[M15] start at 30 percent, count rising, motor 3, from 1502: counts every 100 ms [188, -92, -105, -105, -105, -105, -104, -105, -105, -105, -105, -105, -105, -105, -104, -105, -105, -105, -105, -105, -105, -105, -105, -105, -105]; end -105: never reached home: the command took over during the drive
[M15] probe after 'start at 30 percent, count rising', motor 3: now count -105, speed 5; other motor 1800
[M15] probe: after a stop, count 0, speed 68
[M15] probe: after a 90 degree turn, count 897 (moved 897), other motor 1800, version reply 01 00 03
[M15] start at 30 percent, count rising, motor 4, from -1500: counts every 100 ms [-209, 115, 156, 157, 156, 156, 156, 156, 157, 156, 156, 157, 156, 157, 156, 156, 157, 156, 156, 157, 156, 156, 156, 156, 156]; end 156: never reached home: the command took over during the drive
[M15] probe after 'start at 30 percent, count rising', motor 4: now count 156, speed 6; other motor 1797
[M15] probe: after a stop, count 0, speed 99
[M15] probe: after a 90 degree turn, count 900 (moved 900), other motor 1797, version reply 01 00 03
RESULT M15 INFO: no second command (control), motor 3, from 1500: counts every 100 ms [241, 3, -1, -1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]; end 0: reached home after 199 ms and stayed: the command was ignored (or had no visible effect) | no second command (control), motor 4, from -1500: counts every 100 ms [-282, -9, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]; end 0: reached home after 200 ms and stayed: the command was ignored (or had no visible effect) | relative move of 90 degrees, count rising, motor 3, from 1502: counts every 100 ms [235, 1, -2, -3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]; end 0: reached home after 201 ms and stayed: the command was ignored (or had no visible effect) | relative move of 90 degrees, count rising, motor 4, from -1500: counts every 100 ms [-263, -1, 3, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]; end 0: reached home after 201 ms and stayed: the command was ignored (or had no visible effect) | absolute move to the angle 90, motor 3, from 1502: counts every 100 ms [235, 2, -1, -1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]; end 0: reached home after 201 ms and stayed: the command was ignored (or had no visible effect) | absolute move to the angle 90, motor 4, from -1500: counts every 100 ms [-263, -2, 2, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]; end 0: reached home after 200 ms and stayed: the command was ignored (or had no visible effect) | a second zero command, motor 3, from 1502: counts every 100 ms [230, 2, -1, -1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]; end 0: reached home after 200 ms and stayed: the command was ignored (or had no visible effect) | a second zero command, motor 4, from -1500: counts every 100 ms [-266, -1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]; end 0: reached home after 201 ms and stayed: the command was ignored (or had no visible effect) | start at 30 percent, count rising, motor 3, from 1502: counts every 100 ms [188, -92, -105, -105, -105, -105, -104, -105, -105, -105, -105, -105, -105, -105, -104, -105, -105, -105, -105, -105, -105, -105, -105, -105, -105]; end -105: never reached home: the command took over during the drive | start at 30 percent, count rising, motor 4, from -1500: counts every 100 ms [-209, 115, 156, 157, 156, 156, 156, 156, 157, 156, 156, 157, 156, 157, 156, 156, 157, 156, 156, 157, 156, 156, 156, 156, 156]; end 156: never reached home: the command took over during the drive
RESULTS M0=- M1=- M2=- M3=- M4=- M5=- M6=- M7=- M8=- M9=- M10=- M11=- M12=- M13=- M14=- M15=INFO M16=PASS M17=INFO M18=-

---

Power-cycled Nazha (not disconnecting the BPI-Bit-S2 board)
ran `2026-09_Exp16_BPI-Bit-S2_CircuitPy_PlanetX/code_stage4d.py` based on git commit fc4df6e1a47ef757464793076b5e4e06ef9b2ab8

---

selected M18: a read right after the zero command: how soon does it show the jump (can kill the reads)


=== M18: a read right after the zero command: how soon does it show the jump (can kill the reads) ===
[M18] motor 3 reads 0; turning it 200 degrees first
[M18] motor 4 reads 0; turning it 200 degrees first
[M18] 8000 us (measured median 8117 us): turned before the read (tenths; 99999: other sign) min 16, median 33, max 63; from 602: expected 602, read 581; from -600: expected -600, read -580; from 1500: expected 1500, read 1437; from -1500: expected -1500, read -1445; from 7800: expected 600, read 584; from -8100: expected -900, read -867
[M18] 4000 us (measured median 4089 us): turned before the read (tenths; 99999: other sign) min -13, median 25, max 64; from 597: expected 597, read 588; from -600: expected -600, read -613; from 1500: expected 1500, read 1436; from -1502: expected -1502, read -1477; from 7802: expected 602, read 584; from -8100: expected -900, read -868
[M18] 2000 us (measured median 2075 us): turned before the read (tenths; 99999: other sign) min 1, median 16, max 64; from 597: expected 597, read 589; from -600: expected -600, read -585; from 1500: expected 1500, read 1436; from -1500: expected -1500, read -1477; from 7800: expected 600, read 584; from -8100: expected -900, read -899
[M18] 1000 us (measured median 1068 us): turned before the read (tenths; 99999: other sign) min 0, median 16, max 67; from 600: expected 600, read 590; from -600: expected -600, read -587; from 1502: expected 1502, read 1435; from -1500: expected -1500, read -1445; from 7800: expected 600, read 584; from -8100: expected -900, read -900
RESULT M18 INFO: reads alive in every row; 8000 us (measured median 8117 us): turned before the read (tenths; 99999: other sign) min 16, median 33, max 63; from 602: expected 602, read 581; from -600: expected -600, read -580; from 1500: expected 1500, read 1437; from -1500: expected -1500, read -1445; from 7800: expected 600, read 584; from -8100: expected -900,read -867 | 4000 us (measured median 4089 us): turned before the read (tenths; 99999: other sign) min -13, median 25, max 64; from 597: expected 597, read 588; from -600: expected -600, read -613; from 1500: expected 1500, read 1436; from -1502: expected -1502, read -1477; from 7802: expected 602, read 584; from -8100: expected -900, read -868 | 2000 us (measuredmedian 2075 us): turned before the read (tenths; 99999: other sign) min 1, median 16, max 64; from 597: expected 597, read 589; from -600: expected -600, read -585; from 1500: expected 1500, read 1436; from -1500: expected -1500, read -1477; from 7800: expected 600, read 584; from -8100: expected -900, read -899 | 1000 us (measured median 1068 us): turned before the read (tenths; 99999: other sign) min 0, median 16, max 67; from 600: expected 600, read 590; from -600: expected -600, read -587; from 1502: expected 1502, read 1435; from -1500: expected -1500, read -1445; from 7800: expected 600, read 584; from -8100: expected -900, read -900
RESULTS M0=- M1=- M2=- M3=- M4=- M5=- M6=- M7=- M8=- M9=- M10=- M11=- M12=- M13=- M14=- M15=ERROR M16=PASS M17=INFO M18=INFO









