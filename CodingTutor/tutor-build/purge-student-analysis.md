# Analysis: a "purge student records" command (2026-12-30)

Holds: the auditor's request for a command that removes everything the Tutor knows about one student, where a student's data
lives today, the risks found, a design sketch and a recommendation. Status: **analysis only; nothing built. Not to be executed
without the auditor's explicit go-ahead (silence is not a go-ahead).** To-do: `../notes-learnings-insights_for_building_tutor/03_open-questions-todos.md` T11.
Read when: the purge command is planned, a second student is to use a workspace that had one before, or a test set-up is reset.

## 1. The request (auditor, 2026-12-30)

- A command "purge student records", multi-step. At the end the Tutor is in exactly the state it would be in had it never known
  the student; the student's records are backed up first.
- The student confirms twice with specific, non-generic words: once right after the command, once after a short summary of the
  process.
- Process: compress all of the student's records into one archive, put it in a place the student chooses, then ask the student
  to delete their folder in the Tutor themselves.
- Precondition named by the auditor: all records of a student sit in one folder. Question: is that already so?

## 2. Where a student's data lives today (sandbox plugin 0.1.1; checked in the plugin's files and in the test set-up)

Not in one folder. In the workspace (the Tutor can reach these):

| Place | What | Per student? |
|---|---|---|
| `records/students/<nickname>/` | learner model: profile, knowledge, sessions (and `sessions/archive/`), well-being, `audit-log.md`, `.audit-request`, `parked/` | yes |
| `tutor-notes/<nickname>/` | the Tutor's working notes: plan with expected answers, tests | yes; kept apart from the learner model on purpose (DI-17: didactic material stays out of it) |
| `records/auditor/observations.md` | notes for the auditor, a nickname at most | shared file, lines about several students |
| `records/other/INDEX.md` | people other than students (a parent of the student, for example) | shared file |
| `tutor-notes/auditor-handoff-<date>.md` | hand-off blocks for the auditor, if saved | shared file |
| the student's own project folders | the student's work, not records | the student's property; not purged |

Outside the workspace, in Claude Code's own config folder (the Tutor cannot reach these without asking, and should not edit them):

| Place | What |
|---|---|
| `projects/<workspace path>/*.jsonl` | the full transcript of every chat: everything the student wrote |
| `projects/<temp-dir path>/*.jsonl` | the transcripts of the record audit's own runs (`scripts/audit.sh` runs a headless session in a temporary folder), which contain the student's conversation as input; one folder per audit run, under an unrecognisable name |
| `file-history/` | snapshots of files the Tutor edited, record files included |
| `sessions/` | the session index |

In the test set-up, the test student's nickname appeared in 9 transcript files under `projects/`, 3 under `file-history/` and 1
under `sessions/`. The VS Code chat panel's history lists the old chats with their content, and a later chat can resume them.
Claude Code deletes old transcripts after a retention period (setting `cleanupPeriodDays`; check the default before relying on it).

## 3. Risks found

1. **The start-up audit would read a purged student's chats into the next student's audit.** `audit.sh` audits every transcript
   of the workspace whose lines are not marked as audited, and keeps that mark in the student's own `audit-log.md`. When the
   folder is gone and a new student starts, the new audit log is empty, so the next session start audits every earlier
   transcript, including the purged student's. It writes into the new student's audit log (and may mark the new student's record
   lines). The same happens whenever a second student starts on a workspace a first student used. Fix (small): audit only
   transcripts that started after the student's folder was created (a creation date in `profile.md` or the audit log's first line).
2. **The purge session recreates the folder.** The purge runs in a chat; its wrap-up would write a session record, and the
   closing audit writes an audit log, both into `records/students/<nickname>/`. The purge must end the chat with no session
   record and no audit request, and the audit must skip a student without a folder (it does: it needs exactly one student folder).
3. **An open well-being flag would be lost.** If `wellbeing.md` holds a line "flagged to the auditor: no", purging removes the
   only trace of a safety concern. Before the purge the Tutor checks for open flags; an open flag goes to the auditor first
   (`wellbeing-and-safety` card), without delaying the student's purge beyond that.
4. **"Never known" is not reachable from inside the Tutor.** The transcripts, the audit runs' transcripts and the file history
   stay in the config folder. Either the student (or the auditor) deletes them by guided steps, or the purge promises less:
   "the Tutor's records are gone; Claude Code's own chat history is deleted by you or after its retention period".
5. **Shared files keep lines about the student** (observations, the other-people index, hand-offs). They move into the archive,
   then out of the shared file, after the student's yes; nothing is deleted without the archive holding it.
6. **The archive is outside the workspace.** Writing to a place the student chooses triggers a permission prompt; that is
   wanted (a deliberate step). The archive holds well-being notes: the student should know, and keep it private.

## 4. Design sketch (if built)

- A skill `purge-my-records` (or the auditor's wording) and a plugin script `tutor-archive-student <nickname> <destination>`
  that makes one `.zip` (macOS `ditto -c -k`; elsewhere `zip -r`) of both per-student folders, the student's lines from the
  shared files and a manifest (date, core version, file list). The script only reads and writes the archive: it deletes nothing.
- Steps: (1) the command → the Tutor names what will happen in two lines and asks for the first confirmation with fixed words
  (for example "purge <nickname>"); (2) the open-flag check; (3) a short summary: archive, where to, what the student deletes,
  what stays (their project folders; Claude Code's chat history unless they delete it) → second confirmation with other fixed
  words (for example "delete my records"); (4) the archive, its path shown, its file count checked; (5) the shared-file lines
  moved out, after the yes; (6) the student deletes `records/students/<nickname>/` and `tutor-notes/<nickname>/` themselves
  (Finder or one command the Tutor shows, run by the student); (7) optional guided removal of the chat history in the config
  folder; (8) the Tutor checks that the roster is empty and ends the chat without a session record.
- Any other answer than the fixed words stops the purge; nothing has changed by then.
- Sandbox tests: a normal purge; wrong or vague confirmation words; a student who stops midway; an open well-being flag; someone
  other than the student asking for the purge (the records-release rules apply).
- Effort: one short build session plus a small simulation round (about five scenarios). Risk 1's fix is needed regardless.

## 5. Recommendation

- **To restart the test with a beta tester now: do not build the command.** Start from a fresh test set-up: a new Claude Code
  config folder and a fresh workspace from the template (the old ones renamed, kept as an archive). That is the only way to be
  sure that no chat history, audit transcript or file snapshot of the earlier student is left; it also avoids risk 1. About 15
  minutes: the install steps plus the model settings.
- **Fix risk 1 before any workspace serves a second student** (small, in the audit script).
- **Build the purge command before beta testers can leave the programme**, with the design above; until then, the auditor does a
  purge by hand with the same steps.
