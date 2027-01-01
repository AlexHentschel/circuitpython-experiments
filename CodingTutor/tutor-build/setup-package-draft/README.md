# Setup package draft: the beta layout's build and copy scripts

Holds: the scripts that build the student's support package and copy an experiment to the board, their host tests and the workspace
skeleton. Read when: building the package, changing the layout or reviewing it. Plan and reasoning: `../beta-layout-build-plan.md`
(to-do T12, `../DESIGN-INPUTS.md` DI-32).

| Path | What |
|------|------|
| `scripts/build_package.py` | builds `.tutor-support/` (compiled library, stubs, sources, scripts) and the skeleton into a new folder; writes `MANIFEST.json` |
| `scripts/copy_to_board.py` | copies one experiment's `lib/` (`--part lib`, task "Copy library to board") or its `code.py` and other files (`--part code`, task "Copy code to board") to a CircuitPython drive; shadow check; shipped into `.tutor-support/scripts/` |
| `scripts/new_experiment.py` | makes `projects/<name>/` from the template plus the shipped library; shipped into `.tutor-support/scripts/` |
| `workspace-skeleton/` | `.vscode/settings.json`, `.vscode/tasks.json` (the two copy tasks, the serial console), the template experiment `projects/_new-experiment/` |
| `tests/` | host tests (pytest); the build tests need `MPY_CROSS` set to the `mpy-cross` binary and are skipped without it |

Build (all paths are arguments; the output folder must not exist or be empty):

```
python3 scripts/build_package.py --exp16 <Exp16 repository> --mpy-cross <mpy-cross binary> \
    --site-packages <site-packages with circuitpython-stubs> --bundle-lib <folder with asyncio/ and adafruit_ticks.mpy> <output folder>
```

Tests: `MPY_CROSS=<mpy-cross binary> pytest tests`. Python 3.9 or later; the scripts that run on the student's machine use only the standard library.
Build output (compiled `.mpy`, stubs, bundle files) is never committed.
