# L2 / L3 execution plan (2026-12-30)

**Status:** decisions updated 2026-12-30 afternoon. **Library apply still not approved.** Silence is not approval. Do not edit constructors, occupancy, or host tests until Alex gives an explicit go-ahead such as "apply L2 and L3".
**Already done this day, without that apply:** crash-sensor docstring example moved from J3 to J4 (`lib/planetx/crash.py`); this plan; `Notes/l2-l3-board-check.md`; `Notes/gpio-wire-occupancy.md`.
**Audience:** a cold AI with this persona and file access. Human-facing summary was given in chat; this file is the durable plan.
**Pin at writing:** branch `alex/coding-tutor-planning`, HEAD `960b6d4`. Re-read the driver files, `Notes/library-review-todo.md`, and the test files below before executing. Another chat may have moved HEAD.

**Find this record from:** `Notes/library-review-todo.md` (L2, L3); experiment `README.md` § Further reading; persona `CONTEXT.md` § Resumption point; persona `SESSION_LOG.md` entry dated 2026-12-30.

L2 and L3 are the open non-motor library items in `Notes/library-review-todo.md`. L2: light sensor on `Nezha2.I2C` or a motor port raises `AttributeError`. L3: crash sensor on `Nezha2.I2C` constructs and binds SDA; a motor port raises `AttributeError`. GPIO occupancy is now in the same apply (Alex, 2026-12-30). Per-wire splitting is later: `Notes/gpio-wire-occupancy.md`.

## Target (fixed)

A student who passes a non-allowed Nezha2 socket to a GPIO driver gets a clear `ValueError`. A second driver on the same J1–J4 jack raises. Host tests pin that. Board confirmation is a later sitting: `Notes/l2-l3-board-check.md`.

## Confirmed decisions (Alex, 2026-12-30)

1. The 2026-12-28 decisions still stand: light on I2C/motor → same `ValueError` as J3/J4; crash on anything that is not a `Port` → `ValueError` naming J1 to J4.
2. Keep `ValueError` for those wrong-port errors. Motor and I2C use `TypeError` for a wrong port class; that difference is accepted.
3. Switch light and crash host-test fakes to real `Port` objects.
4. GPIO occupancy is in this apply: a second object on the same J1–J4 jack raises. Motor ports already raise. I2C has no per-jack occupancy.
5. Occupancy store should not be a boolean that blocks a later per-wire split. Claim pins on the `Port`; for now every GPIO driver claims both pins. Detail: `Notes/gpio-wire-occupancy.md`.
6. Crash docstring example uses J4 (done).
7. Board check is written up, not run: `Notes/l2-l3-board-check.md`.

## Still open

- Button module and LED strip type checks: recommended yes (localized `isinstance(..., Port)`), not yet confirmed. If included, LED tests that pass `StubPort()` must use a real `Port`. Occupancy must cover every GPIO driver, or a light sensor and a crash sensor can still share a jack.

## Constraints (fixed)

- Do not commit, deploy, or start a board run as part of the apply.
- Do not pin today's `AttributeError` or the I2C crash-sensor accept path.
- Keep the existing light-sensor `ValueError` text for J3/J4: `"The light sensor needs an analog port: J1 or J2."`
- Do not implement per-wire splitting.
- I2C occupancy is out: shared bus.
- Motor occupancy stays on `MotorPort.in_use`.

## Current behaviour (re-check before executing)

| Call | Today |
|---|---|
| `PlanetXLightSensor(port=Nezha2.J3)` or `J4` | `ValueError`: needs J1 or J2 |
| `PlanetXLightSensor(port=Nezha2.I2C)` or `M1`..`M4` | `AttributeError`: no `analog_pin` |
| `PlanetXCrashSensor(port=J1..J4)` | constructs; uses `pins[1]` |
| `PlanetXCrashSensor(port=Nezha2.I2C)` | constructs; binds SDA (`IO20`) |
| `PlanetXCrashSensor(port=M1..M4)` | `AttributeError`: no `pins` |
| Two GPIO drivers on the same J jack | both construct |

## Implementation sketch (provisional)

**Type checks.** `isinstance(port, Port)` in light and crash constructors, then the existing analog check for the light sensor. Same check on button `port=` and on the LED strip if Alex confirms.

**Occupancy.** On `Port`, a set of claimed pins. GPIO drivers claim `port.pins` after the type check, and release on `deinit()`. Crash uses `Button.deinit`; release must run there or in a crash override without breaking `Button(pin)` that has no port. Failed construct must not leave the jack claimed. Host `conftest.py` already frees motor `in_use`; extend it to clear GPIO claims.

**Tests.** Replace light `SimpleNamespace` fakes and the crash fake `_Port` with real `Port` objects. Add wrong-port, occupancy, and deinit-then-reuse tests.

Then run `/Users/alex/Development/PythonVEs/CircuitPython_3.13_VsCode/bin/pytest` from the experiment root. Never `python -m pytest`. Never two suite copies at once.

After the suite is green: update `Notes/library-review-todo.md` and `Notes/test-coverage-gap-analysis.md`. Leave `Notes/l2-l3-board-check.md` as the next board sitting.

## Checkpoints

1. After constructor, occupancy, and fake-port test updates: existing suite still green.
2. After the new error and occupancy tests: suite green.
3. Stop. No commit. Board check waits for the next deploy.

## Authority

- Target-preserving edits after the go-ahead — autonomous.
- Including button/LED type checks — wait for Alex's yes on the recommendation.
- Per-wire API — later, not this apply.
- Commit, deploy, board run — escalate.

## Exit ramps

- `isinstance(Port)` breaks a student-facing construction that is not a test fake: stop and report.
- Occupancy cannot be released on crash `deinit` without changing `buttons.Button`: stop and report.
- Suite failures outside the touched drivers: stop and report.
