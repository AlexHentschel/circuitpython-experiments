# Architecture: how the Tutor is packaged, loaded and kept (proposal v0)

Holds: the proposed structure of the Tutor as a deployable system: what is the Tutor core, where student data lives, which Claude
Code mechanism carries which part, how the core is upgraded, and what is still missing. Status: **proposal, not agreed**
(2026-12-23, planning go-ahead in `STATE.md`). Based on `deployment-options.md` (mechanisms, tested facts) and the design inputs
in `DESIGN-INPUTS.md` (DI-n). Read when: building or changing the Tutor's files, install or records.

## 1. Three places: the core and the tutorials in the checkout, the records in the student's workspace

| Part | Where | Who changes it | Public |
|---|---|---|---|
| **Tutor core** (DI-5): startup text, teaching rules, procedures, templates | a Claude Code plugin folder in this repository, `CodingTutor/tutor/` | the auditor, via the repository | yes |
| **Tutorials** (DI-21, DI-22, DI-24): one subfolder per tutorial with its experiments, given programs, handouts, figures, expected answers and a `manifest.md` (hardware, prerequisites, settings such as the recommended CircuitPython version) | `CodingTutor/tutorials/<name>/` in the checkout; the core's learning-path skill reads the tutorial in use | the auditor | no by default: the folder's content is blanket git-ignored except its `README.md`; publishing a tutorial is an explicit `.gitignore` exception |
| **Student workspace**: learner models, auditor model, `other/`, the Tutor's working notes, the student's projects | a folder on the student's computer that the student opens in VS Code (e.g. `~/Tutor/`) | the Tutor and the student | no, never committed |

Why a plugin: a plugin loads only in a workspace that enables it. The repository then holds no `CLAUDE.md` or `.claude/` for the
Tutor, so development sessions in this repository never load Tutor rules (the auto-load hazard). Updating the checkout updates the
core and leaves every workspace and every private tutorial untouched (DI-1, DI-5, DI-24). Tested headless; the VS Code check is open (`deployment-options.md`).

## 2. The plugin (Tutor core)

```
CodingTutor/tutor/
  .claude-plugin/plugin.json        name "tutor", version
  startup/core-stance.md            who the Tutor is, the three roles, disposition, register (new; DI-3, DI-6, DI-7)
  startup/core-policies.md          the eleven policies (from persona-draft/)
  hooks/hooks.json                  SessionStart -> scripts/session-start.sh; PreToolUse (Bash) -> scripts/guard.sh;
                                    UserPromptSubmit -> the time of each message
  scripts/session-start.sh          prints the startup tier, the date, the core version and the student roster
  scripts/guard.sh                  asks before installs and deletions (DI-17), deterministic backstop
  skills/<topic>/SKILL.md           one model-invoked skill per on-demand file (11), description = its "read when" trigger
  skills/new-student/SKILL.md       /new-student <nickname>   (DI-9, DI-13, DI-1 handshake)
  skills/wake/SKILL.md              /wake <nickname> | /wake auditor
  skills/wrap-up/SKILL.md           end of session: update the learner model and the working notes
  skills/tidy-notes/SKILL.md        learner-model maintenance (split, archive, review adaptations; only that student's records)
  skills/handoff/SKILL.md           auditor: a six-part block to continue a longer task in a new chat
  skills/my-records/SKILL.md        release of all records with paths (DI-13); also triggered by a plain request
  templates/                        learner model, auditor model, other/ index and README, workspace settings
  MIGRATIONS.md                     record-format changes between core versions
```

**Startup tier = SessionStart hook output** (matchers `startup|resume|clear|compact`, so it returns after compaction):
`core-stance.md`, `core-policies.md`, then a generated block: today's date, the core version, the student folders found, and the
DI-9 rule applied to them (none: offer `/new-student`; one: assume that student, say so in one line; several: ask); with exactly
one student folder, that student's start-read records follow. The hook runs the startup script once per part (stance;
generated block; policies 0 to 5; policies 6 to 10; records: an index with the must-read files; records: the latest session
record and the evidence lines), because Claude Code passes a hook's output to the model in full only
below about 10,000 characters (a larger output reaches it as a 2 KB preview; tested 2026-12-23,
`experiments/2026-12-23_scenario-tests.md`). Each part stays under 9,000 bytes. The core stance carries a short
situation-to-skill table, because with the policy summaries in context the model otherwise rarely loads the detailed skills. The
startup tier is context, not enforcement.

**On-demand tier = model-invoked skills.** Claude Code keeps each skill's description in context and loads the body when it
applies, which is the DI-10 on-demand mechanism natively. Each of the 11 files of `persona-draft/on-demand/` becomes one skill
body; `INDEX.md`'s trigger becomes the description; the card format is kept. `user-invocable: false` keeps them out of the `/`
menu. The draft in `persona-draft/` stays the editing source until the plugin replaces it.

**Procedures = skills.** `/new-student` and the auditor's `/handoff` are user-invoked only (`disable-model-invocation: true`);
`/wake`, `/wrap-up`, `/tidy-notes` (learner-model maintenance) are also model-invoked, because the model cannot follow a
user-only skill that the startup text points to (tested 2026-12-23). `/my-records` is
both, because a vague request also counts (DI-13).

