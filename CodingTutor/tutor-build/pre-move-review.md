# Pre-move review: the Tutor plugin before it moves into this repository

Holds: the two passes that DI-26 sets as conditions for moving the plugin from the sandbox prototype into `CodingTutor/tutor/`:
(P1) no non-public information, (P2) every source cited and credited (DI-2). Findings, the fixes made, and the items that need the
auditor. Read when: deciding the plugin move, or before publishing any Tutor file. Status: **review done 2026-12-26; the move
itself waits for the real-world session and the auditor's look at this file** (`STATE.md`).

Scope: every file of the plugin (startup, skills, hooks, scripts, templates, `bin/`, `MIGRATIONS.md`), the cards in
`persona-draft/` and `learning-path-draft.md`. Method: a read of every file against `README.md` § Hard rules and DI-1, DI-2, DI-6,
DI-13, DI-16, DI-22, DI-24; a search for local paths, names, account details and notes folders; an overlap check of 7 or more
consecutive words against the local LearnHarness snapshot (none found) and of 6 or more words against the private tutorial
folders' text files (two short structural phrases; figures and PDFs not compared).

## Clean

No real person's name, no absolute local path, email, user name, host name, serial number or board ID; no reference to a notes
folder or to an assistant's memory; no student data (templates are empty; every test used simulated students). Quotes are short,
marked and attributed with a location. Every citation key used resolves in `../REFERENCES.md`. No LearnHarness prompt text.

## P1, non-public information: fixed

| Where | Finding | Fix |
|---|---|---|
| card `dialogue-moves` (and skill) | quoted a section heading of the private Keeper handout | "a fixed stand-in for a sensor reading" |
| skill `learning-path`, `learning-path-draft.md` § 6.2, 6.4, 8 | named parts of the handout's solution (a stuck mode, a transition mode, the refined handler, the legend's three icons) | generic wording: "the return to the resting mode", "one handler refined", "a mode the program cannot leave, a missing case, an input accepted at the wrong time", "the icon names the handout's legend asks for"; the concept map's transition-mode node removed |
| cards `sequencing-new-concepts`, `motivation-and-autonomy`, `pushback-and-sycophancy` | temperament of the design student ("the design persona lacks fortitude", "notices and dislikes flattery") | stated as design assumptions about students in general |
| card `wellbeing-and-safety`, skill `wake` | every student example was "she" | "they" |
| card `learner-model-recording` | "the assisting persona": meaningless to a plugin reader | "an AI-agent evidence practice used to build the Tutor", "a write gate for persisted agent memory used to build the Tutor" |
| `MIGRATIONS.md`, `scripts/audit.sh`, two skills' maintenance notes | "sandbox"; pointers that do not resolve from the plugin folder | "planned 0.2.0"; `../tutor-build/audit-design.md`, `../tutor-build/learning-path-draft.md` (relative to the plugin folder) |
| card `exp16-domain-sheet` | "the maintainer's notes": unnamed source | "an open board check in the library's review notes, Exp16 `Notes/motor-review-todo.md`" |

## P2, citations and credit: fixed

| Where | Finding | Fix |
|---|---|---|
| plugin root | no sources or credits pointer; nothing resolved the "DI-n" marks; no ElecFreaks key anywhere | new `tutor/README.md`: what is where, keys resolve in `../REFERENCES.md`, DI-n in `../tutor-build/DESIGN-INPUTS.md`, credits for [Exp16], the ElecFreaks material ([EF-Nezha2], [EF-Lighthouse], [EF-Motor], [EF-Button], [EF-Crash], [EF-Analog], [EF-Feeder], [pxt-nezha2], [pxt-planetx]), [CP-BPI-Bit-S2], the exemplar tutorials, the persona practices, LearnHarness by key only, the unpublished-file locators |
| skill `learning-path` | no source at all | a Sources line: [Exp16], [Exemplar-Lighthouse], [Exemplar-Feeder], [EF-Lighthouse], [Sinha-Kapur-2021], [Loibl-etal-2017], [Lee-etal-2011], [Sentance-etal-2019], [Weintrop-Wilensky-2019] |

## Open, not fixed (should-fix or note)

1. **Core policies 4, 6 and 9** carry no key, though they are research-informed; the reviewer's candidate keys need a check against
   `persona-draft/_consolidation/traceability.md` before they are added (and the second policies part must stay under 9,000 bytes).
2. **`core-policies.md` and several skills** name "the Tutor's references file in the public repository" without a path; the
   converter forbids the file name in the policies on purpose. Once the plugin sits at `CodingTutor/tutor/`, `../REFERENCES.md`
   could replace the phrase (a converter change).
3. **Wrap-up, tidy-notes, handoff and the auditor-model template** adapt practices of the persona used to build the Tutor; the new
   README credits them in one line without a path (see item A).
4. **`REFERENCES.md`**: [Exp16] has no licence recorded, and no licence file exists for the repository or the plugin (see item B);
   five § 2b sources have no redistribution status (nothing stored, none used in the plugin: "n/a, not obtained" would do).
5. `learning-path-draft.md` § 1 names the early testers' course platform (also in DI-20); harmless, not moved with the plugin.
6. Internal labels "(M5)" and "A3 scenario tests" in two skills, "this draft" in `evidence-from-the-robot`: cosmetic.

## For the auditor (all answered 2026-12-26, DI-28: A credit by GitHub URL as [AI-Persona]; B PolyForm Noncommercial 1.0.0 for code, CC BY-NC-SA 4.0 for text, `../../LICENSE.md`; C references, digests and excerpts public, not the PDF, full tutorial or figures; D traits rewritten as design needs, interests removed; E folder name removed from prose)

A. May shipped plugin files point at the assisting persona (`../../ai-persona/`, tracked in this repository) by path, as hard rule 5
   asks for credits, or stay generic (as now)?
B. Which licence covers the repository, the Exp16 libraries and the plugin? None is recorded.
C. **Settled (DI-28):** references, digests and excerpts are fine in public; not the PDF, the full tutorial or its figures. How much of the Keeper challenge's structure may be public? The plugin names the handout's sections (test rig, Watch I–III,
   Reattach), the "always night" stand-in of the test rig, a state machine with a decision table, the sweep and nudge angles; only
   solution-revealing details were removed.
D. The design student's traits are also public in `../notes-learnings-insights_for_building_tutor/01_project-picture.md`: keep
   there, or generalise too (git history keeps them either way)?
E. `../REFERENCES.md` § 4 names the exemplar tutorials' local folder; if that folder name is a real person's or family name, it
   should go.

## Further reading

- `DESIGN-INPUTS.md` DI-2 (citations), DI-6 (role, not person), DI-22 and DI-24 (private tutorials), DI-26 (the move's conditions).
- `README.md` § Hard rules; `../REFERENCES.md`; `architecture.md` § 2 (plugin layout).
