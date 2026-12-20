Power-cycled Nazha (including disconnecting the BPI-Bit-S2 board)
ran `2026-09_Exp16_BPI-Bit-S2_CircuitPy_PlanetX/code_stage4d.py` based on git commit 4bf5c0309e2753e25b4dd9ef18e9bd66a43c322a

---
 *  Executing task in folder 2026-09_Exp16_BPI-Bit-S2_CircuitPy_PlanetX: PORT=$(ls /dev/tty.usbmodem* 2>/dev/null | head -1); if [ -z "$PORT" ]; then echo 'ERROR: No usbmodem device found. Is the board plugged in?'; else echo "Connecting to $PORT at 115200 baud."; echo "Exit: Ctrl+]"; "$(dirname "/Users/alex/Development/PythonVEs/CircuitPython_3.13_VsCode/bin/python")/pyserial-miniterm" --raw "$PORT" 115200; fi 

source /Users/alex/Development/PythonVEs/CircuitPython_3.13_VsCode/bin/activate
Connecting to /dev/tty.usbmodem0740D10F1BE91 at 115200 baud.
Exit: Ctrl+]
--- Miniterm on /dev/tty.usbmodem0740D10F1BE91  115200,8,N,1 ---
--- Quit: Ctrl+] | Menu: Ctrl+T | Help: Ctrl+T followed by Ctrl+H ---
selected M12: zero command by eye: a pointer on M3, four rounds, one per Nezha power cycle

=== M12: zero command by eye: a pointer on M3, four rounds, one per Nezha power cycle ===
[M12] round 1. Put a pointer on M3's shaft if there is none. Watch it now: the zero command comes in 3 s
[M12] zero command at count 0: samples (ms, angle, speed): [(10, 1272, 429), (74, 996, 649), (200, 155, 614), (500, -1, 1), (1001, 0, 0), (1500, 0, 0), (2500, 0, 0)]; the shaft moved (round 1 has no prediction). Did the pointer swing, and does it now point at your HOME mark?
[M12] the pointer now shows HOME: mark it (a pencil line, a piece of tape)
[M12] turned to HOME +135 degrees (count 1350). Leave it there. Now: Nezha off and on (board stays on USB, no Ctrl-D), then C for round 2
RESULT M12 INFO: round 1: zero command at count 0, first count 1272, moved; left at HOME +135 degrees
RESULTS M0=- M1=- M2=- M3=- M4=- M5=- M6=- M7=- M8=- M9=- M10=- M11=- M12=INFO

STOP pressed
stop of motor 3 failed: OSError: [Errno 5] Input/output error
stop of motor 4 failed: OSError: [Errno 5] Input/output error

=== M12: zero command by eye: a pointer on M3, four rounds, one per Nezha power cycle ===
stop of motor 3 failed: OSError: [Errno 5] Input/output error
stop of motor 4 failed: OSError: [Errno 5] Input/output error
stop of motor 3 failed: OSError: [Errno 5] Input/output error
stop of motor 4 failed: OSError: [Errno 5] Input/output error
RESULT M12 ERROR: reference angle of motor 3 failed: OSError: [Errno 5] Input/output error
RESULTS M0=- M1=- M2=- M3=- M4=- M5=- M6=- M7=- M8=- M9=- M10=- M11=- M12=ERROR


=== M12: zero command by eye: a pointer on M3, four rounds, one per Nezha power cycle ===
stop of motor 3 failed: OSError: [Errno 5] Input/output error
stop of motor 4 failed: OSError: [Errno 5] Input/output error
stop of motor 3 failed: OSError: [Errno 5] Input/output error
stop of motor 4 failed: OSError: [Errno 5] Input/output error
RESULT M12 ERROR: reference angle of motor 3 failed: OSError: [Errno 5] Input/output error
RESULTS M0=- M1=- M2=- M3=- M4=- M5=- M6=- M7=- M8=- M9=- M10=- M11=- M12=ERROR

STOP pressed
stop of motor 3 failed: OSError: [Errno 5] Input/output error
stop of motor 4 failed: OSError: [Errno 5] Input/output error
selected M0: settle sweep: how short can the wait be
selected M12: zero command by eye: a pointer on M3, four rounds, one per Nezha power cycle

=== M12: zero command by eye: a pointer on M3, four rounds, one per Nezha power cycle ===
[M12] round 4. The pointer should be about 135 degrees from your HOME mark. Watch it: the zero command comes in 3 s
[M12] zero command at count 0: samples (ms, angle, speed): [(9, 1240, 408), (66, 1021, 579), (199, 139, 602), (500, -1, 1), (1000, 0, 0), (1500, 0, 0), (2501, 0, 0)]; the shaft moved (fixed home predicts a swing of about 135 degrees back to your HOME mark; the power-on pose as home predicts no motion). Did the pointer swing, and does it now point at your HOME mark?
[M12] the pointer now shows HOME: is it on your mark?
RESULT M12 INFO: round 4 (last): zero command at count 0, first count 1240, moved. M12 done; it starts at round 1 again
RESULTS M0=- M1=- M2=- M3=- M4=- M5=- M6=- M7=- M8=- M9=- M10=- M11=- M12=INFO


