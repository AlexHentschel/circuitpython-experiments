"""Runs experiments of the library bench ``code_stage4c.py`` one after the other, without buttons, and ends: for a board run with no one at the bench.

Copy this file to the board as ``/code.py`` and ``code_stage4c.py`` as ``/code_stage4c.py`` (one write batch). Wiring and output are those of
``code_stage4c.py``; the buttons are not needed. ``EXPERIMENTS`` below is the run order.
"""

import asyncio

import code_stage4c

EXPERIMENTS = (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 3, 8, 9)  # all once, then the three that failed in the first run (E3, E8, E9) once more

code_stage4c.AUTORUN = EXPERIMENTS
asyncio.run(code_stage4c.main())
