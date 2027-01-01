# Setup package: notes on what to ship to the student (collecting, not built)

Holds: what the student's setup package should contain, as decided or proposed so far: the editor set-up, the board tools, and
the open points. Status: **notes** (2026-12-26, DI-27). Nothing here is built yet; the package itself is later work. Read when:
designing the install, the setup package, or the Tutor's tools conversation. Related: `setup-proposal.md` (install and first
contact), `learning-path-draft.md` § 2 (board workflow) and § 9 (assumptions), `persona-draft/on-demand/tools-and-environment.md`.

The package has two layers (DI-27): **short human-readable directions** for the student and the supervisor, and a **larger
AI-readable set** that the Tutor (or an install helper) follows to apply the details.

## 1. Human-readable directions (draft, compact)

**VS Code extensions to install**

| Extension | Why | Status |
|---|---|---|
| Claude Code for VS Code (Anthropic) | the Tutor runs in it | required |
| Python (Microsoft) | Python support; brings Python Environments and Python Debugger along | required |
| Pylance (Microsoft) | completion and error hints while typing | recommended |
| Ruff (Astral Software) | finds mistakes and formats the code (one tool for both) | recommended |
| indent-rainbow (oderwat) | colours each indentation level, so Python's blocks are easy to see | recommended (with the settings in § 2.1) |
| CircuitPython Sync (Padgett Holdings) | copy buttons for files and libraries to the board; a serial console | recommended, see § 2.2 |
| Claude Diff & Edit (`dfarkash.claude-edits-scm`) | shows the edits Claude makes for review (auditor's recommendation, 2026-12-26) | recommended |
| Code Spell Checker (Street Side Software) | spelling in names and comments | optional |
| a colour theme of the student's choice | comfort | optional |

**Not recommended for students:** Black Formatter (Ruff already formats; two formatters can fight), Code Runner (it runs a file
with the computer's Python, not on the board, so board code fails with confusing import errors), IntelliJ IDEA Keybindings (a
personal preference of experienced developers).

## 2. AI-readable details

### 2.1 indent-rainbow settings (from the auditor's editor set-up)

Apply in the student's VS Code user settings (or the profile used for the Tutor):

```json
"indentRainbow.indicatorStyle": "light",
"indentRainbow.lightIndicatorStyleLineWidth": 2,
"indentRainbow.colors": [
    "rgba(255,255,64,0.3)",
    "rgba(127,255,127,0.3)",
    "rgba(255,127,255,0.3)",
    "rgba(79,236,236,0.3)"
],
"indentRainbow.errorColor": "rgba(140, 140, 140, 0.4)"
```

Meaning: thin 2-pixel lines instead of filled blocks; four colours at higher opacity so the lines show against light themes; an
indent that is not a multiple of the tab size shows grey instead of the default dark red (less alarming for a beginner; the
error still shows).

### 2.2 Board tools: copying files and libraries, the serial console

Current practice in the Exp16 experiment (to be packaged, not yet done):

- **Manifest `.vscode/cpfiles.txt`** (CircuitPython Sync's format): `source_file` or `source_file -> /destination_on_board`;
  `#` comments; never a trailing comment after an active line (it becomes part of the file name).
- **`scripts/sync_files_to_board.py`**: mirrors CircuitPython Sync's "Copy Files to Board" from the manifest; skips unchanged
  files (each write restarts the board); refuses a drive without `boot_out.txt` and prints the board's identity first. Standard
  library only.
- **`scripts/sync_lib_to_board.py`**: replaces CircuitPython Sync's "Copy Libs to Board", which copies `lib/` unfiltered
  (`__pycache__`, `.pyc`, `.DS_Store`, `README.md` ride along); copies only what changed; never deletes on the board.
- **Serial console:** the VS Code task "Serial Monitor (miniterm)" runs `pyserial-miniterm` from the project's Python environment
  (needs `pyserial` there; exit with Ctrl+]); `screen` failed in Cursor's terminal ("no PTY"), so the learning path's `screen`
  line is open (`learning-path-draft.md` A-9 list); CircuitPython Sync's own serial console is the alternative the auditor
  sometimes uses. `scripts/read_serial_log.py` is the read-only, bounded capture for the Tutor (never writes to the board).
- **`.vscode/tasks.json`**: the console, a disconnect task, and dry-run and real tasks for both sync scripts, with the interpreter
  pinned through `python.defaultInterpreterPath`.
- Proposed split: the student copies with CircuitPython Sync's buttons or the tasks; the Tutor uses the scripts (it cannot press
  buttons), always after the student's go-ahead (policy 10's board line); libraries always through `sync_lib_to_board.py`.
  Whether the student needs CircuitPython Sync at all once the tasks exist is open (§ 3).