=== M12: zero command by eye: a pointer on M3, four rounds, one per Nezha power cycle ===
[M12] round 1. Put a pointer on M3's shaft if there is none. Watch it now: the zero command comes in 3 s
[M12] zero command at count 0: samples (ms, angle, speed): [(10, -1, 1), (70, -1, 2), (200, -1, 3), (499, 0, 0), (1000, 0, 0), (1501, 0, 0), (2500, 0, 0)]; the shaft moved (round 1 has no prediction). Did the pointer swing, and does it now point at your HOME mark?
[M12] the pointer now shows HOME: mark it (a pencil line, a piece of tape)
[M12] turned to HOME +135 degrees (count 1350). Leave it there. Now: Nezha off and on (board stays on USB, no Ctrl-D), then C for round 2
RESULT M12 INFO: round 1: zero command at count 0, first count -1, moved; left at HOME +135 degrees
RESULTS M0=- M1=- M2=- M3=- M4=- M5=- M6=- M7=- M8=- M9=- M10=- M11=- M12=INFO


=== M12: zero command by eye: a pointer on M3, four rounds, one per Nezha power cycle ===
stop of motor 3 failed: OSError: [Errno 5] Input/output error
stop of motor 4 failed: OSError: [Errno 5] Input/output error
stop of motor 3 failed: OSError: [Errno 5] Input/output error
stop of motor 4 failed: OSError: [Errno 5] Input/output error
RESULT M12 ERROR: reference angle of motor 3 failed: OSError: [Errno 5] Input/output error
RESULTS M0=- M1=- M2=- M3=- M4=- M5=- M6=- M7=- M8=- M9=- M10=- M11=- M12=ERROR

STOP pressed
stop of motor 3 failed: OSError: [Errno 5] Input/output error
stop of motor 4 failed: OSError: [Errno 5] Input/output error

=== M12: zero command by eye: a pointer on M3, four rounds, one per Nezha power cycle ===
[M12] round 3. The pointer should be about 135 degrees from your HOME mark. Watch it: the zero command comes in 3 s
[M12] zero command at count 0: samples (ms, angle, speed): [(10, 1241, 367), (70, 995, 604), (200, 135, 617), (500, -1, 0), (1000, 0, 0), (1500, 0, 0), (2499, 0, 0)]; the shaft moved (fixed home predicts a swing of about 135 degrees back to your HOME mark; the power-on pose as home predicts no motion). Did the pointer swing, and does it now point at your HOME mark?
[M12] the pointer now shows HOME: is it on your mark?
[M12] turned to HOME +60 degrees (count 600). Leave it there. Now: Nezha off and on (board stays on USB, no Ctrl-D), then C for round 4
RESULT M12 INFO: round 3: zero command at count 0, first count 1241, moved; left at HOME +60 degrees
RESULTS M0=- M1=- M2=- M3=- M4=- M5=- M6=- M7=- M8=- M9=- M10=- M11=- M12=INFO


=== M12: zero command by eye: a pointer on M3, four rounds, one per Nezha power cycle ===
stop of motor 3 failed: OSError: [Errno 5] Input/output error
stop of motor 4 failed: OSError: [Errno 5] Input/output error
stop of motor 3 failed: OSError: [Errno 5] Input/output error
stop of motor 4 failed: OSError: [Errno 5] Input/output error
RESULT M12 ERROR: reference angle of motor 3 failed: OSError: [Errno 5] Input/output error
RESULTS M0=- M1=- M2=- M3=- M4=- M5=- M6=- M7=- M8=- M9=- M10=- M11=- M12=ERROR

STOP pressed
stop of motor 3 failed: OSError: [Errno 5] Input/output error
stop of motor 4 failed: OSError: [Errno 5] Input/output error

=== M12: zero command by eye: a pointer on M3, four rounds, one per Nezha power cycle ===
[M12] round 5. The pointer should be about 60 degrees from your HOME mark. Watch it: the zero command comes in 3 s
[M12] zero command at count 0: samples (ms, angle, speed): [(9, 542, 348), (58, 382, 504), (200, 14, 259), (499, 0, 3), (1000, 0, 0), (1500, 0, 0), (2500, 0, 0)]; the shaft moved (fixed home predicts a swing of about 60 degrees back to your HOME mark; the power-on pose as home predicts no motion). Did the pointer swing, and does it now point at your HOME mark?
[M12] the pointer now shows HOME: is it on your mark?
RESULT M12 INFO: round 5 (last): zero command at count 0, first count 542, moved. M12 done; it starts at round 1 again
RESULTS M0=- M1=- M2=- M3=- M4=- M5=- M6=- M7=- M8=- M9=- M10=- M11=- M12=INFO

