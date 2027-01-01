# ENVIRONMENT: software stack and versions

The numbered stack configurations that experiments and deployments refer to are in `STACK-CHANGELOG.md`; this file holds the detail of how the development machine was read.

Holds: versions of everything a Tutor experiment depends on. Read when: running or reproducing an experiment. Re-check at the start
of any experiment session (commands below) and update the table with the date checked.

## Development machine (Alex's Mac; Tutor development and setup)

Checked 2026-12-21.

| Component | Version | How checked |
|---|---|---|
| macOS | 27.3 (Darwin 27.3.0, arm64) | `sw_vers -productVersion` |
| Cursor | 3.35.11 (commit `5f33098f`) | `cursor --version` |
| Claude Code extension in Cursor | 2.1.354 (newest of three installed dirs: 2.1.352 to 2.1.354) | `ls ~/.cursor/extensions \| grep anthropic` |
| Claude Code CLI on PATH | 2.1.285 (differs from the extension's bundled version) | `claude --version` |
| CircuitPython Sync extension | `padgettholdings.circuitpythonsync` 2.2.2 | extension dir name |
| Python language server in Cursor | `anysphere.cursorpyright` 1.0.13; `ms-python.python` 2025.6.1 | `cursor --list-extensions --show-versions` |
| VS Code | **not installed** on this machine | `/Applications/Visual Studio Code.app` absent, no `code` on PATH |
| Model used by the assisting persona this session | `claude-opus-5-5` | session system prompt |

## Target hardware and firmware (what the Tutor teaches)

| Component | Version / detail | Source |
|---|---|---|
| Board | BananaPi BPI-Bit-S2 (ESP32-S2), board id `bpi_bit_s2` | Exp16 `README.md` |
| Firmware | stock CircuitPython 10.3.2 (recommended, DI-36; the Exp16 `README.md` still names 10.3.0) | `DESIGN-INPUTS.md` DI-36; Exp16 `README.md` |
| Libraries | Exp16 `lib/` (display, buttons, planetx), bundle `asyncio` + `adafruit_ticks` | Exp16 repo, branch at time of use: record the commit |
| Breakout and modules | ElecFreaks Nezha2 (ports J1 to J4, M1 to M4, shared IIC), PlanetX smart motors and sensors | Exp16 `README.md` |

## Student machines (field test)

Unknown. Record per machine once known: OS, VS Code version, Claude Code extension version, Claude plan / account type, other
extensions (CircuitPython-related, Python language server), Python, Exp16 commit deployed.
