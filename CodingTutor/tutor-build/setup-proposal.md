# Setup proposal: install, first contact, daily start (one page)

Status: **proposal, not agreed** (2026-12-23). Structure in `architecture.md`; mechanisms in `deployment-options.md`. Principle:
every step that changes the student's computer is explained first and done only after an explicit yes (DI-1, DI-17).

## Install (once per computer, by the student with a parent or the auditor present)

1. **Get the Tutor core:** clone or download the public repository; the Tutor is the plugin folder `CodingTutor/tutor/`.
2. **Create the workspace:** one folder the student agrees on (e.g. `~/Tutor/`), from the workspace template
   (`CodingTutor/tutor/templates/workspace/`: `.claude/settings.json` with auto memory off, empty `records/other/` index and
   README, empty `records/auditor/` from the auditor-model template).
3. **Enable the plugin for that workspace only:** open the workspace in VS Code, then in Claude Code add the checkout as a local
   plugin marketplace and install the plugin at project scope (`/plugin marketplace add <checkout>/CodingTutor`, then
   `claude plugin install tutor@<marketplace> --scope project`). Untested on a clean account: settings alone do not activate it
   (tested), so this explicit step is needed; it is also the moment the student is told that a plugin runs with their user rights.
4. **Check:** start a new chat in the workspace; the Tutor greets, states the core version and offers `/new-student`.

Nothing else is installed. Python environment, CircuitPython tools and editor extensions are discussed later, inside tutoring,
and installed only on the student's explicit instruction (DI-17).

## First contact: `/new-student <nickname>`

1. Say in a few plain sentences what the Tutor is, what it records, where (this folder, on this computer, not shared with other
   students), that the student can see everything at any time, and that the language model runs on the AI company's servers
   (DI-13). Ask for approval to create the record folder.
2. On yes: create `records/students/<nickname>/` and `tutor-notes/<nickname>/` from the templates. The nickname is the only name
   stored (DI-13).
3. Ask two or three short questions only (how they like explanations, what they built in MakeCode, which folder their projects
   go in); everything else is learned over time (DI-5).
4. Agree the working folders and record them in `profile.md`.

The same person may start fresh as a new student; the Tutor does not link the two unless asked (DI-13).

## Daily start

- Opening a chat runs the SessionStart hook: startup text plus the roster. One student folder: the Tutor assumes that student and
  says so in one line. Several: it asks who is there. None: it offers `/new-student`.
- `/wake <nickname>` names the student directly; `/wake auditor` starts an auditor session (identification as in DI-6; the
  private-chat question as in DI-16).
- `/wrap-up` (or the Tutor's offer near the end) updates the session record, the learner model and the working notes.
- `/my-records` (or any plain request) shows all records with their paths.

## Upgrade

Update the checkout. The next chat reports the new core version; record changes between versions are explained and applied only
after a yes (`architecture.md` § 4).

## Decisions for the auditor

1. Workspace location and name (`~/Tutor/` proposed).
2. Whether the install is done by the auditor in person (recommended for the field test) or from a written guide.
3. Who controls settings on the student's machine; whether managed settings are wanted (needs an administrator).
