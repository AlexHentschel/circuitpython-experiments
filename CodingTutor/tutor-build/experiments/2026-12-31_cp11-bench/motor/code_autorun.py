"""Runs experiments of the library bench ``code_stage4c.py`` one after the other, without the button menu, and ends: for an unattended board run.

Copy this file to the board as ``/code.py`` and ``code_stage4c.py`` as ``/code_stage4c.py`` (one write batch). Wiring and output are those of
``code_stage4c.py``. ``EXPERIMENTS`` below is the run order; before an experiment in ``WAIT_FOR`` the run waits for button C (blue), and no
button is needed otherwise.
"""

import asyncio

import code_stage4c

# E12 (a move whose shaft does not start; speed 7 raises ValueError) after the lowest speed of 8 percent was built in. The order of the
# library checks is ``(0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 7, 10)``; E11 and E13 (low-speed traces, start delay) ran on their own.
EXPERIMENTS = (0, 1, 2, 9, 10)
# Before these experiments the run waits for button C (blue), for someone who watches the motors (empty: no wait). E10 tells dead reads (the
# shaft turns, the count does not) from ignored commands (the shaft stands still) only by eye.
WAIT_FOR = ()
# The speeds of E13 (percent): 1 to 4 on the V 1.0.3 Nezha, below the library's lowest speed, to see whether its starts fail there at all.
E13_SPEEDS = (1, 2, 3, 4)

code_stage4c._E13_SPEEDS = E13_SPEEDS
code_stage4c.AUTORUN = EXPERIMENTS
code_stage4c.AUTORUN_WAIT_FOR = WAIT_FOR
asyncio.run(code_stage4c.main())
