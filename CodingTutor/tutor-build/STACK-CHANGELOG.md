# STACK-CHANGELOG: the system configurations the Tutor is tested and deployed on

Holds: one numbered entry per stack configuration (operating system, editor, Python, Python packages, CircuitPython), plus the rule for
when a new entry is added and how probes and deployments name the stack they use. Read when: starting a test, building a probe or a
deployment, or asking "on which stack was this tested?". Detail of how a version was read on the development machine: `ENVIRONMENT.md`.

## How to use it

- A **stack** is the full set of versions below an experiment. Each stack has an ID (`S1`, `S2`, ...) that is never reused or renamed.
- A **probe, a workspace skeleton, a Tutor deployment (plugin version) or an experiment record** names the stack it runs on with one line:
  `Stack: S<n> (tutor-build/STACK-CHANGELOG.md)`, followed by `deviations:` and what differs (or `none`). It does not copy the versions.
- **New entry** when any tracked item changes for a configuration we test or deploy: operating-system family or major version, editor main
  version, the Python minor version or the Miniconda it comes from, the pinned package or the package policy (a group added to the default
  set), the CircuitPython full version, the board bootloader version. Routine patch releases of the unpinned packages do not add an entry:
  they update `Coding-Environment_Setup/python-packages/tested-versions.md`; copy the resolved set here when a new entry is made.
- Old entries stay, with their status set to `superseded` and the entry that replaced them. Nothing is deleted or rewritten.
- The set should change rarely. Evidence labels as elsewhere: `evidence-supported` (read or run), `unverified`, `planned`.

## Entries

### S1: development stack (Exp16 and Tutor development), recorded 2026-12-31

Status: **current** for Exp16 development and the existing test runs. Replaced by: none yet.

| Layer | Version | Evidence |
|---|---|---|
| Operating system | macOS 27.3, Apple silicon (arm64) | `evidence-supported` |
| Editor | Cursor 3.36.4 (based on VS Code 1.151.0); VS Code itself is not installed on this machine | `evidence-supported` (application bundle) |
| Python | 3.13.11 from Miniconda; two developer VEs `CircuitPython_3.13_VsCode` and `MicroControllers` | `evidence-supported` |
| Python packages | full lists: `Coding-Environment_Setup/python-packages/developer-snapshots/`; relevant subset includes `circuitpython-stubs` 10.3.0, `circup` 3.1.0, `pyserial` 3.5, `pytest` 9.1.1, `pytest-asyncio` 1.4.0, `coverage` 7.18.1 | `evidence-supported` |
| CircuitPython | 10.3.0 (stock, BPI-Bit-S2); `mpy-cross` 10.3.0 | `evidence-supported` |
| Board bootloader | TinyUF2 as found on the boards (0.35.0 on the second board) | `evidence-supported` for that board |

### S2: student beta target, recorded 2026-12-31

Status: **superseded by S3** (2027-01-01): the CircuitPython 11.0.1 evaluation ended with the decision to stay on 10.3.x (DI-36); S2 was never deployed.
Replaces: none (S1 stays in use for development). Direction: DI-34.

| Layer | Version | Evidence |
|---|---|---|
| Operating system | macOS on Apple silicon; the student laptop's version is captured by the probe workspace's stack-capture step and recorded here | `unverified` |
| Editor | VS Code, main version recorded when the student laptop is set up (the set-up steps are in `Coding-Environment_Setup/vs-code_setup.md`) | `unverified` |
| Python | 3.14.10 from Miniconda 26.10.0 (fixed on purpose, DI-33); VE `CircuitPython_3.14_VsCode` | `evidence-supported` (scratch install of the official installer, 2026-12-31) |
| Python packages | pinned: `circuitpython-stubs` 11.0.1; everything else newest. Resolved on 2026-12-31 (Python 3.14.10): `pyserial` 3.5, `circup` 3.2.1, `pytest` 9.2.0, `pytest-asyncio` 1.5.0, `adafruit-circuitpython-typing` 1.13.0 (`--no-deps`), `typing_extensions` 4.16.0; optional groups: `coverage` 7.18.1, `ruff` 0.17.8, `numpy` 2.6.0, `matplotlib` 3.11.2, `pandas` 3.1.2, `scipy` 1.18.1, `esptool` 5.7.0, `schemdraw` 0.23 | `evidence-supported` |
| CircuitPython | 11.0.1 (stock, BPI-Bit-S2); `mpy-cross` 11.0.1; library bundle build `11.x-mpy` | host checks `evidence-supported`; on the board `planned` |
| Board bootloader | TinyUF2 0.36.0 (decided together with the 11.0.1 flash) | `planned` |

### S3: student beta target, recorded 2027-01-01

Status: **planned** target of the first beta. Replaces: S2. Direction: DI-36.
Layers not listed here are those of S2 (operating system, editor, Python 3.14.10 from Miniconda 26.10.0 with VE `CircuitPython_3.14_VsCode`).

| Layer | Version | Evidence |
|---|---|---|
| Python packages | pinned: `circuitpython-stubs` 10.3.2 (on PyPI, 644 board definitions, `bpi_bit_s2` included); everything else newest as in S2 | `evidence-supported` (wheel read, 2027-01-01) |
| CircuitPython | 10.3.2 (stock, BPI-Bit-S2, released 2026-11-11); `mpy-cross` 10.3.2 (builds `.mpy` files byte-identical to 10.3.0 and 11.0.1 for the Exp16 library); library bundle build `10.x-mpy` | `evidence-supported` on board 2 (`experiments/2026-12-31_cp11-evaluation.md` runs 19 to 25: memory, functional sections, bench, smoke, motor bench) |
| Board bootloader | TinyUF2 0.36.0 (read as 0.36.0 after the update on board 2; the 10.3.2 flash followed) | `evidence-supported` for board 2 |

## Used by (stack named in the artifact?)

| Artifact | Stack | State |
|---|---|---|
| Exp16 experiment code and its host tests | S1 | stays on CircuitPython 10.3.0 (Alex, 2026-12-31) |
| `setup-package-draft/` build (`mpy-cross`, stubs, bundle) | S1 today; S3 when the build moves to 10.3.2 | no stack line yet |
| Tutor plugin in the sandbox marketplace | not recorded | to do: name the stack in the plugin's release note |
| Beta-layout probe (editor and board checks) | S3 (`BetaLayoutProbe-CP10`, the one to run) | named in its README; the run's `stack-capture.md` to be compared with S3 |
| First supervised student session | S3 (planned) | to do |

## Changelog

- 2026-12-31: S1 and S2 recorded. S2 follows DI-33 (fixed Miniconda interpreter), DI-34 (CircuitPython 11.0.1 as target) and the package
  policy of `Coding-Environment_Setup/PYTHON-ENVIRONMENTS_OVERVIEW.md` (only the stubs pin is locked).
- 2027-01-01: S3 recorded (CircuitPython 10.3.2, stubs 10.3.2, TinyUF2 0.36.0); S2 superseded. Follows DI-36.
