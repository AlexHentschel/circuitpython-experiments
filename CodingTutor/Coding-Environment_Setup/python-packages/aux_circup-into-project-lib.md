# circup into a project's own `lib/` folder (checked recipe)

Holds: the exact `circup` command forms that install Adafruit-bundle libraries into an experiment folder on the computer, with what each
did when tried. Read when: a student's program needs a library that is in no shipped package (a text-display library, a sensor driver),
or the student asks about `circup`. Status: draft (2026-12-31); `evidence-supported` for circup 3.2.1 on macOS 27.3 (Apple silicon),
Python 3.13.11, network available; no board was connected; `install` and `freeze` re-run on 2027-01-01 with circup 3.1.0 and `--cpy-version 10.3.2` (same results). Background on the tool: `ve-core_default.md` § circup.

## The rule and why

Libraries go into the experiment's `lib/` folder on the computer and reach the board with the copy step; nothing may exist only on a board
(design decision: the project folder holds the complete deployment, so it can be archived, versioned and deployed to several boards).
So every `circup` call carries `--path <experiment folder>`. A call without `--path` looks for a mounted `CIRCUITPY` drive and writes to it.

## Command form

```
<VE>/bin/circup --path <experiment folder> --board-id bpi_bit_s2 --cpy-version 10.3.2 <command>
```

- `--path` takes the folder that plays the board's root (the folder that holds `code.py` and `lib/`). `lib/` is created when missing.
- **`--board-id` and `--cpy-version` are required with a plain project folder.** A board drive holds a `boot_out.txt` from which circup reads
  both; a project folder has none, and circup stops with "Missing file boot_out.txt on the device: wrong path or drive corrupted" (tried).
  The two flags replace it. Values for this kit: board id `bpi_bit_s2`; the CircuitPython version the experiment targets (10.3.2 recommended).
- circup needs the network at the first use (it downloads the Adafruit and the Community bundle, about 179 MB, into the user's circup
  cache); later calls reuse the cache (`--offline` exists to use only the cache; not tried).

## Commands tried (each with the form above)

| Command | Result |
|---|---|
| `install adafruit_ticks` | wrote `lib/adafruit_ticks.mpy` (the 10.x `.mpy` build: header `43 06 00 1f`) |
| `install --py adafruit_display_text` | wrote `lib/adafruit_display_text/` and its dependency `lib/adafruit_bitmap_font/` as `.py` sources; `adafruit_ticks` reported "already installed" |
| `install -r <file>` (file lists one library per line) | installed the listed libraries |
| `list` | "Found device bpi_bit_s2 at <path>, running CircuitPython <the `--cpy-version` value>", then which libraries are outdated (circup 3.2.1). circup 3.1.0 stops with `UnboundLocalError: cannot access local variable 'cpv'` in `mpy_mismatch` on a project folder, for every `--cpy-version` value tried (10.3.2, 11.0.1) |
| `freeze` | printed `adafruit_ticks==1.1.7`: the pinned versions of the bundle libraries found in `lib/` |

Choosing `.mpy` or `--py`: `.mpy` (default) is the small build the board runs; `--py` gives readable sources and editor hover text for the
library, at about ten times the size (the shipped Exp16 library: 444 KB as `.py`, 40 KB as `.mpy`). The board's free space is slightly over 900 KB, shared with the student's code and the
shipped libraries: prefer `.mpy`, and use `--py` only for a library the student wants to read.

## What circup does not do

- It does not know the Exp16 libraries (`planetx`, `display`, `buttons`, `leds`): they are in no bundle. They stay in the Tutor's package.
- It never touches the board in this form. The board gets the files from the copy step, after the student's go-ahead.
- Library names in a bundle are the import names (`adafruit_ticks`), not the PyPI names (`adafruit-circuitpython-ticks`).
  `pip install adafruit-circuitpython-<name>` installs for the computer and requires Blinka: never use it to prepare a board
  (`aux_not-expected-packages.md`).

## References

- Adafruit guide (commands, `--path`, requirements): https://learn.adafruit.com/keep-your-circuitpython-libraries-on-devices-up-to-date-with-circup/overview
- circup documentation: https://docs.circuitpython.org/projects/circup/en/latest/ ; repository https://github.com/adafruit/circup
- The bundles circup reads: https://github.com/adafruit/Adafruit_CircuitPython_Bundle and https://github.com/adafruit/CircuitPython_Community_Bundle