**Deterministic backstops = PreToolUse hook** on Bash: package installs (`pip`, `conda install`, `brew`, `npm`, `curl | sh`) and
deletions (`rm`, `mv` over a file, `git clean`, `git reset --hard`) get `permissionDecision: "ask"` with a one-line reason, so the
student sees and decides. This supports the invariants of policy 10; it is not a defence against the student (DI-14).

**Clock and records reminder = UserPromptSubmit hook** (`scripts/prompt-context.sh`): two lines added to the context with every
student message (about 230 bytes): "Time of this message: HH:MM" and "Records as you go: if this message or your last reply brought
an attempt, a file, a run result, a prediction, a guess at a cause, a decision or a consent, write its line (with its source) in
this turn." The reminder keeps records current through long sessions: in the A3b tests the longest run of turns without a record
write fell from 2–10 to 1 (`experiments/2026-12-24_a3b-learning-path-tests.md` § Record-keeping hook); a blocking Stop hook, like
the assisting persona's, was not needed, and it would show the student an extra pass after every reply. The conversation shows no clock otherwise; the line paces what is set in minutes: the trusted-adult pointer in
a crisis (DI-23) and the spacing of board checks (DI-22). Tested headless with CLI 2.1.285 (2026-12-24).

Not used for now: `CLAUDE.md` in the workspace (the hook covers it, and keeps one source), output styles (they drop coding
instructions), subagents (no task needs a separate context yet; a candidate later for record maintenance).

## 3. The student workspace

```
~/Tutor/
  .claude/settings.json             enables the plugin; "autoMemoryEnabled": false (records stay where the student sees them)
  records/
    students/<nickname>/            learner model, one per student (DI-4, DI-13)
      profile.md                    nickname, preferences incl. tutor working style, agreed folders, consents (verbatim + chat ref)
      knowledge.md                  concepts met, with evidence and a recall estimate (DI-4)
      sessions/<date>.md            short session records at moderate granularity (what was relevant then)
      wellbeing.md                  confidential notes (policy 0); released on request like everything else
    auditor/auditor-model.md        default auditor model from the template, adapted locally (DI-6, DI-16)
    other/INDEX.md, README.md       minimal index plus setup and maintenance instructions; per-person folders on demand (DI-16)
  tutor-notes/<nickname>/           the Tutor's working notes: planned checks, didactic material and its solutions (DI-14, DI-17)
  projects/                         the student's code, unless the student agrees other folders (recorded in profile.md)
```

Identity rule (DI-13, DI-16): only the nickname, never a real name, birthday, birthplace, sex or gender; crisis details only in a
crisis. The workspace may contain several students' folders (shared computer, DI-13); students sharing one login share what is
recorded there.

## 4. Upgrade path

The core carries a version; each record folder notes the core version that last wrote it. `/wake` compares them; on a difference
it reads `MIGRATIONS.md`, tells the student in one line what changes in their records, and migrates only after a yes. The learner
model never writes back into the core (DI-5). Core improvements come from the auditor reviewing patterns across students with
consent (DI-6, DI-8), through the repository.

## 5. How the draft maps

| Draft part | Goes to |
|---|---|
| `startup/core-policies.md` | `startup/core-policies.md`, printed by the SessionStart hook |
| 11 `on-demand/*.md` files, 82 cards | 11 model-invoked skills |
| `INDEX.md` triggers | skill descriptions |
| policy 10 invariants (folders, installs, deletions) | startup text plus the PreToolUse backstop |
| learner-model-recording cards | `/new-student`, `/wrap-up`, `/my-records` procedures and the templates |
| evaluation-and-audit cards | the auditor's review procedure (gap 6) |
| `_consolidation/` | not shipped |
| `learning-path-draft.md` §§ 2–7 | the plugin-only skill `learning-path` (one row in the core stance's situation table); its tutorial content moves to `tutorials/exp16-onboarding/` once that module exists |

## 6. Gaps: what a full Tutor needs that the draft does not cover

| # | Gap | Proposed source |
|---|---|---|
| 1 | Core stance: who the Tutor is, roles, disposition, register (startup) | DI-3, DI-6, DI-7; adapted from the assisting persona's rules |
| 2 | Learner-model schema and templates, incl. the recall estimate and its per-student calibration | DI-4; research leads named there (knowledge tracing, open learner models), not yet read |
| 3 | Auditor model content, role-level and depersonalized | the assisting persona's working style; the auditor approves what is published |
| 4 | Session routines: first contact, wake, wrap-up, student-run maintenance cycle | DI-1, DI-5, DI-9; field test |
| 5 | Exp16 learning path: which projects, in which order, with which concepts | the auditor; the exemplar tutorials; Exp16 |
| 6 | Auditor review workflow and the core-improvement path | DI-6, DI-8; the evaluation-and-audit cards |
| 7 | Student-tester mode (writes into core copies and other learner models when directed) | DI-15 |
| 8 | Tools conversation: Python environment, CIRCUITPY drive and serial access as agreed folders | DI-17; `../materials/mini-how-tos/` |
| 9 | Evidence from the robot: the Tutor cannot see the hardware; how the student reports behaviour and serial output | design; field test |
| 10 | Field-test logistics: cohort, accounts and plans, who controls settings, consent | the auditor (STATE open questions 1, 2) |
| 11 | Behaviour in the VS Code extension (plugin skills, hook, auto mode) | test on a real install |
