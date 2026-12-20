Power-cycled Nazha (not disconnecting the BPI-Bit-S2 board)
ran `2026-09_Exp16_BPI-Bit-S2_CircuitPy_PlanetX/code_stage4d.py` based on git commit 489529c639104161ea2a569782a0677db9426e1e

---

 *  Executing task in folder 2026-09_Exp16_BPI-Bit-S2_CircuitPy_PlanetX: PORT=$(ls /dev/tty.usbmodem* 2>/dev/null | head -1); if [ -z "$PORT" ]; then echo 'ERROR: No usbmodem device found. Is the board plugged in?'; else echo "Connecting to $PORT at 115200 baud."; echo "Exit: Ctrl+]"; "$(dirname "/Users/alex/Development/PythonVEs/CircuitPython_3.13_VsCode/bin/python")/pyserial-miniterm" --raw "$PORT" 115200; fi 

source /Users/alex/Development/PythonVEs/CircuitPython_3.13_VsCode/bin/activate
Connecting to /dev/tty.usbmodem0740D10F1BE91 at 115200 baud.
Exit: Ctrl+]
--- Miniterm on /dev/tty.usbmodem0740D10F1BE91  115200,8,N,1 ---
--- Quit: Ctrl+] | Menu: Ctrl+T | Help: Ctrl+T followed by Ctrl+H ---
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

=== M15: a command for the same motor during the drive home ===
[M15] motor 3 reads 0; turning it 1187 degrees first
[M15] motor 4 reads 0; turning it 1187 degrees first
[M15] no second command (control), motor 3, from 1500: counts every 100 ms [221, 1, -1, -1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]; end 0: reached home after 200 ms and stayed: the command was ignored (or had no visible effect)
[M15] no second command (control), motor 4, from -1497: counts every 100 ms [-248, -1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]; end 0: reached home after 200 ms and stayed: the command was ignored (or had no visible effect)
[M15] relative move of 90 degrees, count rising, motor 3, from 1500: counts every 100 ms [231, 2, -1, -1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]; end 0: reached home after 200 ms and stayed: the command was ignored (or had no visible effect)
[M15] relative move of 90 degrees, count rising, motor 4, from -1500: counts every 100 ms [-268, -4, -1, -1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]; end 0: reached home after 200 ms and stayed: the command was ignored (or had no visible effect)
[M15] absolute move to the angle 90, motor 3, from 1502: counts every 100 ms [236, 3, -1, -1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]; end 0: reached home after 199 ms and stayed: the command was ignored (or had no visible effect)
[M15] absolute move to the angle 90, motor 4, from -1500: counts every 100 ms [-269, -5, -1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]; end 0: reached home after 200 ms and stayed: the command was ignored (or had no visible effect)
[M15] start at 30 percent, count rising, motor 3, from 1497: counts every 100 ms [200, -34, -37, -36, -36, -37, -36, -36, -36, -37, -36, -36, -36, -36, -37, -37, -36, -37, -37, -37, -36, -37, -36, -36, -36]; end -36: never reached home: the command took over during the drive
RESULT M15 ERROR: the reads died after 'start at 30 percent, count rising', motor 3: motor 3 reads angle 0 twice in a row. Switch the Nezha off and on, press Ctrl-D in the serial console, then go on with the experiments that have not run yet
RESULTS M0=- M1=- M2=- M3=- M4=- M5=- M6=- M7=- M8=- M9=- M10=- M11=- M12=- M13=- M14=- M15=ERROR M16=- M17=- M18=-