### 2.3 Python support for board code

- Pylance marks CircuitPython-only modules (`board`, `digitalio`, ...) as unknown unless CircuitPython stubs are present: the
  `circuitpython-stubs` package in the project's Python environment (Exp16 keeps a copy in `stubArchive/`), or the board stubs of a
  CircuitPython extension. To decide which; without either, the Tutor explains the warnings once.
- Exp16 `requirements.txt` (`adafruit_ticks`, `asyncio`) lists board libraries, not host packages; the host environment needs
  `pyserial` (console, Tutor capture) and the stubs. One dedicated environment per DI-17, created only after the student's yes.

## 3. The student install guide vs the developer pre-test

The install guide in the setup package is written **for the student** (and the supervisor at the first install). The auditor's
first real-world session is a pre-test of an early alpha on his developer machine, a different set-up (his own VS Code with a
dedicated profile, his Claude Code set-up kept out of the session by a separate config folder); its steps are not the student's
and do not go into the student guide.

## 4. Open points

1. CircuitPython Sync for the student: keep its buttons and console, or rely on the tasks only.
2. Stubs: the `circuitpython-stubs` package vs a CircuitPython extension's board stubs.
3. The serial console in VS Code's terminal: does `screen` work there; otherwise miniterm or the extension's console.
4. Packaging: where the scripts, `tasks.json`, the manifest template and the settings live in the Tutor's checkout, and how they
   reach the student's workspace (a template folder copied at install, after a yes).
5. Licences and credit for the scripts (written for Exp16 in this repository) and for any shipped stubs.
6. The Tutor's model on the student's machine (settled: Sonnet with high reasoning effort, `STATE.md` § Settled). The Claude Code
   user settings file sets the default model for new chats (`"model": "claude-sonnet-5-5"`, effort under `modelSettings`, not a
   top-level `effortLevel`); picking a model in the extension's prompt box or with `/model` overwrites that default in the same
   file, so a student can switch away. Accepted for the auditor's pre-test. For the students, options to keep the Tutor on Sonnet,
   to test in the sandbox first: a `model` line in the student workspace's project settings (project settings take precedence
   over the user file; unchecked whether the picker then writes into the project file), or an `availableModels` list in a
   managed (administrator) settings file, which limits the models anyone can pick. The bare alias `sonnet` follows Claude Code
   releases (Sonnet 5.6 on 2026-12-30): pin the full model ID the Tutor was tested on.
7. Completion and docstring pop-ups for the Exp16 library while the board runs `.mpy` builds: to-do T12 in
   `../notes-learnings-insights_for_building_tutor/03_open-questions-todos.md` (the `.py` sources as an editor reference, `mpy-cross` in the copy step).
   Probed 2026-12-31 (`experiments/2026-12-30_completion-probe.md`, run 2, all checks pass): the workspace carries the library's `.py`
   sources in `lib/` and, in `typings/`, the CircuitPython stub modules (from `circuitpython-stubs`, without the generic `board`), the
   `circuitpython_typing` package and the student's board pin file as `typings/board/__init__.pyi`, about 1 MB; its
   `.vscode/settings.json` sets `extraPaths: ["lib"]`, `stubPath: "typings"` and `ignore: ["lib", "typings"]`; any Python
   interpreter works for the editor. Still to settle: who refreshes `typings/` when CircuitPython or the board changes.
8. What ties the Tutor to a workspace (read on the auditor's test set-up, 2026-12-31): (a) a VS Code profile's
   `claudeCode.environmentVariables` sets `CLAUDE_CONFIG_DIR` (absolute path) for every folder opened in that profile; (b) in that
   config folder, `plugins/installed_plugins.json` records the project-scope install with the workspace's absolute path
   (`projectPath`) and the cached plugin copy (`plugins/cache/<marketplace>/tutor/<version>/`); `plugins/known_marketplaces.json`
   records the marketplace source folder by absolute path; (c) the workspace's `.claude/settings.json` switches the plugin on
   (`enabledPlugins`, no path); (d) Claude Code keeps the chat transcripts under `projects/<workspace path with / as ->` in the
   config folder, which the start-up audit reads; (e) permissions approved during a session can hold absolute paths in
   `.claude/settings.json` (`additionalDirectories`, an approved `mkdir`). Consequences: open the workspace folder itself (the
   folder VS Code opens is Claude Code's project); renaming or moving the workspace needs the plugin installed again with
   project scope from the new place (whether a stale `projectPath` alone disables it: not tested), the absolute permission
   entries fixed, and leaves the old chats under the old key (no `/resume`, the audit does not see them); moving the config
   folder means changing the profile setting and installing again. The package's install step should avoid absolute paths in
   the workspace's own files where it can.
