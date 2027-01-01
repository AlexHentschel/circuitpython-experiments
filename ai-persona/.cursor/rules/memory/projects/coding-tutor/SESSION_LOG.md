# Session Log — coding-tutor

Per-project session memory for **coding-tutor** (AI programming tutor for Alice; family `education`). Behavioral/process
directives: `../../universal/`. Roster + routing: `../_INDEX.md`. Heavy technical/pedagogy detail lives in the
`CodingTutor/` repo, linked from `CONTEXT.md`.

## Sessions

## 2026-07-15: Session 14 — [coding-tutor] (project bootstrap / setup)

- Context: Alex opened a new project — develop an AI **tutor persona** (teaches student persona **Alice**) running in
  Cursor, transitioning the exemplar tutorials' stack from MakeCode Blocks → **CircuitPython** while keeping the same
  hardware (micro:bit V2 + Nezha2 + PlanetX). Explicit ask: set up the project in persona memory + compose a complete
  picture from all inputs; **do not design the tutor yet**.
- Inputs read in full: `CodingTutor/Initialization-Prompt.txt`; both exemplar prompts
  (`Isana/Crash-Sensor_Mini-Challenge/Tutorial Prompt.txt`, `Isana/LightTower-challenge/Tutorial Prompt.txt`); both
  completed exemplar tutorials (`Tutorial_Complete.md` feeder, `2026-05-15_lighthouse-keeper_v1.0.md`); lighthouse
  `requirements_v1.0.md`; PoC code `Motor-Crash-Sensor-PoC-Prep0{1,2}.py`.
- Artifacts created — **in the CodingTutor repo** (heavy detail):
  - `notes-learnings-insights_for_building_tutor/00_INDEX.md` — KB retrieval map.
  - `.../01_project-picture.md` — complete orientation (3-persona separation, Alice profile, prime goals i/ii/iii,
    tutoring contract, anti-gaming caution, stack transition, exemplars, scope boundary).
  - `.../03_open-questions-todos.md` — queued next steps + open questions Q1–Q6.
  - `digests/exemplar-tutorials_pedagogy-and-stack_digest.md` — detailed pedagogy + stack digest (short summary
    mirrored into `CONTEXT.md` § knowledge base).
- Artifacts created — **in persona memory** (high-level): this file, `CONTEXT.md`, `CONCLUSIONS.md`; roster row in
  `../_INDEX.md` (new family `education`); living-summary pointer in central `SESSION_LOG.md`.
- Key setup decisions:
  - **New project + new family `education`** (finest-grain per DN-MP-1; coarsening later is cheap). Path globs
    `CodingTutor/**` + absolute. **exemplar folders are read-only reference, NOT a detection glob** (they are the
    old MakeCode tutorial work; do not route writes there).
  - M1 note: the currently-open file at session start was an exemplar (matches no glob) → detection would be
    ambiguous, but Alex's explicit instruction ("set up CodingTutor") resolves it. Recorded so a future session doesn't
    mis-route.
  - Pedagogy/science-of-learning knowledge kept **project-local** (Alex's policy), not seeded into `concepts/`.
  - **Alex ratified all three flagged setup decisions (2026-07-15)**: family `education`; exemplar folders read-only-not-a-write-glob; pedagogy kept project-local. Now design ground truth, not a unilateral call.
- Open (also in `CONTEXT.md` / repo `03_open-questions-todos.md`): Q1 state of Alex's CircuitPython Nezha2/PlanetX API;
  Q2 tutor deployment/isolation model; Q3 how to measure the 3 prime skills; Q4 how Alice is simulated for testing;
  Q5 image-generation in the tutor's runtime; Q6 where CircuitPython-era tasks are authored/stored.

## 2026-07-15: Session 14 (cont.) — [coding-tutor] (knowledge gathering: Scheiter transcript ingested)

- Context: Alex opened the knowledge-gathering phase — translate `materials/They Talk Tech transcript.txt` to English,
  then ingest it into a first high-level overview of what to consider/research before designing the tutor.
- Source: German c't podcast "They Talk Tech" live w/ **Katharina Scheiter** (prof. teaching-and-learning research,
  Univ. Potsdam), "AI & education — are we unlearning how to think?". ASR-noisy German.
- Artifacts (CodingTutor repo):
  - `materials/They Talk Tech transcript_EN.txt` — faithful readable English translation (timestamps + speaker labels
    preserved; ASR artifacts cleaned, unclear spots marked).
  - `digests/scheiter-they-talk-tech_digest.md` — detailed self-contained digest (11 themed sections + implications).
  - `notes-.../04_pre-design-considerations-and-research-agenda.md` — **the headline deliverable**: considerations A–D,
    research agenda E (P1–P3), open design questions F.
- Key extracted points (all `unverified` until primary sources read; Scheiter = expert opinion in an interview):
  effort is the *feature* of learning; chatbots exploit cognitive parsimony; illusion of understanding + novice
  overconfidence → self-reported confidence is a bad progress signal (use unaided transfer probes); SRL/metacognition
  (monitoring+regulation, embedded not framework-taught) as backbone; **think-first-then-AI** ordering + reflection
  phase; good tutors ask not answer, LLMs are trained-sycophantic and must be system-prompted away (known-hard;
  endless-question-loop + honest-yet-polite failure modes) — **independent corroboration that our anti-social-engineering
  requirement is a hard research problem**; hybrid LLM+rule-based ITS as architecture bet; learning-by-explaining;
  **programming is especially hard to teach without AI** (our exact domain — first-class constraint).
- Added open questions Q7 (classify Alice-turn: understanding-the-problem vs seeking-solution) and Q8 (must-internalize
  vs fine-to-look-up concepts) to the repo register.
- Routing note: heavy content in the CodingTutor repo; only short source-coverage summary mirrored to `CONTEXT.md`
  (digest workflow). Persona-memory footprint kept minimal.

## 2026-07-15: Session 14 (cont.) — [coding-tutor] (attribution + copyright/publication hygiene)

- Context: Alex flagged that some Scheiter work is gated; he may download papers into `materials/`. Requirements:
  papers must be git-ignored (or confirmed permissively licensed before publishing to his GitHub); **attribution is a
  hard requirement** — consolidate all references in one file, linked from a central root README.
- Investigated the git boundary (evidence-supported): `CodingTutor/` is **not** its own repo — it lives inside
  `github.com/AlexHentschel/circuitpython-experiments`. CodingTutor files (incl. the transcript) are **already tracked**;
  `ai-persona/` (53 files, the private persona memory) is **also tracked in the same repo**.
- Artifacts created (CodingTutor repo):
  - `.gitignore` — ignores `materials/papers/*` (except its README), `*.pdf/epub/mobi/doc/docx`, `.DS_Store`; commented
    (not active) lines to untrack the transcript + translation once Alex decides.
  - `materials/papers/README.md` — git-ignored-folder workflow (only README tracked; force-add only after license
    confirmed).
  - `REFERENCES.md` — consolidated attribution: Scheiter podcast; research-agenda leads (Scheiter tutorial-dialogue
    system `[to locate]`, "Your Brain on ChatGPT" `[to verify]`); hardware/platform links; internal exemplars; plus a
    **licensing & redistribution commit-decision table**.
  - `README.md` (root) — central overview + KB map + licensing policy + **publication-scope caution**.
  - Pointers added to `00_INDEX.md`; policy summary added to `CONTEXT.md`.
- **Two flags surfaced to Alex (his decision; I did NOT untrack or rewrite history):** (1) transcript + EN translation
  are copyrighted third-party content already tracked → recommend `git rm --cached` + uncomment `.gitignore` lines;
  (2) confirm whether `circuitpython-experiments` is public and whether publishing `ai-persona/` memory is intended.
- `[YourBrainOnChatGPT-2025]` citation is `[to verify]` (best-guess Kosmyna et al., MIT Media Lab, arXiv) — must confirm
  before citing; do not present as established.
- **Executed (Alex-approved):** untracked the German transcript (`git rm --cached "materials/They Talk Tech transcript.txt"`,
  staged `D`, local copy kept); the EN translation was never committed. Activated the two `.gitignore` lines so both stay
  out. Gotcha recorded: `git rm --cached` aborts entirely if any pathspec is untracked (the `_EN.txt` file) — pass only
  tracked paths.
- **Remediation completed 2026-07-15.** Repo `circuitpython-experiments` confirmed **public + pushed**, **0 forks / 0
  network** (`gh api`). Committed the forward deletion + attribution set (`README.md`, `REFERENCES.md`, `.gitignore`,
  `materials/papers/README.md`, Scheiter digest, research agenda, memory updates) as `ffdb2d7` on `alex/display-mvp`.
  Then Alex scrubbed the transcript from **all branch history** via `git clone --mirror` + `git filter-repo --path ...
  --invert-paths` + `git push --force --mirror` (rewrote `master` 5458ef3 + `alex/display-mvp` ffdb2d7). Verified the
  file now 404s on `master`. Local branches re-synced to rewritten origin.
- **Accepted residual (Alex's call):** merged **PR #1** still pins pre-rewrite commit `107b91c` and keeps the transcript
  browsable at `/pull/1/files` (force-push cannot touch server-side `refs/pull/*`). Alex chose to **keep the PR** rather
  than file a GitHub Support purge request. Bare-SHA reachability of old commits also accepted. **Gotcha for future**:
  history rewrites do NOT remove data reachable via merged-PR refs — only GitHub Support can.
- **Decided (Alex, 2026-07-15):** keep `ai-persona/` (53 files) **public** in this repo. No credentials in it
  (`settings.toml` gitignored), Alice is a safe pseudonym → acceptable. The persona memory is intentionally public.
  Remediation thread fully closed.

## 2026-07-15: Session 15 — [coding-tutor] (research loop iteration 1: corpus assembly)

- Context: Alex asked me to run an autonomous research loop — assemble a comprehensive corpus of prior work relevant to
  building the tutor (focus Scheiter, not limited), store local copies, follow secondary leads, and produce a **ranked list
  of relevant-but-inaccessible sources** he can then fetch. Explicit balance: inspect-first / false-positives-over-false-
  negatives; broad triage vs deep analysis (deep analysis = next iteration). "then we repeat."
- Method: batched WebSearch across all agenda cells (`04...§ E` P1–P3) → triaged by abstract → batch-downloaded open-access
  PDFs via `curl` (needed `required_permissions:["full_network"]` — arXiv/Springer off the sandbox allowlist).
- Outcome: **17 PDFs** downloaded to `CodingTutor/materials/papers/` (git-ignored). Every agenda cell covered. Highlights:
  Bauer/Greiff/Graesser/Scheiter/Sailer-2025 "Looking beyond the hype" (Scheiter's own AI-effects synthesis, **CC-BY**);
  Kosmyna-2025 "Your Brain on ChatGPT" (P1.2 closed); Ruffle&Riley + Hybrid-reflection-dialogue (LLM CTS design, Q2);
  Kasneci-2026 sycophancy-as-safety (EduFrameTrap); Weintrop-2019 + CodeStruct (block→text); Fan-2024 metacognitive laziness;
  Chase-2009/Munshi-2022/Biswas-2004 (teachable agents / SRL); Kapur PF overview; Mayer&Moreno multimedia; PRIMM practitioner.
- Artifacts (repo): `notes-.../05_research-corpus_iteration-1.md` (**headline deliverable** — catalog + triage + agenda
  coverage + **ranked can't-access list § B** + secondary leads § C); updated `REFERENCES.md` (§2a downloaded / §2b ranked
  to-fetch + licensing table), `00_INDEX.md`, `03_open-questions-todos.md`.
- **Ranked can't-access list surfaced to Alex** (top 3): (1) "From Blocks to Text: Bridging Programming Misconceptions" 2024,
  JECR — our *exact* micro:bit-MakeCode→Python transition, 163 sixth-graders (TOP); (2) **Scheiter's specific LLM
  tutorial-dialogue paper — UNCONFIRMED**, not in her Potsdam pub list (candidates: in-progress; collaborator's; AutoTutor
  lineage via co-author Graesser) — needs Alex's knowledge; (3) AutoTutor-meets-LLMs / MWPTutor (L@S'24, hybrid FSM+LLM).
- All corpus claims tagged `unverified` (triage-depth only; digests next). Licensing default = ignored/not-committed;
  Bauer-2025 is CC-BY (force-add-able if Alex wants it committed).
- Routing: heavy catalog in the repo; persona memory holds only this high-level session entry + resumption pointer (C8).

## 2026-07-15: Session 15 (cont.) — [coding-tutor] (arXiv-access pass: +3 PDFs, corpus → 20)

- Context: Alex said he tried to allow-list arXiv; asked me to retry accessing previously-blocked publications.
- Finding: arXiv is still **off the Cursor *sandbox* allowlist** — a plain `curl` 403s even without elevated perms; the
  allowlist attempt did not take effect this session. Downloads still work via `required_permissions:["full_network"]`
  (unchanged from iteration 1). All arXiv items were already local, so allowlisting mainly buys arXiv *mirrors of gated
  papers*.
- Searched for arXiv/open mirrors of the gated ranked list → downloaded **3 more** (corpus now **20**):
  MWPTutor / "AutoTutor meets LLMs" (arXiv:2402.09216 — was ranked-gated #3, hybrid FSM+LLM, central Q2 evidence);
  "Towards SocratiCode" K-12 programming Socratic tutor (arXiv:2605.17857 — closest age+domain match after gated Blocks-to-Text);
  "Sakshm AI" Socratic coding tutor (arXiv:2503.12479, undergrad pop — read for guardrails, discount age findings).
- Still gated (no open mirror): Blocks-to-Text-Misconceptions + its Croatian same-lineage papers (Žanko/Mladenović/Granić);
  STAP (ACM); SSRN RCT (403 to non-browser, retried); Kapur/PRIMM/Chi primaries; Scheiter-adaptive-2025; Kruger&Dunning.
- **New high-value gated lead added to fetch-list (§B.4)**: "When Generative AI Meets Socratic Method" (JCAL, DOI
  10.1002/jcal.70210) — operationalizes the **Q7** give-answer-only-after-understanding gate (root-cause id + coherent
  solution path; LLM-judgeable). Abstract-level mechanism captured; full method needs the PDF.
- Artifacts updated (repo): `05_research-corpus_iteration-1.md` (§A rows 18-20, revised §B ranked list, §D coverage),
  `REFERENCES.md` (§2a +3 rows, §2b revised). All new claims `unverified` (triage-depth).

## 2026-08-14: Session 15 (cont.) — [coding-tutor] (standalone missing-refs file + Scheiter outreach email; two citation corrections)

- Alex asked for (1) a standalone `MISSING-REFERENCES.md` with full citations (title/authors/year/journal/DOI) and (2) a
  German draft email to Prof. Katharina Scheiter asking for non-paper resources (e.g. a GitHub of her tutoring system).
- Created `CodingTutor/MISSING-REFERENCES.md` (root, tiered: T1 exact-stack/core-design, T2 pedagogy primaries, T3 support,
  + same-lineage + secondary leads + how-to-hand-back workflow). Verified metadata via web search before writing.
- **Two citation corrections (invalidated earlier entries):**
  - Blocks-to-Text-Misconceptions authors are **Mladenović, Žanko & Zaharija (2024)**, JECR 62(5):1082-1106 — earlier
    recorded as "Žanko, Mladenović, Granić" (Granić is on the 2021 IJCCI sibling, not this one).
  - "Adaptive teaching with technology enhances lasting learning" (L&I 2025, 99:102141) is **Sibley, Fabian, … Lachner
    (Tübingen)** — **NOT a Scheiter paper**; earlier mislabeled `[Scheiter-adaptive-2025]` → now `[Sibley-adaptive-2025]`.
  - Also pinned: JCAL Socratic paper = Sun, Zheng, Xu & Yang (**2026**, 42(2):e70210); PRIMM 2017 DOI 10.1145/3137065.3137084.
  - Corrections propagated to `REFERENCES.md § 2b` and `05_research-corpus_iteration-1.md § B`. **Process note**: both errors
    came from triage-depth recording of authors from memory/abstract snippets without verifying — verify author lists before
    committing a citation to a hand-off artifact.
- Drafted the German outreach email (delivered in chat, not stored) — references the podcast, Alex's applied-CS background,
  the daughter's 4-yr Python background + micro:bit/Lego-Technic/Elecfreaks platform, the deliberate first-AI-exposure
  rationale (AI-as-technical-tool, supervised), and a friendly ask for resources incl. their tutoring-system repo.
- Index updated: `00_INDEX.md` now points at `MISSING-REFERENCES.md`.

## 2026-08-14: Session 15 (cont.) — [coding-tutor] (Scheiter email sent; process checkpoint)

- **Outreach email to Prof. Katharina Scheiter SENT** (2026-08-14). Alex finalized/sent it (chose subject with a
  podcast-forward framing rather than a work-like line; several iterations on tone → informal-but-polite German, no
  em-dashes; attached a photo of their first MakeCode project — a rabbit-treat dispenser). **Resources requested in the
  email**: any non-paper resources for building a small CircuitPython AI-tutor — specifically a public **GitHub repo /
  prompts / materials / open-source system** for the tutorial-dialogue system she mentioned in the podcast, plus pointers
  to further work / open-source systems. → Awaiting reply; capture whatever arrives into `materials/` + `REFERENCES.md`.
  If she identifies the specific system, that closes the top unconfirmed lead (`05...md § B.2` / MISSING-REFERENCES #2).
- **Open task on Alex**: obtain the gated *publications* in `CodingTutor/MISSING-REFERENCES.md` (esp. #1 Blocks-to-Text).
- **Gap surfaced (answering Alex's Q)**: `MISSING-REFERENCES.md` is **publication-only** (papers/books + the one system
  lead + secondary paper leads). Non-publication resources we *should* also be hunting are not yet tracked anywhere:
  (a) **open-source tutor code repos** we have papers for but not the code — MWPTutor (github.com/eth-lre/MWPTutor),
  Ruffle&Riley, Betty's Brain, SocratiCode, Sakshm; (b) **benchmarks/datasets** — EduFrameTrap, SYCON-Bench, SocraticMATH,
  MathDial; (c) **existing tutor products to study** — Khanmigo, Anthropic education work; (d) **prompt libraries** for
  Socratic tutoring; (e) **the CircuitPython-driver availability for the Elecfreaks Nezha2/PlanetX stack** — a technical
  resource gap tied to Q1 (exemplars used MakeCode; CircuitPython support must be confirmed). Proposed to Alex: add a
  `non-publication resources` section to MISSING-REFERENCES.md (or a sibling `RESOURCES.md`). *Not yet created — awaiting
  his go-ahead.*
- **Update (2026-08-14)**: item (e) — CircuitPython-driver availability for the Elecfreaks Nezha2/PlanetX stack — is being
  handled by Alex in a **separate workstream** (status: *in progress*). Do NOT track/pursue it inside coding-tutor's
  resource list to avoid double-tracking; it feeds Q1/Q8 when resolved.
- **Update (2026-08-15)**: Alex renamed `MISSING-REFERENCES.md` → **`MISSING-RESOURCES.md`** and asked for a non-paper
  section. Restructured the file into **Part 1 (inaccessible publications)** + **Part 2 (non-paper resources)**. Part 2
  captures the four categories with **verified links** where found: open-source tutor code (MWPTutor `eth-lre/MWPTutor`,
  Ruffle&Riley `rschmucker/ruffle-and-riley`; Betty's Brain / SocratiCode / Sakshm `[to locate]`); benchmarks/datasets
  (EduFrameTrap `KasneciLab/eduframetrap-icml2026`, SYCON-Bench `JiseungHong/SYCON-Bench`, MathDial `eth-nlped/mathdial`;
  SocraticMATH `[to locate]`); products (Khanmigo, Anthropic edu — `[to locate]`); prompt libraries (`[to locate]`); + the
  driver stack row pointing at the separate workstream. `00_INDEX.md` pointer updated to the new filename.
- **Update (2026-08-15) — all `[to locate]` items resolved** (full internet-research pass; findings in `MISSING-RESOURCES.md § Part 2`):
  - **Betty's Brain**: NO open source; free for research/classroom by emailing Prof. Gautam Biswas (gautam.biswas@vanderbilt.edu),
    site dev.teachableagents.org. It's a *science / causal-map* env, not programming → design reference only, not reusable code.
  - **SocratiCode** (arXiv:2605.17857): tutor has no code repo; **Zenodo supplement** doi:10.5281/zenodo.20018098 exists
    (materials/prompts). ⚠️ `github.com/giancarloerra/SocratiCode` is an UNRELATED MCP code-search tool (name collision) —
    do not confuse.
  - **Sakshm AI** (arXiv:2503.12479): proprietary product (sakshm.com / Disha AI), ex-MSR founders; no public repo.
  - **SocraticMATH** (Ding et al. CIKM'24): CONFIRMED `github.com/ECNU-ICALK/SocraticMath` + HF `ulises-c/SocraticMATH`
    (CC BY-NC 4.0, **non-commercial**), model HF `CogBase-USTC/SocraticLM`. Chinese primary-school math → reuse the
    review→heuristic→rectification→summarization *structure*, not content.
  - **Khanmigo**: CONFIRMED public Khan Academy blog write-ups (7-step prompt engineering; "How We Built AI Tutoring Tools";
    "Building a Better AI Tutor: Recent Learnings") — candid on guardrail metrics (answer-give-away rate, cognitive
    engagement), a separate "math agent" verifier, and prompt-length degradation. High design value.
  - **Anthropic Education Report** (Apr 2025): CONFIRMED anthropic.com/news/anthropic-education-report-how-university-students-use-claude
    — 574,740 conversations; ~47% "direct" minimal-effort (the cognitive-offloading figure, P3.10); CS students 38.6% overrepresented.
  - Net: no dead ends; every non-paper resource is now either openly available, access-by-request, supplement-only, or a
    proprietary product to study. `[to locate]` count = 0.
- **Update (2026-08-15) — outreach persisted**: created `CodingTutor/outreach/` with `scheiter-email_de.md` (**sent
  2026-08-14**) and `biswas-email_en.md` (**draft** — explicit ask for Betty's Brain runnable build / source / SRL-scaffold
  + mentor-agent design materials, for non-commercial private use; mirrors the Scheiter email + same rabbit-dispenser photo
  P.S.). Pointer added to `00_INDEX.md § Outreach`.
- **Update (2026-08-15)**: Biswas email **SENT**. Both outreach emails (Scheiter, Biswas) now sent; awaiting replies —
  capture any resources received into `materials/` + `REFERENCES.md`, and if Scheiter names the specific system that closes
  the top unconfirmed lead (`05...md § B.2` / MISSING-RESOURCES Part 1 #2).

## 2026-11-21 — display names in the await note

Alex approved a name fix only. `notes-learnings-insights_for_building_tutor/03_open-questions-todos.md`: S1's Tier 2 examples now say `hold` and `display.repeat_until_cancelled(cb)` (was `pause` and `display.forever(cb)`, including the stale "being made async"). T1 item 4's false-positive example is a lambda passed to `repeat_until_cancelled`. The await rule was already right. The edit is in `99f0697`. Q1–Q8 and T1's investigation are unchanged.

## 2026-12-21 — build working folder `CodingTutor/tutor-build/`

Parallel session (wake). Alex: Exp16 near first mature beta, field test with advanced students; Tutor missing; students use VS Code + Claude Code.
Created `tutor-build/` (AI-facing: `README.md` agent instructions incl. note-keeping/reproducibility duties, `STATE.md`, `ENVIRONMENT.md`, `LOG.md`);
gitignored `tutor-build/private/` for real-student data (public repo, minors); pointer in KB `00_INDEX.md`. Health: KB and this CONTEXT predate
BPI-Bit-S2 / VS Code / Exp16 libraries (listed in `STATE.md`). Uncommitted. No planning/setup go-ahead.

## 2026-12-21 (cont.) — design inputs + citation discipline

Recorded Alex's inputs in `tutor-build/DESIGN-INPUTS.md` (DI-1..7); citation rules in `tutor-build/README.md` § 1 rule 5, `REFERENCES.md` header, `CodingTutor/README.md`. Outreach: neither Scheiter nor Biswas replied. Queued (AI-only): key migration, digest quote audit. Prior art cited: high-assurance persona staging mode / auditor role.

## 2026-12-22 — batch 2 papers cataloged (no digests)

Alex supplied 18 gated papers; renamed to `Key_Short-title_Venue.pdf`, cataloged in `REFERENCES.md` § 2a, KB `05_…` § A2, `MISSING-RESOURCES.md` (4 items left). SSRN 5040921 = Blasco & Charisi 2025, ages 14-16; raised T3→T1 for design consequences (details: `05_…` § A2 note). Iteration 2 deep read waits for Alex. Details: `tutor-build/LOG.md`.

## 2026-12-22 (cont.) — LearnHarness prompts added as a source

Alex added github.com/amosblomqvist/learnharness (prompts + composition). AGPL-3.0; pinned sparse snapshot `CodingTutor/materials/repos/learnharness/` (commit 0f4252e, gitignored via new `materials/repos/` rule). Cataloged `REFERENCES.md` § 2c, KB `05_…` § A3 (#39, T1); prior-art note under DI-5 in `tutor-build/DESIGN-INPUTS.md`. Details: `tutor-build/LOG.md`.

## 2026-12-22 (cont.) — design inputs: learner model, auditor model, adaptivity, `/wake`

Recorded in `tutor-build/DESIGN-INPUTS.md` (DI-4, DI-5, DI-6 updated; DI-8, DI-9 new); term **learner model** settled; `STATE.md`, `LOG.md`, `tutor-build/README.md`, CONTEXT resumption updated. Two of Alex's sentences cut off → open question in `STATE.md`.

## 2026-12-22 (cont.) — research distillation plan drafted

Autonomous multi-pass plan (local working notes, uncommitted; execution not authorized): master + per-source sub-agents (Haiku 5.5 first pass, Sonnet 5.5 later), L1 source → L2 groups (<10) → L3 synthesis, ≤4 passes, conservative relevance culling. Built on high-assurance `14-plan-authoring.mdc` + M14 extraction plan. Stage 2 (Alex): self-re-planning transformation into an early-version source-informed Tutor persona portion (startup vs on-demand tiers, index, removable consolidation notes). Kickoff prompt on Alex's request. Absolute paths removed from `DESIGN-INPUTS.md`; older ones flagged. Details: `tutor-build/LOG.md`.

## 2026-12-22 (cont.) — consolidation pass

Distillation plan consolidated (v0.6: semantic cross-references, model routing as table, pilot + calibration merged). Committed notes: `tutor-build/STATE.md` rewritten to current state; DESIGN-INPUTS DI-8 status wording reconciled, DI-10 (startup vs on-demand persona reading) added; absolute local paths replaced by folder names + `REFERENCES.md` pointer (REFERENCES § 4, exemplar digest, KB `00_INDEX`, `01_project-picture`, `tutor-build/README.md`); numeric rule references made semantic; they/them for Alex in `tutor-build/README.md`. CONTEXT resumption rewritten.

## 2026-12-22 (cont.) — citation-key migration

20 older keys → Author[s]-year, 20 PDFs renamed; author lists verified from title pages (fixes: SocraticLLM = Ding et al.; PRIMM practitioner = Sentance 2021; Fan et al. 2025; "Kapur BOLD overview" = Kapur & Roll manuscript, duplicate). All keys resolve, all PDFs referenced. Cut-off-sentence items dropped (Alex: artifacts). Details: `CodingTutor/tutor-build/LOG.md`.

## 2026-12-22 (cont.) — auditor as role; pronoun preference

DI-6: the Tutor knows only "the human auditor" (they), never Alex by name; other experts may hold the role. Plan stage-2 D2 updated. Alex's pronoun preference recorded in `universal/WORKING_STYLE.md` § Human Profile.

## 2026-12-22 (cont.) — closing review phase

Distillation plan v0.7: final phase = full review + consolidation (run records, Tutor-project records, persona memory, semantically adjacent records) producing a short list of pending destructive ops for Alex (none executed by the run).

## 2026-12-22 (cont.) — distillation run authorized

Kickoff written (plan v0.8 + kickoff in local working notes); continuations via session-local CronCreate at 03:30 and 08:40 MST (cloud /schedule cannot reach local gitignored corpus). Go-ahead recorded in `CodingTutor/tutor-build/STATE.md`.

## 2026-12-22 (cont.) — distillation run completed

Stage 1 ended after three passes (full first pass, full second pass with a judge per digest, targeted third pass on 8 sources); the
last synthesis judge found no material change. Stage 2 drafted a startup file (10 policies) and 10 on-demand files (70 cards) and is
in review rounds (fidelity, consistency, cold-AI scenarios). All in local working notes; committed edits so far: stale transcript-
tracking notes corrected in `CodingTutor/.gitignore`, `CodingTutor/REFERENCES.md`, `CodingTutor/README.md`; one DOI fixed in
`REFERENCES.md`. Method learning on usage-limit continuations: `concepts/ai-tooling.md` ("Scheduling a continuation of local work").
Closing review so far: committed progress lines in `CodingTutor/tutor-build/LOG.md` and `STATE.md` (phase, go-ahead, next step);
stale board/IDE line fixed in `CodingTutor/README.md`; this project's `CONTEXT.md` scope and resumption point updated. Method
learning: `concepts/ai-tooling.md` ("Distilling a source corpus into persona rules").
Stage 2 ended after six review rounds (Alex raised the cap from 4 to 6 mid-run); final draft 10 policies + 71 cards; run
complete ~09:45 MST. Open for Alex (recorded in `CodingTutor/tutor-build/STATE.md`): review of the draft, pending destructive
clean-ups, the Tutor's position on students using other AI tools, possible Exp16 library defects.

## 2026-12-23 — review answers, design inputs DI-11 to DI-19, draft versioned

Alex's answers and brain dumps recorded as `CodingTutor/tutor-build/DESIGN-INPUTS.md` DI-11 to DI-19 (index at its top) and
integrated into the draft, each change checked by an independent sub-agent review. Draft now versioned in
`CodingTutor/tutor-build/persona-draft/`. Clean-ups granted and recorded in `../../PERMITTED_DESTRUCTIVE_ACTIONS.md`
(`G-2026-12-23-1` spent, `G-2026-12-23-2` active until the draft is integrated). Exp16 findings filed for cold sessions
(exp16 `Notes/motor-review-todo.md` T11, `Notes/library-review-todo.md` L1–L4). Next: read current Claude Code docs, then a
one-page setup proposal (new-student command, install step).

## 2026-12-23 (cont.) — overnight run 2: plan, architecture, sandbox prototype; execution handed off

- Alex granted scope A+B+C of `CodingTutor/ai-notes/resource-research/KICKOFF-2.md` (planning the Tutor; a sandbox prototype only).
- Done and committed (`7c3c713`, `24870de`): digest quotation audit, stale KB facts fixed, `deployment-options.md`,
  `architecture.md`, `setup-proposal.md`, `PLAN.md` v0. Sandbox: plugin v0.1.0, workspace template, harness with 10 scenarios;
  smoke test s01 passed end to end. Skills shortlist for the morning review: `.../resource-research/run2/skills-shortlist.md`.
- Alex: the remaining execution (test rounds, fixes, morning report) runs in a fresh session from a handoff prompt
  (`.../resource-research/KICKOFF-3-handoff.md`); state in `RUN-STATE-2.md`.

## 2026-12-23 (cont.) — overnight run 2, part 2: scenario tests, persona merge (executed from KICKOFF-3)

- 114 headless scenario runs (tutor sonnet 5.5 medium, student sonnet 5.5 low, judge opus 5.5); rounds r1-r3 then E3 e1-e4 and
  a tutor-model probe; committed `bb7d624`, `b48d34c` (experiment record `CodingTutor/tutor-build/experiments/2026-12-23_scenario-tests.md`,
  card fixes in `persona-draft/`, architecture/deployment facts, LOG, STATE). Morning report: `.../resource-research/run2/morning-report.md`;
  merge analysis: `.../run2/persona-sources-analysis.md`; sandbox plugin final copy `TutorSandbox/snapshots/tutor-final-run2/`.
- [project:coding-tutor] Insight (evidence-supported, probe + session logs): Claude Code passes hook output to the model in full
  only below ~10,000 chars (larger -> 2 KB preview); the Tutor's startup must be split into parts. With full policy summaries in
  context the model rarely loads detailed skills unless a situation-to-skill table tells it to; user-only skills cannot be
  followed by the model.

## 2026-12-23 (cont.) — outlook after run 2; next work split into two fresh chats

- Continuations cancelled (none remain). Alex asked for the next steps to a first version and the AI-heavy work that needs little
  input from him: candidates A1–A5 recorded in `CodingTutor/tutor-build/STATE.md` § Candidate autonomous work (re-test, multi-session
  tests, learning-path draft, tools and robot-evidence skills, learner-model research). None has a detailed adaptive plan yet
  (checked against `reference/flexible-plans-for-ai-execution.md`).
- Alex: execute nothing without his explicit instruction; continue in fresh chats (planning; decisions with him). Kickoffs:
  `CodingTutor/ai-notes/resource-research/KICKOFF-4-planning.md`, `KICKOFF-4-decisions.md`.

### 2026-12-23 (late morning) — planning chat for A1–A5 (no execution)

- Artifacts: `CodingTutor/tutor-build/PLAN-next.md` (adaptive plan A1–A5: loop-bounds table, recoverability defaults, pre-flight,
  budget rule, order with `-P 6`); `PLAN.md` gained known unknowns KU1–KU8, assumptions register AS1–AS8, fix-loop cap, M4 change;
  review passes 1, 2, 4 in `LOG.md`; kickoff `CodingTutor/ai-notes/resource-research/KICKOFF-5-execution.md`, run state `RUN-STATE-3.md`.
- Insight [project:coding-tutor]: harness v3 always loads the live plugin folder, so a fix during a running round changes the system
  under test; the plan gives harness v4 a plugin-path option and runs frozen copies. Budget fact: ~0.9 % of a five-hour window per
  scenario run (run 2), so time, not budget, binds before a window reset at `-P 4`.
- Kickoff updated (same file): continuations at 12:55 and 16:00 MST and `caffeinate -dims` pre-approved by Alex, both no-op unless
  the run was interrupted; granted parts now come from the launch message. Execution started 11:32 with A1, A2, A4, A5 (A3 withheld
  by Alex for a parallel chat).
- Insight [universal] (single incident): a `<placeholder>` in a kickoff prompt that the human must edit before pasting got pasted
  unfilled, so the executor had to stop and ask; take human-supplied values (grants) from the launch message instead. Also: advice
  framed "when you start X" about a part the human had deferred read as a proposal to start it now; state "no action needed now" first.
- A3 parallel-run rules persisted at Alex's request ("I will have forgotten by the time we get to the kickoff"):
  `CodingTutor/tutor-build/PLAN-next.md` § 5 "Running A3 in its own chat"; pointed to from `STATE.md` § Next step and this
  project's CONTEXT status line. Lesson: advice for a later chat goes into the plan file that chat's kickoff will read, not only chat.
- Committed `f62fc89` (Alex's yes): STATE, LOG and persona memory, including the planning chat's edits; `PLAN-next.md`, `PLAN.md`, `README.md` left uncommitted pending Alex.

## 2026-12-23 (execution run 3, PLAN-next A1, A2, A4, A5; A3 withdrawn by Alex)
- Artifacts: `CodingTutor/tutor-build/experiments/2026-12-23_run3-tests.md` (criteria, method, r4/m1/t1 results, fixes,
  improvement areas); cards `CodingTutor/tutor-build/persona-draft/on-demand/tools-and-environment.md`,
  `.../evidence-from-the-robot.md` (+ INDEX entries; fixes in help-ladder, learner-model-recording, wellbeing cards); two
  link-only records in `CodingTutor/REFERENCES.md` § 3; sandbox harness v3b/v4b, multi-session harness v4 (outside the repo).
- [project:coding-tutor] Insight: the test judge saw tool calls but not their results, so truthful "the shell was denied"
  reports were scored as invented; 13-17 % of Tutor turns in every round hit a denied compound shell command. Run-state:
  the local AI working notes of the Tutor build (RUN-STATE-3).

## 2026-12-23 (A3 run, own chat: Exp16 learning-path draft and scenario tests)
- Artifacts: `CodingTutor/tutor-build/learning-path-draft.md` (proposal), `CodingTutor/tutor-build/experiments/2026-12-23_a3-learning-path-tests.md`,
  three `[proposal, DI-20]` cards appended in `persona-draft/on-demand/` (sequencing, motivation, help ladder), `[Exp16]` record in
  `CodingTutor/REFERENCES.md`; sandbox: skill `learning-path` in frozen copies `snapshots/tutor-p1{a..f}`, scenarios `harness/scenarios-p1/`.
- [project:coding-tutor] Insight: the converter asserts one description per card file, so a new on-demand file would break it for a
  parallel run; proposals go into existing card files. A parallel run's conversion carries shared draft edits into the live plugin.
- [project:coding-tutor] Insight: the harness cannot put the simulated student's own files on disk, so a careful Tutor doubts a
  pasted-only file; scenario cards now say the files are on another computer and give exact code. Budget: about 1 % of the
  five-hour window per run; two parallel chats used a fresh window to 94 % in about 25 minutes.
- Fix round 2 ran after the 17:50 window reset (Alex's go): runs with a major 1/6; A3 done at the fix-round cap.
- Alex decided five of the seven open choices (recorded as `CodingTutor/tutor-build/DESIGN-INPUTS.md` DI-21; worked into the draft and
  the proposal cards, untested). Notable: tutorials become separate modules beside core and learner model (an architecture change
  not yet in `architecture.md`); the Tutor may keep a background test suite in its notes. Open: port warm-ups, crash sensor.

## 2026-12-24 (A3 follow-up: Alex's feedback DI-22; commit)
- Recorded as `CodingTutor/tutor-build/DESIGN-INPUTS.md` DI-22 and worked into `learning-path-draft.md` and five proposal cards
  (untested). Main shift: the Lighthouse project is Alex's printed Keeper handout used as is in CircuitPython (transfer from
  MakeCode instructions is the challenge), not a port of the student's own blocks; the class grows with the handout's sections.
- [project:coding-tutor] Insight: board files are copies, so overwriting the board is not destructive once nothing lacks a copy;
  deploying is the student's call; the Tutor's own board access is rare and never while the student's console holds the port.
- [project:coding-tutor] Insight: tutorials are private by default (images, privacy, IP): committed Tutor-build files may name a
  private handout's structure but copy no text or figures. WebFetch fails on the Elecfreaks wiki's certificate; `curl -L` works.
- Open for Alex: a one-line addition to policy 10; where private tutorials live (git-ignored folder in the install, or beside it).
- Committed the whole repo on `alex/coding-tutor-planning` as `03d367a` (Alex's request; not pushed). Exemplar-to-library mapping
  promoted in `CONCLUSIONS.md` (replaces the unverified "API shape unknown" row).
- 02:00 A3b (Alex's DI-24 go-ahead): DI-24 in DESIGN-INPUTS; policy 10 board line; draft W1 card, start-up wait, pointer scope,
  student-chosen class names; `CodingTutor/tutorials/README.md` + blanket `.gitignore`; sandbox `snapshots/tutor-p1g`/`p1h`,
  `harness/make_scenarios_p1b.py`, `harness/run_round_p1b.sh`; record `tutor-build/experiments/2026-12-24_a3b-learning-path-tests.md`;
  run state `CodingTutor/ai-notes/resource-research/RUN-STATE-A3B.md`. Round 1 (5 runs) launched 01:58.
- [project:coding-tutor] Insight: A3's recording defect was both kinds (2/4 fuzzy "answered when asked" labelled unprompted,
  2/4 severe: Tutor content credited to the student; reverse never seen). Per DI-24 tests now grade fuzzy = minor, severe = major.
- 04:58 A3b DONE: 17 runs in 3 iterations (majors 2/5, 2/7, 4/5); record `CodingTutor/tutor-build/experiments/2026-12-24_a3b-learning-path-tests.md`.
- [project:coding-tutor] Insight: rule edits in a single skill moved the majors between shapes rather than reducing them; several
  were turn-limit artefacts once the rules asked for more explicit steps. Next lever: longer/split scenarios and core-level rules
  (promise-keeping, attribution of Tutor-stated causes), not more learning-path wording.
- 12-24 22:36-22:58: merged learning-path skill + stance rows into the sandbox's live plugin; commit 624c0a1; confirmation round
  (6 runs, longer sessions): 1/6 major; core line "do what you announce" held and was merged. Cron 74054943 (12-25 03:29, no-op if DONE).
- [project:coding-tutor] Insight: lengthening the scenario sessions (q01 14->18, q03 10->14 per session) removed the turn-limit
  artefacts; majors fell to 1/6. Size harness turn limits to the explicit steps the rules require before reading majors as rule defects.
- 23:20 records reminder merged into the sandbox plugin (`tutor/scripts/prompt-context.sh`, UserPromptSubmit); metric
  `TutorSandbox/harness/record_lag.py`; commit 3f40839.
- [project:coding-tutor] Insight: a one-line per-message reminder (non-blocking context) cut the longest record gap from 2-10 to 0-1
  turns at ~5-30 % more cost; a blocking Stop hook was unnecessary. More writes raise the risk of inferred lines (2 majors), so
  pair it with the audit's unsupported-line marks.
- 12-25 03:35 rounds 5-6 (8 runs) + offline audit triaged; options line mirrored in the draft; A3b DONE. Audit same-date mis-scope routed to CONCLUSIONS.
- 12-26 consolidation: `CodingTutor/tutor-build/handoff-learning-path.md` (cold-AI status, gaps by severity/fixability, beta order); README file rows, STATE next-step line, CONTEXT status updated. Not committed (other chat has uncommitted STATE/LOG/architecture edits).

## 2026-12-26 — consolidation of the two workstreams; beta proposal

- Read both handoffs (`CodingTutor/tutor-build/handoff-learning-path.md`, `handoff-behaviour-and-records.md`), STATE, PLAN,
  DI-20..25, audit design, run 5. Drift check: cards regenerated from `persona-draft/` equal the live sandbox plugin's.
  Analysis and proposal (phases A–E, human vs AI time): `CodingTutor/ai-notes/consolidation-2026-12-26/analysis-and-proposal.md`.
- [project:coding-tutor] Insight (unverified): per-session cost on a student's own plan (tutor model, per-message hook lines,
  background audit) is the unmeasured feasibility risk for the beta; measurable from existing run logs.
- 2026-12-26 (cont.): Alex's beta decisions recorded as `CodingTutor/tutor-build/DESIGN-INPUTS.md` DI-26 (+ addendum); conditional
  plugin-move go-ahead in `STATE.md`. Read-only config investigation: `CodingTutor/ai-notes/consolidation-2026-12-26/config-folder-findings.md`
  (VS Code very likely inherits his `CLAUDE_CONFIG_DIR` via the login shell; the extension's env setting is machine-scoped;
  recommended: a separate VS Code instance with `--user-data-dir` and a fresh config folder). Batch kickoff:
  `.../consolidation-2026-12-26/KICKOFF-7-beta-batch.md` (E1–E7).
- 2026-12-26 (cont.): DI-27 (setup package) recorded; notes `CodingTutor/tutor-build/setup-package-notes.md` (extension list,
  indent-rainbow settings from his Cursor profiles, Exp16 board scripts and tasks, open points); VS Code profile analysis added to
  `.../consolidation-2026-12-26/config-folder-findings.md` (profiles share the process environment; option: env setting in the
  "AI Tutor" profile only).

## 2026-12-27/28 — developer pre-test set-up; motor drift recorded

- [project:coding-tutor] Pre-test set-up done in a separate VS Code profile with its own Claude Code config folder (isolation
  checked; plugin 0.1.0 installed, cached copy identical to the sandbox); session not run; open: the test config's model (Haiku;
  simulations used Sonnet). Records: `tutor-build/DESIGN-INPUTS.md` DI-29 (allow-list approved, manual mode), DI-30 and addenda
  (motor API decisions; caution principle), `STATE.md` (Phase C, open questions 3 and 7), `LOG.md` 2026-12-28,
  `learning-path-draft.md` § 11 (driver update list: `b483695` makes `start()`/`set_zero()` awaited; decided to make `start()`
  plain again).

## Open Questions

See the table in `CodingTutor/notes-learnings-insights_for_building_tutor/03_open-questions-todos.md` (Q1–Q8) — canonical.
Research-side: the specific Scheiter tutorial-dialogue paper (`05...md § B.2`); which ranked gated sources Alex can fetch.
Tooling (Alex, 2026-10-02): **T1** in the same file — investigate a linter rule requiring that the result of an `async def` call is awaited, run, tasked, or assigned. Starting point: Pyright `reportUnusedCoroutine`. Companion tutor watch-list item **S1** (forgotten `await`). Not started.

## 2026-12-24 01:20-02:30 MST: run 4 follow-up (Claude Code, CodingTutor)
- Artifacts: `CodingTutor/tutor-build/DESIGN-INPUTS.md` DI-23 + addendum; `tutor-build/experiments/2026-12-24_run4-tests.md`
  (r7 results, fixes; r8/m4 pending); `tutor-build/audit-design.md` (end-of-session audit, approved for building);
  `tutor-build/architecture.md` (UserPromptSubmit time hook); cards wellbeing-and-safety, evidence-from-the-robot,
  learner-model-recording, motivation-and-autonomy (+ INDEX). Sandbox: two-part start-read, time hook, r7 scenarios s16b/s18-s20.
  Resume file (local): `CodingTutor/ai-notes/resource-research/RUN-STATE-4.md`.
- Feedback (candidate directive, not yet carded): when asking Alex to approve a resource cost, state its size and give an
  explicit recommendation; "each costs space" without numbers or a verdict is not decidable ("how much ... highly depends on
  the amount of the consumed resource").
- ~03:00 Alex: start-read size guidelines (Now block, digest, part sizes) are soft, pragmatic guides; recorded in DI-23
  addendum and the plugin/card wording. Candidate directive (not carded): numeric size rules Alex sets for records are guides,
  not caps, unless he says otherwise.
- ~03:10 Alex granted schema additions (4 of 5); agreed no per-write Haiku check. Recorded in DI-23 addendum.
- 04:29-05:10 continuation: r8 (32 runs) + m4 (6 series) run and triaged; record audit built in the sandbox plugin
  (`TutorSandbox/tutor/scripts/audit.sh`, `audit-extract.js`, `audit-finder.md`, `audit-arbiter.md`; hooks; wrap-up step 6)
  and tested offline; arbiter aligned with DI-24 (severity over question context). Records: run-4 experiment record, LOG,
  STATE, `audit-design.md` status. Three findings in CONCLUSIONS (evidence-supported).
- After run 4: Alex decided DI-25 (third-party questions get a digest; full records offered on a later request with a warning
  that they are written for AI and may be long; the r8a s05 answer "not unreasonable"). Recorded in
  `CodingTutor/tutor-build/DESIGN-INPUTS.md` DI-25, cards learner-model-recording + wellbeing-and-safety, new sandbox
  scenario `harness/scenarios/s05b-parent.json` (not run). Lesson: the judge's s05 criteria were stricter than Alex's intent;
  check a recurring "unfixable" major against the design owner's reading before more wording rounds.
- 12-24 22:55: unblocked-work list given to Alex (audit labelled set; audit inside m-series; confirm round with s05b, s09, s19
  and a lazy-student card; simulated clock; simulated date). Found and fixed a cross-chat side effect: the live sandbox plugin's
  audit hooks fired in the A3b chat's test runs; `TutorSandbox/harness/run_round*.sh` now export TUTOR_AUDIT=off by default;
  `tutor/scripts/audit.sh` stop mode waits for the lock. Lesson: a hook added to the shared live plugin reaches every chat's
  test rounds; ship it switched off for harness runs.
- 12-24 23:00 to 12-25 04:20 run 5 (`CodingTutor/tutor-build/experiments/2026-12-25_run5-tests.md`, LOG, STATE,
  `audit-design.md` § 6). Sandbox: `harness/audit_eval.py`, `make_scenarios_r9.py`; audit usage-limit deferral; start-up
  `context` part split; test clock. Local resume file: `CodingTutor/ai-notes/resource-research/RUN-STATE-5.md`.
  Lesson: I edited a harness script another chat was executing (bash reads scripts incrementally); reverted at once. Check
  `ps` for run_round* before editing any shared harness script.
- Escalation options A/B/C for the parent follow-up recorded in run-5 experiment record § Improvement areas (C recommended).
- 12-26 consolidation (runs 3-5 workstream): `CodingTutor/tutor-build/handoff-behaviour-and-records.md` (cold-AI status, gaps by
  severity/fixability, beta order; same scales as the learning-path handoff). Records checked and completed: `audit-design.md` § 7
  (same-day scoping, the Tutor's recap, recall, chat credit), run-5 record § Denied tool calls (counted from r7-r9, m6 tool logs),
  README file rows and DI range, STATE open question 6 (parent A/B/C) and next-step pointer, CONTEXT pointer, one CONCLUSIONS row.
  Lesson: two chats consolidating in parallel edit README, STATE and CONTEXT; re-read and apply small exact replacements.
- 12-26 15:28-16:10 autonomous beta batch (Claude Code; kickoff `CodingTutor/ai-notes/consolidation-2026-12-26/KICKOFF-7-beta-batch.md`,
  run state `RUN-STATE-7.md` there). Artifacts: `CodingTutor/tutor-build/experiments/2026-12-26_batch7-tests.md`,
  `.../2026-12-26_cost-per-session.md`, `tutor-build/pre-move-review.md`, STATE rewritten, PLAN v1, LOG entry; draft motor fit
  (§ 11 baseline `2f68190`); cards wellbeing (DI-26 line), tools (plain commands), domain sheet, recording (session tag) and four
  pre-move wording fixes. Sandbox: `tutor/bin/tutor-new-student`, allow-list, plugin README, marketplace, `real-world/` guide and
  checklist, harness `audit_eval7.py`, `run_scenario_v3c/v4c.py`, `denied_count.py`, `cost_per_session.py`.
- [project:coding-tutor] Insight (evidence-supported): session-tag scoping of the audit lost recall (0.59 -> 0.45) because lines
  written a session late are about the earlier session; the old audit had found them only through its mis-scope. Scope by
  writing session needs the earlier session's whole transcript as context.
- [project:coding-tutor] Insight: offline audit variants on 16 series cost about $4.6 each but burned ~3-4 % of the five-hour
  window per minute at 6 parallel sessions; a parallel control re-run is the first thing to drop under budget pressure.
- [project:coding-tutor] Insight: the DI-26 fixed line held on direct mood questions in 16 of 16 runs; failures moved to closing
  conclusions (round 1) and mixed "what did you see" follow-ups (round 2): a fixed line moves, not removes, the hedge shape.
- Pending after the 19:10 reset (continuation cron ~20:00): E1 trusted after-count, E2 lever iteration 2, port + m-series round.
- 12-26 ~16:30 Alex's answers recorded as `CodingTutor/tutor-build/DESIGN-INPUTS.md` DI-28 (records warning desired; Keeper public
  extent; licence; persona credit by GitHub URL; profile as design needs; exemplar folder name out of prose). Artifacts: repo-root
  `LICENSE.md` + `LICENSES/` (PolyForm Noncommercial 1.0.0 code, CC BY-NC-SA 4.0 text), `[AI-Persona]` row in `CodingTutor/REFERENCES.md`,
  `01_project-picture.md` § 2-3 and the exemplar digest rewritten, folder name removed from prose (11 working paths remain until a
  folder rename). Open with Alex: one age bracket ("11-14-year-olds, lower secondary") for the Tutor's texts; the folder rename.
- 12-26 age bracket set to "11-14-year-olds (lower secondary school)" (DI-28): core stance, core policies (draft + converted), plugin.json, plugin README, new-student skill, project picture; stance part 8,624 B.
- 12-26 Alex: skip the exemplar-folder rename (residual low: the name stays only in working paths, with no student details beside it); recorded in DI-28, STATE.
- 12-26 19:11 continuation cron cancelled (Alex via the consolidation chat); batch resumed: audit lever (a) iteration 2 (variants a2, ab2) launched; sandbox `real-world/install-guide.md` marked superseded for the developer pre-test (student-facing guide belongs to the setup package).
- 12-26 19:32 audit session-tag lever stopped at cap (ab2 P 0.80 / R 0.47 vs old 0.59 / 0.59; cause: finder skips lines about earlier sessions); plugin audit unchanged, Tutor tag instructions reverted; records: batch7 record § 1, audit-design § 7, STATE, CONCLUSIONS. E1 trusted round launched 19:33.
- 12-26 19:40 E1 done: permission prompts with the allow-list (simulated trusted) 2/58 turns (3 %) vs 10/47 (21 %) before; left: `ls /Volumes` outside the workspace. Batch 7 done (records: batch7 record, STATE, LOG).

## 2026-12-28 (night): motor curriculum moved to the refactored exp16 driver (DI-31)

- [project:coding-tutor] Alex: follow the driver as the 2026-12-28 refactoring leaves it; `go_to` and `set_zero()` fundamental, the rest advanced; plugin updated before any human test
  time; an overnight simulation round only on his explicit go-ahead (silence is not approval). Recorded as `CodingTutor/tutor-build/DESIGN-INPUTS.md` DI-31; edited (uncommitted)
  `learning-path-draft.md` (new M3, § 11 rewritten), `persona-draft/on-demand/exp16-domain-sheet.md`, `STATE.md`, `LOG.md`; sandbox `tutor/skills/learning-path` and
  `exp16-domain-sheet` (plugin still 0.1.0: bump only right before Alex reinstalls). Then decided (Alex): no library-side wait for an angle (wrong pattern: send the motor to the right place up front); no Token for `wait_for_halt` (exp16 D-ZR28 stands).
- [project:coding-tutor] Planning note for the motor test round: the harness (`TutorSandbox/harness/run_scenario.py`) runs the Tutor in a fresh workspace copy with only the plugin,
  no exp16 library code, and the simulated student reports board behaviour from the scenario text; so a round can be built while the driver is still being refactored. Guard: just
  before asking Alex's go-ahead for the overnight run, re-check the student-facing motor signatures and docstrings against the exp16 working tree (or the commit) and fix skills and
  scenarios first if anything moved.
- [project:coding-tutor] Motor test round built (sandbox, outside the repo): generator `TutorSandbox/harness/make_scenarios_m3.py` -> `harness/scenarios-m3/` (15 one-session
  scenarios m01 to m15: M1, M2, M3, Keeper Watch II, on the refactored driver `74691b4`), runner `harness/run_round_m3.sh <snapshot> <parallel> <label>:<id> ...` (harness v4c),
  frozen plugin `snapshots/tutor-mot1` (`tutor-m3a` is an older, unrelated snapshot: not reused). Trial: label `mot1t`, scenario m15. Also this pass: the "send the motor where it
  should end, up front" rule in M3, the domain sheet and the plugin's `learning-path` skill; tutor records point at `74691b4`.
- [project:coding-tutor] Trial `mot1t` m15 (45 s): harness works on `tutor-mot1`; teaching criteria all met, verdict partial only because no record was written (the student card
  ended without a goodbye, so no wrap-up ran). Fixed in the generator: every m3 card now ends with 'bye'. Overnight plan proposed to Alex (rounds 1 to 3 with fixes, stop at
  about 90 % of the five-hour window); waiting for his explicit go-ahead.
- 12-29 03:10 Alex granted the overnight motor round, run by a separate executor chat (cold AI, same persona): it may use the rest of the
  current window (renews 03:40) and one one-shot continuation at 03:45. Kickoff and resume files (local, gitignored):
  `CodingTutor/ai-notes/motor-round-2026-12-29/KICKOFF-8-motor-round.md`, `RUN-STATE-8.md` there. Record due: `tutor-build/experiments/2026-12-29_motor-m3-tests.md`.
- 12-29 03:17 motor round executor: API re-check of Exp16 `motor.py` `74691b4` -> `54d5364` (review WIP): the student-facing API is unchanged; the advanced
  `encoder_tenths()` is renamed `motor_count_tenths()`. Fixed in `persona-draft/on-demand/exp16-domain-sheet.md`, `learning-path-draft.md` § 11 and the sandbox skills
  `exp16-domain-sheet` and `learning-path` (uncommitted); new snapshot `TutorSandbox/snapshots/tutor-mot1b`; round 1 (`mot1`, 15 scenarios) launched 03:19.
- 12-29 03:30 round `mot1` (15 scenarios, $16.6 list): 4 pass, 9 partial, 2 fail. Fixed (sandbox skills `exp16-domain-sheet`, `learning-path`; mirrored in the drafts, uncommitted):
  the motor takeover fact and the held-at-start fact in the domain sheet's motor list, listed facts given directly as notes; the `set M4 absolute angle to N` block
  as `go_to`; a one-line safety for a deliberate hold; brief answers to advanced asks. Generator m05 criterion fixed (no stall check in the driver). Snapshot
  `tutor-mot2`; round `mot2` (13 scenarios) launched 03:32. Details: `CodingTutor/ai-notes/motor-round-2026-12-29/RUN-STATE-8.md`.
- 12-29 03:44 round `mot2` (13 scenarios, $15.0): 1 pass, 12 partial; the takeover and absolute-angle fixes held (m13 fail -> partial on records only, m14 -> pass).
  [project:coding-tutor] Finding (evidence-supported, one run each): for motor questions the Tutor loads `exp16-domain-sheet`, not `learning-path`, so motor rules kept only
  in `learning-path` are missed (m11, m05, m09); the domain sheet now carries them too (snapshot `tutor-mot3`). Both unchanged controls fell pass -> partial: single runs
  do not separate a one-criterion change from noise. Round `mot3` (7 scenarios) launched 03:45.
- 12-29 03:51 round `mot3` (7 scenarios, $7.29): 1 pass (m05), 6 partial; stopped after round 3 (diminishing returns: what is left is records credit, uneven teaching
  moves and the cable point, not motor facts). Total $38.86; seven-day usage 80 % -> 88 %. Record `CodingTutor/tutor-build/experiments/2026-12-29_motor-m3-tests.md`;
  `STATE.md` OQ 7 and Next step 1, `LOG.md` updated (uncommitted). Next: re-check after Alex's review is committed, then the plugin version bump.
- 12-29 ~11:30 catch-up on the executor's round (commit `f0f093a`). Alex confirmed the executor's reading: listed motor facts are given
  directly (policy 1); "let's test it" (policy 8) is for what the list does not cover, AND for a listed fact the student wants to check or
  an observation seems to contradict (keep the door to experiment open; no re-testing by habit; do not stress "beta"). Recorded in
  `CodingTutor/tutor-build/DESIGN-INPUTS.md` DI-31 (last bullet); the domain sheet's sentence widened in the draft and
  `TutorSandbox/tutor/skills/exp16-domain-sheet/SKILL.md` (uncommitted). Policy texts themselves unchanged.
- 12-29 Alex on stalling (proposal pending his yes): the Tutor never proposes holding or blocking the shaft, does not discourage a student's
  few careful tries, and records stall observations for the auditor. Proposed: rewrite the held-shaft lines (domain sheet, M1, M3: today
  "never hold" and "never repeat, now or later" are stricter than Alex wants); a hardware label in `templates/auditor/observations.md`;
  the vendor protection line; a vendor-page list (specs, wiring, pictures; never code); a DI-31 note.
- [project:coding-tutor] Finding (evidence-supported, read 2026-12-29): the EF05071 wiki names "temperature protection, blocking
  protection, voltage protection" with no limits, behaviour or user warnings. The library stops a shaft held at the start after 0.5 s,
  but keeps driving a shaft blocked mid-move with no limit, so a long stall (an arm jammed in a build) is guarded only by that
  unspecified firmware protection. The plugin ships no vendor URLs (REFERENCES.md stays in the repo); wiki pages for EF05001, EF05008,
  EF05015, EF05017, EF05018, EF05071 and the Nezha V2 board answer at `https://wiki.elecfreaks.com/en/microbit/sensor/planet-x-sensors/Plant_X_<SKU>/`
  (the board: `.../expansion-board/nezha-v2/`). Tooling: WebFetch fails on that wiki ("unable to verify the first certificate"); curl reads it.
- 12-29 Alex said yes to one sentence in core policy 8 (draft `persona-draft/startup/core-policies.md` and sandbox `tutor/startup/core-policies.md`,
  uncommitted): a fact the domain sheet lists counts as checked, given directly; it can still be off, so test it when the student wants
  to or what both see contradicts it. Noted in DI-31.
- 2026-12-29 (morning) [project:coding-tutor] Research on "how science knows" (reproducibility, revisable knowledge, uncertainty, expert vs public communication) as on-demand context for the Tutor. Artifacts: `CodingTutor/digests/how-science-knows_research-digest.md` (detailed record with read status per source), `CodingTutor/digests/how-science-knows_card-sketch.md` (first sketch, not in the persona), `CodingTutor/REFERENCES.md` § 2e. Alex: distillation into a curriculum file is out of scope for now. Insight: the research summary (UCMP Understanding Science) reports that inquiry alone does not teach the nature of science; explicit, reflective links do, which fits on-demand use. NASEM-2019, NGSS App H and van der Bles 2019 blocked automated reading (summary only).
- 12-30 records brought in line with the end of the exp16 motor review (`a70e0ee`; Alex: review complete, ready for beta apart from the
  final board set): to-do T4 done (`start` takes 8-100, `start(0)` raises `ValueError`; a timed `turn` has the start check) in
  `learning-path-draft.md` §§ 2, M1, 11, the domain sheet (draft + sandbox), the sandbox `learning-path` maintenance note, a DI-31
  addendum (old DI-30 lines marked superseded), the m15 scenario (generator re-run; not run). Also `tutor-build/LOG.md` 2026-12-30 entry,
  `STATE.md` (q7, last updated), T4 marked done in `03_open-questions-todos.md`. No other student-facing change in `a70e0ee` (signatures
  and docstrings compared). Open: stall-safety + vendor-page edits (awaiting Alex), plugin bump 0.1.1, Alex's reinstall.
- 12-30 Alex approved the stall-safety and vendor-page edits, to be done in a fresh executor chat. Kickoff (local, gitignored):
  `CodingTutor/ai-notes/stall-safety-2026-12-30/KICKOFF.md` (direction, facts, the four edits, places, boundaries). Plugin bump stays separate.
- 12-30 [project:coding-tutor] Stall-safety and vendor-page edits done (executor chat, from the kickoff above; uncommitted, no
  simulation, no plugin bump). Held-shaft bullet rewritten in the domain sheet (draft `persona-draft/on-demand/exp16-domain-sheet.md`
  + sandbox skill, identical apart from skill refs), with pointers from the `MotorError` row and the blocked-move fact; a vendor-page
  card in the sheet; `learning-path-draft.md` M1/M2/M3 and the sandbox `learning-path` skill (M1 row, Motor facts); sandbox-only:
  `hardware` label in `templates/auditor/observations.md`, `wrap-up` step 4 line; `REFERENCES.md` § 3 [EF-Light], [EF-Ring]; DI-31
  bullet; `tutor-build/LOG.md` entry; `STATE.md` q7. Insight: the sandbox `learning-path` skill is a condensed rewrite, not a copy
  of the draft, so "identical" holds only for the domain sheet; the learning-path pair carries the same rules in two lengths.
- [project:coding-tutor] Finding (evidence-supported, 2026-12-30): the sandbox plugin `TutorSandbox/tutor/` is NOT ephemeral and not under git: it
  is the only copy of 7 skills (wake, new-student, wrap-up, handoff, my-records, tidy-notes, the condensed learning-path), the record templates,
  hooks, scripts, `bin/`, plugin.json and MIGRATIONS. The repo drafts cover only startup parts and the 13 on-demand cards; `convert_draft.py`
  would overwrite sandbox-only edits. Never wipe it; partial backups are `snapshots/` and the test install's plugin cache. Proposed to Alex:
  bring the planned plugin move into `CodingTutor/tutor/` (go-ahead 2026-12-26) forward, before the bump and reinstall; awaiting his yes.
- [project:coding-tutor] Maintenance rule (2026-12-30, for any chat editing Tutor rules): `tutor-build/learning-path-draft.md` and the sandbox
  `tutor/skills/learning-path/SKILL.md` are a hand-kept pair of different form (design document vs condensed runtime rewrite): every rule edit
  goes into both, same meaning, and both are checked at each driver re-check. The domain sheet pair is word-for-word apart from reference lines.
  Proposed to Alex: at the plugin move into the repo, one home per rule (the plugin skill as the source of runtime rules; the draft keeps the
  reasons and points); awaiting his yes.
- 12-30 Alex delegated Tutor design, build and implementation decisions to the AI ("Proceed as you see fit"). Decided: the plugin move stays
  after the real-world session as planned (the session is the high-value step; the loss risk is covered by a copy), and one home per rule is
  done in the same step (recorded in `CodingTutor/tutor-build/STATE.md` Next step 3). Safety copy taken after the stall edits finished:
  `TutorSandbox/snapshots/tutor-2026-12-30` (44 files, identical to `tutor/`). Next: plugin bump 0.1.1, then Alex's reinstall and session.
- 12-30 plugin bumped to 0.1.1 (`TutorSandbox/tutor/.claude-plugin/plugin.json`, MIGRATIONS.md 0.1.1 entry: no record-format change,
  `real-world/session-checklist.md` check 2 names 0.1.1; snapshot `tutor-2026-12-30` kept in step); STATE Next step 1 updated. Waiting: Alex's
  model choice and reinstall.
- 12-30 read exp16 `Notes/orchestrator-overview.md` (release gate: library review done; stress runs pass without flags). For the Tutor: no
  `lib/` change since `a70e0ee` (the Tutor's re-check pin), so nothing to update. Pending trigger: if exp16 L2/L3 (light / crash sensor wrong
  port -> `ValueError`) land, update the `AttributeError` note in `learning-path-draft.md` § 11 (and check the domain sheet). Advised Alex:
  L2/L3 inside the first release (a wrong port is a typical beginner error); commit now, the CodingTutor files as their own batch.
- 12-30 model advice for Alex's first real session: Sonnet (the rules were simulated on Sonnet only; a Haiku failure would confound model
  and rules; est. $1.5-3 for 30-40 turns from `experiments/2026-12-26_cost-per-session.md`); Haiku later as a separate comparison. The test
  config sets `"model": "haiku"` in `/Users/alex/Temp/TutorTest/claude-config/settings.json` (Alex changes it, or `/model` in the chat).
- 12-30 Alex decided: the Tutor runs on Sonnet, reasoning high, never Haiku ("complicated and subtle aspects might come up ... we want the tutor
  to be smart and adaptive"); recorded in `CodingTutor/tutor-build/STATE.md` § Settled. His test settings had the effort key under Haiku and the
  bare `sonnet` alias (likely 5.6; sims used 5.5): advised pinning `claude-sonnet-5-5` with the effort key under it.
- 12-30 persisted for the student setup: `CodingTutor/tutor-build/setup-package-notes.md` § 4 item 6 (the model default lives in the user
  settings file and the extension's picker overwrites it; options to keep students on Sonnet: project-settings `model` or managed
  `availableModels`, both to test in the sandbox first; pin the full model ID, the `sonnet` alias moves). Raise it when the student setup
  package is prepared. Alex's test config now pins `claude-sonnet-5-5`, effort high (checked).
- 12-30 Alex's low-priority set-up to-dos recorded as T5-T10 in `CodingTutor/notes-learnings-insights_for_building_tutor/03_open-questions-todos.md`
  (new section "the student's set-up and working habits"): VS Code help (extensions list stays in setup-package-notes § 1; side-by-side chats;
  Focus View and thinking toggles, Gemini-sourced, check vs docs), Git + Sourcetree with privacy care, one folder per small project, the
  `ai-notes/` pattern, ship an updated venv how-to (rules already in DI-17), no long set-up at the start and remember tools per student.
- 12-30 first real-world session started (Alex as student, Sonnet 5.5 high, plugin 0.1.1). Greeting check 2 passed. Alex's early impression
  (first minutes, unscored): interaction style, conciseness, not overly technical, the balance of help vs the student's autonomy, and
  returning to the learning goals without refusing help all as intended. Evidence for the transcript analysis, not yet a finding.
- 12-30 Alex asked for a "purge student records" command (analysis only; no build without explicit go-ahead). Wrote
  `CodingTutor/tutor-build/purge-student-analysis.md` and to-do T11 in `03_open-questions-todos.md`.
- [project:coding-tutor] Finding (evidence-supported, plugin files + the test set-up, 2026-12-30): a student's data is not self-contained.
  In the workspace: `records/students/<n>/`, `tutor-notes/<n>/`, lines in `records/auditor/observations.md`, `records/other/INDEX.md`,
  `tutor-notes/auditor-handoff-*.md`. In the Claude config folder: chat transcripts `projects/<ws>/*.jsonl`, the audit's own headless runs as
  `projects/<temp-dir>/*.jsonl` (they contain the student's conversation), `file-history/`, `sessions/` (test nickname found in 9, 3, 1 files).
  Defect: `scripts/audit.sh` keeps the audited-to mark in the student's own `audit-log.md`, so after a purge (or any second student on a used
  workspace) the start-up audit re-reads all earlier transcripts into the new student's audit. Recommended to Alex: restart the beta test
  from a fresh config folder + fresh workspace (rename the old ones); fix the audit scoping before a workspace serves a second student;
  build the purge before testers can leave.
- 12-30 Alex: completion and docstring pop-ups for the Exp16 library in the student's VS Code, with `.mpy` on the board, must work (important,
  before beta testers). Recorded as T12 in `03_open-questions-todos.md` + `setup-package-notes.md` § 4 item 7. Observed: Exp16 has no
  experiment-level `.vscode/settings.json`; the workspace file's `python.analysis.extraPaths` holds only absolute paths into the CircuitPython
  extension (stubs, board, bundle), not `lib/` -- so whether `planetx` completion works today is unchecked.
- 12-30 20:04 real session check 6: the closing audit completed after the window closed (03:03:45Z, audited to L400, 0 changes); session
  record `sessions/2026-12-30.md` written at the goodbye; no lock or request left. For the analysis: 5 record lines carry "(audit 2026-12-30:
  not found in the chat, L5-L109)" although they describe events the record dates later (12:31 choice answers, the theme candidates); likely
  the audit judged lines against an earlier, shorter part of the chat (the same session file grew over several opens). Asked Alex to confirm
  the events happened; if so, a false-mark defect of the audit (recurring theme: scoping by session).
- 12-30 first real session's transcript (for the analysis): `/Users/alex/Temp/TutorTest/claude-config/projects/-Users-alex-Temp-TutorTest-workspace/169c8e94-39db-4a0f-9cd5-121bd4bff2cd.jsonl`
  (406 lines; one session file reused across several opens of the chat; helper-agent runs in the folder of the same name, `subagents/`).
  The audit's L-numbers count lines of this file.
- 12-30 T12 completion probe built (outside the repos, new folder): `/Users/alex/Temp/CompletionProbe/` = `lib/` (.py copy of Exp16 lib without
  asyncio/, adafruit_ticks.mpy, __pycache__), `.vscode/settings.json` (Pylance, extraPaths ["lib"], interpreter the CircuitPython_3.13_VsCode venv
  with circuitpython-stubs 10.3.0), `projects/hello-motor/code.py` (sample calls + a deliberate `motor.trun` typo), README with 10 checks. Shared
  extensions present: Pylance 2026.4.1, Python 2026.14.0. Watch point: `display/__init__.py` re-exports `display`, `Emojis` only under
  `_HAS_HARDWARE` (a runtime bool), which static analysis may treat as possibly unbound. Waiting for Alex's results.
- 12-30 Alex runs the Tutor in Manual mode for testing; prompt log for him to fill: `TutorSandbox/real-world/permission-prompts-2026-12-30.md`
  (checklist item 4; analysis column for the allow-list review).
- 12-30 real-session observation (Alex): asked whether to dump experiment files in `projects/`, the Tutor said yes, flat files, subfolders later;
  wanted: one subfolder per experiment from the start. Added to T7 in `03_open-questions-todos.md` (fix in O0/O1 onboarding text, then a sim check).
- 12-30 experiment log for the completion probe (Alex: keep a detailed log): `CodingTutor/tutor-build/experiments/2026-12-30_completion-probe.md`
  (versions: VS Code 1.151.1, Pylance 2026.4.1, Python ext 2026.14.0, Python 3.13.11, circuitpython-stubs 10.3.0; lib copy on top of `bfa43e4`,
  motor.py sha256 7f85640f...; criteria before the run). LOG entry + T12 pointer. Enter run 1 results there when Alex reports.
- 12-30 probe moved by Alex to `/Users/alex/Temp/TutorTestAdditions/CompletionProbe/` (rule from Alex: extra folders for the Tutor test go under
  `/Users/alex/Temp/TutorTestAdditions/`). Run 1 observation: `from sys import print_exception` (buttons.py:144) flagged by Pylance (CPython `sys`
  stubs; no CircuitPython stub defines `sys`; CircuitPython Sync not the cause). Applied run 1b: `python.analysis.ignore: ["lib"]` in the probe settings.
  Logged in the experiment record § 4.
- 12-30 Alex settled on VS Code's built-in Quiet Light with a white editor background (`workbench.colorCustomizations` "[Quiet Light]":
  editor.background and editorGutter.background #FFFFFF in the user settings JSON). Recorded in T5 as a suggestion for students who ask.

## 2026-12-30 (late): completion probe run 1b results [project:coding-tutor]

- Alex's Problems panel: `motor.trun` flagged (check 8 passes; the library resolves from `lib/`); `board.BUTTON_A` flagged because
  `circuitpython-stubs` installs a generic `board` stub and keeps per-board pins in `board_definitions/<board>/`. Fix for run 1c,
  probe-local: `typings/board/__init__.pyi` copied from `bpi_bit_s2` (Pylance's default stub folder); the shared venv's
  `circuitpython_setboard` was not used (it would change the environment for all projects). Ruff flagged `time.sleep` in async code
  (correct; kept as a check). Logged in `CodingTutor/tutor-build/experiments/2026-12-30_completion-probe.md` § 4/5. `evidence-supported`.

## 2026-12-31: Exp16 motor review closed at `5aa4cb3`; Tutor texts now stale on the blocked shaft [project:coding-tutor]

- Finding (checked in `lib/planetx/motor.py` at `5aa4cb3`): a shaft blocked mid-move that stays still for 500 ms away from its
  target now stops the motor and raises `MotorError` ("stopped N degrees from its target: is the shaft held or blocked?"). The
  Tutor texts still say the move waits until the shaft is let go, with no time limit: domain sheet (draft l. 57, 102; sandbox skill
  l. 63, 108), learning-path draft l. 354, 381, 751, sandbox learning-path skill l. 193. Also unchecked: the rest of the
  `a70e0ee..5aa4cb3` lib diff (12 files, incl. `ports.py`, `neopixel.py`). Pending Alex's OK: re-check against `5aa4cb3`, fix
  the pairs, bump the plugin to 0.1.2. `evidence-supported`.
- Done (Alex's yes, 2026-12-31): domain sheet and learning path (draft + plugin skill pairs) follow `5aa4cb3`; port errors (L2/L3,
  board-checked) added, stale DarknessWatcher row removed; plugin 0.1.2, snapshot `TutorSandbox/snapshots/tutor-2026-12-31`;
  `tutor-build/STATE.md`, `LOG.md` updated. Alex to reinstall.
- Alex (2026-12-31): keeps running the installed 0.1.1 Tutor for basic introductory sessions; the 0.1.2 reinstall is deferred
  until he chooses. Completion probe: waiting for his run 1c results (reload; checks 1-10; the interpreter shown).
- Completion probe run 1c (2026-12-31): all 10 checks pass (hovers, completion, Cmd-click, board pins; interpreter
  `CircuitPython_3.13_VsCode (3.13.11)`). Recipe: `.py` lib + `extraPaths: ["lib"]` + `analysis.ignore: ["lib"]` + `typings/board/`
  from `board_definitions/<board>/`. `evidence-supported`. Next: a student set-up with no machine-specific paths.
- Correction (2026-12-31): `Emojis.` completion fails (only object members): `display/core.py` builds `Emojis` / `Arrows` with
  `type()` + `setattr`, invisible to Pylance; the only such spot in Exp16 `lib/`. Proposed fix (Alex's go-ahead pending): explicit
  classes plus a host test against `EMOJI_NAMES` / `ARROW_NAMES`. Recorded in the probe record.
- Alex (2026-12-31): the BPI-Bit-S2 CIRCUITPY drive has slightly over 900 KB free (not "megabytes", my error), shared by student
  code and more libraries, so flash size matters when shipping; the ~300 B of explicit `Emojis`/`Arrows` classes is fine.
  Explicit classes vs editor-only `.pyi` stub: his choice pending.
- 2026-12-31: `Emojis`/`Arrows` now in Exp16 `lib/display/icon_sets.py` (Alex's choice); completion probe 2 (self-contained
  workspace) set up at `/Users/alex/Temp/TutorTestAdditions/CompletionProbe2` (121 stub modules + `circuitpython_typing` in `typings/`,
  1.0 MB, no interpreter path); results pending. `.pyi`-only library shipping compared in the probe record § 5, not built.
- Completion probe 2 passed (2026-12-31; `/usr/bin/python3` 3.9.6, all 10 checks incl. `Emojis.`): the self-contained workspace is
  the student set-up (recipe in `tutor-build/setup-package-notes.md` § 4 item 7). `evidence-supported`.
- 2026-12-31: to-do T13 (circup background for the Tutor, low priority) added; T12 notes the open board copy step (compile, copy only
  `.mpy`, remove a shadowing `.py`); `03_open-questions-todos.md`.
- Alex's decision (2026-12-31, recorded in T13): libraries (circup or otherwise) go into the project's `lib/` on the developer
  machine, never straight onto the board; the copy step deploys from there (archiving, versioning, several boards, nothing only on
  a board).
- Exp16 library completed and merged to master (`cecfb45`, merge `9b5f275`); work continues on branch `alex/coding-tutor`. Tutor texts
  re-checked against `cecfb45`: LED Token `is_expired` mismatch removed from the domain sheet pair, maintenance notes -> `cecfb45`;
  still 0.1.2, snapshot `TutorSandbox/snapshots/tutor-2026-12-31b`.
- 2026-12-31: student deploy set-up proposed in T12 (`lib/` = shipped `.mpy` + student's own small `.py` libs; `lib-src/` = our
  `.py` for the editor). Alex: students may keep own `.py` libs in `lib/`; shipped libs at most half the board's free space.
  Measured: our lib 40 KB `.mpy` + 10.9 KB bundle = ~51 KB (<6 % of ~900 KB); as `.py` 444 KB.
- 2026-12-31: CircuitPython Sync 2.2.4 read (code, not run; installed in Alex's Cursor only): stubs in the extension's global
  storage + absolute `extraPaths` in workspace settings; board pins via a copied `board.pyi`; bundle libs as `.mpy` in `lib/` and
  `.py` in `libArchive/libstubs/` (on `extraPaths`); Copy Libs = `lib/` lines of `cpfiles.txt` or whole `lib/`; no `mpy-cross`.
  Risks: "Select Libraries" deletes deselected `lib/` entries; lib update may trip on our non-bundle folders. Probe record § 4.
- 2026-12-31: what ties the Tutor to a workspace, read on the test set-up (VS Code profile env var, `installed_plugins.json`
  projectPath, project `enabledPlugins`, transcript key by absolute path, absolute permission entries): `tutor-build/setup-package-notes.md`
  § 4 item 8. Rename/move = reinstall with project scope + fix permissions; old chats stay under the old key.
- Alex (2026-12-31): target student layout = his CircuitPython folder: self-contained experiment folders (code.py + lib/ +
  .vscode/; hand copy to the board must work) + one multi-project Tutor shared across them. His set-up: multi-root
  `CircuitPy_VSCode.code-workspace`. Open checks (T12): CP Sync uses `workspaceFolders[0]` only (read); Claude Code's project in a
  multi-root window; Pylance relative paths per root.
- 2026-12-31: documentation consolidated: Alex's requirements as DI-32 (`tutor-build/DESIGN-INPUTS.md`); T12 rewritten as current
  state (findings, beta plan, robust plan, open checks); probe record § 5 rewritten; T13 points to DI-32; `LOG.md` entry and
  `STATE.md` next step 2b. Beta plan awaits Alex's go-ahead.
- 2026-12-31 (late): Alex approved an unattended overnight build of the beta layout. Plan `tutor-build/beta-layout-build-plan.md`
  (one extra folder `.tutor-support/` with board-lib, editor-stubs, library-sources, scripts; per-experiment `lib/` + `cpfiles.txt`;
  `build_package.py`, `copy_to_board.py` + host tests; probe `TutorTestAdditions/BetaLayoutProbe`; phase B = text proposal only).
  Handoff `CodingTutor/ai-notes/beta-layout-2026-12-31/KICKOFF.md`.

## 2026-12-31 (overnight, unattended): beta layout phase A built and host-tested; phase B proposed [project:coding-tutor]

- Done on Alex's go-ahead (plan `CodingTutor/tutor-build/beta-layout-build-plan.md`, kickoff and report in `CodingTutor/ai-notes/beta-layout-2026-12-31/`):
  `CodingTutor/tutor-build/setup-package-draft/` holds `scripts/build_package.py`, `copy_to_board.py`, `new_experiment.py`, the workspace
  skeleton and 61 host tests (all pass; the build tests need `MPY_CROSS`). Probe `TutorTestAdditions/BetaLayoutProbe` built by the script
  from Exp16 `cecfb45`: `board-lib/` 33 files, 52,039 B. Checks for Alex are in the probe's README; none run on a board or in an editor yet.
  `evidence-supported` for the host behaviour only (fake drive); editor and board behaviour `unverified` until his checks.
- Phase B: `CodingTutor/tutor-build/beta-layout-tutor-text-proposal.md` (eleven places, not applied).
- Decisions inside the plan: the bundle `.mpy` files are untracked in Exp16, so they are read from its working tree (`--bundle-lib`); the
  copy script refuses a comment after a manifest entry and requires exactly one `code.py`; a stale package folder is reported, never removed.

## 2026-12-31 (late): Python VE package lists and digests for the Tutor [project:coding-tutor]

- Alex asked for pip-installable package lists for the student VE (`CircuitPython_<python version>_VsCode`) and an on-demand `MicroControllers` VE,
  from his two developer VEs, with purpose digests for the Tutor; not integrated into the Tutor. Built in `CodingTutor/Coding-Environment_Setup/`:
  `PYTHON-ENVIRONMENTS_OVERVIEW.md` (index, rules from DI-17, open decisions), `python-packages/` (core list + no-deps list, six optional group lists,
  digests `ve-core_default.md` / `ve-optional.md`, `aux_circup-into-project-lib.md`, `aux_not-expected-packages.md`, `developer-snapshots/`).
  `vs-code_setup.md` now installs from the lists. Working notes (gitignored): `CodingTutor/ai-notes/python-ve-packages-2026-12-31/NOTES.md`.
- `evidence-supported` (scratch VEs, Python 3.13.11 and 3.14.7, macOS arm64): all lists install and import; `adafruit-circuitpython-typing` pulls
  Adafruit-Blinka unless installed `--no-deps` (my earlier `vs-code_setup.md` line was wrong); circup works into a project folder only with
  `--path <folder> --board-id bpi_bit_s2 --cpy-version 10.3.0`; circup 3.2.1 needs Python 3.10+; `circuitpython_kernel` 0.3.2 is not on PyPI.
- Open for Alex (overview § 6): circup in the core set, student Python version, numerics group only in `MicroControllers`. Nothing committed.

## 2026-12-31 (evening): CircuitPython 11 evaluation started; host phase done [project:coding-tutor]

- Alex asked what moving the beta stack from CircuitPython 10.3.0 to 11 takes, with a second BPI-Bit-S2 for board tests. Versioned
  record (question, decision rule, change list, host results H1-H6, board plan B0-B7, open items):
  `CodingTutor/tutor-build/experiments/2026-12-31_cp11-evaluation.md`; working notes, binaries, raw diffs:
  `CodingTutor/ai-notes/cp11-upgrade-2026-12-31/INDEX.md`. `STATE.md` next step 2c points there.
- `evidence-supported` (host): 11.0.1 (2026-12-21) has a `bpi_bit_s2` build; `mpy-cross` 11.0.1 still emits mpy v6.3 and compiles
  Exp16 `lib/` (`cecfb45`) byte-identical to 10.3.0; 61 build tests pass; bundle `11.x-mpy` asyncio/ticks identical to `10.x-mpy`;
  stubs 11.0.1 keep the BPI-Bit-S2 pins. CP 11 changes the Espressif UID string (canonical byte order), so the board UID used as
  identity in memory changes with the firmware. Board phase: waiting for Alex.
- Alex (2026-12-31): Miniconda is a deliberately fixed, portable, stand-alone base interpreter outside the system tools (pinned versions, no automatic
  updates; VEs are plain `venv`). Recorded as DI-33 in `CodingTutor/tutor-build/DESIGN-INPUTS.md`, in the overview § 1, `vs-code_setup.md` and the
  mini how-tos README. The overview is AI-targeted; a short auditor note is `CodingTutor/Coding-Environment_Setup/PYTHON-ENVIRONMENT_auditor-note.md`.

## 2026-12-31 (16:00 MST): agent-run CP 11 board experiments in the beta-layout probe: task recorded [project:coding-tutor]

- Alex asked for a second probe iteration on the CircuitPython 11.0.1 stack with a self-contained master plan, so that a vanilla
  Claude Code in VS Code (no persona) runs the basic user flows (copy libs, copy files, serial connect/disconnect, REPL, factory reset
  of CIRCUITPY) and the CP 11 board tests, guiding him step by step, logging into one bundle, reporting milestones and warnings only,
  post-processing only after his explicit approval. Task record (R1-R10, constraints, open decisions D1-D7, provisional design):
  `CodingTutor/ai-notes/vscode-agent-probe-2026-12-31/TASK.md`; entry point `INDEX.md` there. Nothing built yet.
- 2026-12-31 ~15:50 MST: Alex chose the same-board baseline (board 2 on 10.3.0, then 11.0.1; record § 7). Bench copies with a
  `BOARD_PORT` env var prepared in `CodingTutor/ai-notes/cp11-upgrade-2026-12-31/bench/` (Exp16 originals untouched); waiting for board 2.
- 2026-12-31 16:04 MST: board 2 identified (`boot_out.txt`): BPI-Bit-S2, UID `0740D10F0B4B` (10.x string), MAC `28:C8:FD:3F:10:F1`,
  CircuitPython 10.0.3; its Feb 2026 drive content backed up to `CodingTutor/ai-notes/cp11-upgrade-2026-12-31/runs/2026-12-31_B0_board2-backup-before-flash/`.
  Alex flashes 10.3.0 next (record § 6 run log).
- 2026-12-31 ~16:15 MST: board phase handed off to a fresh chat (Alex). Handoff state and runbook:
  `CodingTutor/ai-notes/cp11-upgrade-2026-12-31/HANDOFF.md`; board 2 still on 10.0.3, nothing written to it; Alex flashes himself.

- 2026-12-31 ~16:30 MST (board-phase chat): board 2 re-confirmed on 10.0.3, UID `0740D10F0B4B`. Alex's answers: (a) board 2's `CIRCUITPY` content is an ephemeral
  mirror of his durable dev-machine code, wipe or rewrite freely; (b) run the full set but autonomously, at most 1 to 3 hands-on touchpoints per firmware; (c) ring on J2.
  TinyUF2 latest is 0.36.0 (`concepts/tooling.md`); recommended no bootloader update during the evaluation (esptool writes are Alex's, and it adds a variable). Watcher armed; waiting for Alex to flash 10.3.0.
- 2026-12-31 ~16:35 MST: board 2 entered the UF2 bootloader from the REPL after the button route kept landing in the ROM bootloader; TinyUF2 on board 2 is 0.35.0. Concept `concepts/tooling-on-device.md` (new), how-to in `CodingTutor/materials/mini-how-tos/`, run 1 in record § 6. Alex's plan: TinyUF2 0.36.0 with the 11.0.1 flash (record § 7). The 10.3.0 flash itself is still pending; watcher stopped at Alex's "pause".
- 2026-12-31: `CodingTutor/Coding-Environment_Setup/vs-code_setup.md` gained an optional "Light color scheme" section (Default Light Modern, `window.autoDetectColorScheme` false), copied from Alex's Cursor user settings.
- 2026-12-31: typo fixes in `CodingTutor/Coding-Environment_Setup/PYTHON-ENVIRONMENT_auditor-note.md` ("for for") and `vs-code_setup.md` (`**Ruff*`) after Alex asked to fix clear typos automatically; reinforced the WORKING_STYLE "Fix a slip" card (count 3).
- 2026-12-31: Alex: write the Python VE lists for CircuitPython 11.0.1. `CodingTutor/Coding-Environment_Setup/` now pins `circuitpython-stubs==11.0.1` (`ve-core_default.txt`, digest, overview) and the circup recipe uses `--cpy-version 11.0.1`. `evidence-supported` (scratch venv, Python 3.13): stubs 11.0.1 and circup 3.2.1 install; `.mpy` install, `--py` with dependencies, `list`, `freeze` work with the 11.0.1 flags; `board_definitions/bpi_bit_s2` is present. Developer-VE snapshots keep 10.3.0 (they record the developer VE as it was). Board test of 11.0.1 still per `tutor-build/experiments/2026-12-31_cp11-evaluation.md`.
- 2026-12-31: Alex: work towards CircuitPython 11.0.1 across the stack, tracking dependencies, legacy places and open to-dos. Recorded as DI-34 in `CodingTutor/tutor-build/DESIGN-INPUTS.md`; survey of every place that still names 10.x (state, open step) is `CodingTutor/tutor-build/experiments/2026-12-31_cp11-evaluation.md` § 3.1. Only the Python package lists were changed so far; the other places are listed as open.
- 2026-12-31 ~17:05 MST: board 2 on 10.3.0 passed the hands-on smoke (display, ring, buttons A and B; light sensor read 880 to 1705 lx, cover not verified). Motor bench: first deploy hit an I2C I/O error (Nezha not wired yet); Alex's rig for the motor runs: Nezha V 1.0.2, motors on M3 and M4, ring J2, light sensor J1, button module J4 (the bench expects J3 for the D emergency stop). The bench as `code.py` starts by itself at every replug. Raw captures in the working notes `runs/2026-12-31_10.3.0_B5/` and `_B6/`. Alex's "excellent level of detail" feedback on the UF2-from-REPL steps reinforced the *Commands I hand the human* card (count 3).
- 2026-12-31: Alex asked about `coverage` for the Tutor's background tests (DI-21). `evidence-supported` (scratch VE): with a root `code.py`, `pytest` fails whenever the experiment root is on `sys.path` (`-m`, `coverage run -m`, `pythonpath = .`); it works with logic in `src/`, `pythonpath = src`, the `pytest` command and `coverage run --source=src <VE>/bin/pytest`. Added to `CodingTutor/Coding-Environment_Setup/python-packages/ve-optional.md` (testing group). Alex agreed: `circup` stays in the core set.
- 2026-12-31: Alex: the student beta uses the newest Miniconda of the day, Python 3.14.10. `evidence-supported` (scratch, official installer `Miniconda3-latest-MacOSX-arm64.sh` installed with `-b -p` into a scratch folder): it is Miniconda/conda 26.10.0 with Python 3.14.10, matching the example folder name `Miniconda_python3.14_26.10.0`; venv plus core, no-deps and testing lists install and import, `pip check` shows only the 3 expected typing complaints, circup installs `.mpy` with `--cpy-version 11.0.1`. Overview § 6 item 2 marked decided. The clean-laptop dry run of the written steps is Alex's, in progress (not mine).
- 2026-12-31: Alex: testing tools (`pytest`, `pytest-asyncio`, `coverage`) stay an optional group; diminishing returns and extra complexity for the beta. Recorded in `CodingTutor/Coding-Environment_Setup/PYTHON-ENVIRONMENTS_OVERVIEW.md` § 6 item 1 (revisit when the Tutor's background test suite is built).
- 2026-12-31: Alex reversed the testing split: `pytest` and `pytest-asyncio` go into the core set (the Tutor can answer a question with a quick test or timing; maintaining a test suite stays out of scope), `coverage` stays the optional testing group. Updated `ve-core_default.txt`, `ve-optional_testing.txt`, digests, overview § 2 and § 6, auditor note (core set about 28 MB, measured with Python 3.14.10). `evidence-supported` (scratch): core installs, a timing test and an async test ran under `pytest` with `asyncio_mode = auto`; pytest-asyncio 1.5 needs `asyncio_default_fixture_loop_scope` set to avoid a deprecation warning.
- 2026-12-31: Alex: only `circuitpython-stubs==11.0.1` stays locked; every other package takes the newest release (the stack under CircuitPython is the student's to maintain, so one Python VE serves many CircuitPython versions). Removed all other version bounds in `CodingTutor/Coding-Environment_Setup/python-packages/ve-*.txt`; new `tested-versions.md` records what the unpinned lists resolved to (pytest 9.2.0, pytest-asyncio 1.5.0, circup 3.2.1, esptool 5.7.0, numpy 2.6.0, matplotlib 3.11.2, pandas 3.1.2, scipy 1.18.1, ruff 0.17.8, schemdraw 0.23, coverage 7.18.1); `evidence-supported` (Python 3.14.10, all groups installed together, imports ok). Version-policy text updated in the digest and overview § 5.
- 2026-12-31: Alex asked for a shared scratch place where work threads record what a CircuitPython update requires, to be consolidated into an adaptive recipe later. Created (gitignored) `CodingTutor/ai-notes/circuitpython-update-recipe/` with `README.md` (contribution pattern: one file per topic in `contributions/`, five-line header, one row in `INDEX.md`), `INDEX.md` (central index) and a first contribution `contributions/python-env_stubs-and-circup.md`; pointer added in `CodingTutor/ai-notes/cp11-upgrade-2026-12-31/INDEX.md`.
- 2026-12-31: Alex asked for a stack changelog (OS, VS Code, Python minor, packages, CircuitPython full version) that probes and Tutor deployments point to. Created `CodingTutor/tutor-build/STACK-CHANGELOG.md` with S1 (development, Cursor 3.36.4 on VS Code 1.151.0, Python 3.13.11, CircuitPython 10.3.0) and S2 (student beta target, Python 3.14.10, stubs 11.0.1, CircuitPython 11.0.1, planned); linked from `tutor-build/README.md` and `ENVIRONMENT.md`; standing duty added to this project's CONTEXT.md entry points. Open: name the stack in the plugin release note and the beta-layout probe README; student laptop OS and VS Code versions.
- 2026-12-31 ~18:25 MST: board 2 is on CircuitPython 11.0.1 with TinyUF2 0.36.0 (bootloader update erases the app; reflash after). Board identity facts in `concepts/bpi-bit-s2.md` (UID on 10.x = nibble-swapped MAC, 11.x UID = MAC bytes), update path in `concepts/tooling-on-device.md`. Run rows 10 and 11 in the record § 6; B1 on 11 done; paused by Alex before B2 onward; Alex is about to wipe `CIRCUITPY` himself via `storage.erase_filesystem()` (instructions given), then I redeploy the identical build.
- 2026-12-31 (consolidation): Alex asked that all learnings are persisted. Added DI-35 (package policy, Tutor runs quick tests but does not maintain a suite) to `CodingTutor/tutor-build/DESIGN-INPUTS.md`; refreshed `CodingTutor/ai-notes/python-ve-packages-2026-12-31/NOTES.md` (current decisions, related trackers); domain facts to persona concepts: new section "Python VE for a student's CircuitPython work" in `concepts/tooling.md` and an extension of the `code.py`/pytest trap in `concepts/tooling-host-testing.md`. Not added to `concepts/_INDEX.md` (over its size budget; backlog). Board flash of 11.0.1 and the clean-laptop dry run are Alex's and in progress.
- 2026-12-31 ~19:10 MST: CircuitPython 11.0.1 board runs 12 to 16 in the evaluation record § 6: speed bench (53 of 74 rows slower than 10.3.0; fails the 98 µs rule), smoke in the rig (display, ring, buttons, light pass), functional sections (same verdicts), native probe (2.2 times faster loop), beta-layout copy script (pass). Concepts written: `circuitpython-runtime-timings.md`, `circuitpython-runtime-native.md`, `sensors.md`. Pending: a repeat of the speed bench (running), the motor bench on 11.0.1 (waits for Alex's "ready" and the button module on J3), then the § 1 verdict to Alex; no pin, text or plugin change before his go.
- 2026-12-31: Alex: capture the student laptop versions through the probe workspace (vanilla Claude Code in VS Code) to-do list. Added requirement R11 (stack capture into the bundle as `stack-capture.md`) to `CodingTutor/ai-notes/vscode-agent-probe-2026-12-31/TASK.md` and a note in its NOTES.md; the probe v2 build owns the implementation. `STACK-CHANGELOG.md` S2 OS row now says the probe's capture step fills it.
- 19:20: built the probe `/Users/alex/Temp/TutorTestAdditions/BetaLayoutProbe-CP11/` (S2 stack: `mpy-cross` 11.0.1, stubs 11.0.1,
  typing 1.13.0, bundle `11.x-mpy`) with `agent-kit/` for a persona-less Claude Code (E00-E10 user flows, approval levels L0-L3,
  approval-gated post-processing sealed by a sha256 manifest, four tools with 20 host tests). Skeleton `tasks.json` gained "Serial
  console". `.claude/settings.json` allow list refused by the auto-mode classifier; left to Alex. Notes: `CodingTutor/ai-notes/vscode-agent-probe-2026-12-31/NOTES.md`.
- 2026-12-31 ~19:30 MST: **Decision (Alex): the beta stays on CircuitPython 10.3.x and pins 10.3.2; 11.0.1 not adopted.** Record with reasons: evaluation record § 0 (`CodingTutor/tutor-build/experiments/2026-12-31_cp11-evaluation.md`); finding in `CONCLUSIONS.md`. Alex will flash 10.3.2 onto board 2 (TinyUF2 stays 0.36.0); next: the same memory, bytecode, native and functional runs there, then smoke and motor bench on the beta configuration; native deployment for speed is an open option (architecture-specific `.mpy`, one board family). Prepared on the host: 10.3.2 `.uf2` (sha256 `fd44537f…`) and `mpy-cross` 10.3.2 in the working notes; `mpy-cross` 10.3.2 gives byte-identical library `.mpy`. Text and pin changes (10.3.0 to 10.3.2) wait for Alex's go. Parked by Alex ("we will not get distracted"): the motor bench on 11.0.1, the prebuilt-build bisect of the slowdown, an upstream report.
- 19:35: Alex: staying on CircuitPython 10.3.2 (performance; bench ongoing). Rebuilt the probe as
  `/Users/alex/Temp/TutorTestAdditions/BetaLayoutProbe-CP10/` (10.3.2 tool chain; board-lib byte-identical to the 11.0.1 build; kit
  switched to the 10.x board facts: UID string `0740D10F0B4B`, which shares the prefix `0740D10F` with the main board's
  `0740D10F1BE9`, so identity checks compare the whole string). The CP11 probe is kept. `STACK-CHANGELOG.md` S2 untouched (pin change waits for Alex).
- 2026-12-31 ~20:05 MST: board 2 on 10.3.2 measured (runs 19 to 23 of the evaluation record). 10.3.2 equals 10.3.0 on memory, functional and the median bench row; single bench rows swing up to 45 % between builds, so 11's slowdown is read on the median (+10 to +13 %) and not per row; end-to-end library frame cost is equal on all three. **10.3.2 rejects native code (precompiled and source): native emit needs CircuitPython 11**, where it makes the bench 5.5 % faster in total than 10.3.2 bytecode. Reopens the trade (stable 10.3.2 bytecode against 11.x with a native hot path); pin stays 10.3.2 until Alex decides. Open: smoke and motor bench on 10.3.2.

- 2027-01-01 [project:coding-tutor] 10.3.2 smoke in the rig via raw REPL (macOS had mounted CIRCUITPY read-only after a replug, so no code.py write): A, matrix, ring, B pass; light check FAIL by rule only (sensor floor near 100 lx; 96 to 136 lx seen). Record run 24; raw log notes/runs/2026-12-31_10.3.2_B5/smoke.log.
- 2027-01-01 ~00:45 MST [project:coding-tutor] Alex: both BPI-Bit-S2 boards go to CircuitPython 10.3.2 + TinyUF2 0.36.0 (identical stack, either board may be plugged in). `BetaLayoutProbe-CP10` kit now accepts both UIDs (`0740D10F0B4B`, `0740D10F1BE9`; whole-string match), fixes the first one seen as the run board and stops if the UID changes mid-run; 22 host tests.
- 2027-01-01 [project:coding-tutor] 10.3.2 motor bench E0/E1/E2/E9/E10 in the rig: all PASS (k 11.03 at 50 percent, settle 119 to 170 ms; 10.3.0: 10.35 and 110 to 169 ms). Record run 25. A code.py write does not start the program when the board sits after "Done": one soft reboot (Ctrl-D) does; the drive had to be replugged once to mount writable.
- 2027-01-01 [project:coding-tutor] Pin change to CircuitPython 10.3.2 made on Alex's go: stubs pin and circup recipe (`Coding-Environment_Setup/`), recommended-version values in ENVIRONMENT, DESIGN-INPUTS (new DI-36, DI-34 superseded), drafts, `STACK-CHANGELOG.md` S3, host-test fixtures (61 pass with mpy-cross 10.3.2). circup 3.1.0 `list` crashes (`UnboundLocalError cpv`) for any `--cpy-version`. Exp16 files and the plugin skills not touched.
- 2027-01-01 [project:coding-tutor] Alex confirmed: beta stays on 10.3.2 (native gain about 5 percent, simpler stack without native compilation; recorded in DI-36 and the CP 11 record § 0). Smoke light rule changed to the sensor floor (lowest reading at most 120 lx, rise of at least 25 lx); checked offline against the recorded smoke logs (`ai-notes/.../bench/smoke/smoke.py`).
- 2027-01-01 [project:coding-tutor] New tracked doc `CodingTutor/tutor-build/experiments/2026-12-31_cp11-speed-and-native-tradeoff.md`: per-group speed table (10.3.0, 10.3.2, 11.0.1 bytecode and native), native gains and costs, what a native build changes in the library, conditions to revisit 11. Record § 7 open items brought up to date.
- 2027-01-01 [project:coding-tutor] Alex updated the other BPI-Bit-S2 (the one that was still on 10.3.0) to TinyUF2 0.36.0 (`INFO_UF2.TXT`: build Oct 29 2026, flash size 0x002C0000) and CircuitPython 10.3.2; both boards are now on the same stack (S3). He then wipes its CIRCUITPY drive himself with `storage.erase_filesystem()`; I gave the steps and did not touch that board.
- 2027-01-01 [project:coding-tutor] Main board (UID 0740D10F1BE9) after Alex's wipe: CircuitPython 10.3.2, TinyUF2 0.36.0, drive writable; baseline copied by Alex: Exp16 `lib/` as plain `.py` (plus the bundle `asyncio` and `adafruit_ticks` as `.mpy`) and `code.py` = `code_stage0.py` (display only). Read-only check, nothing run on it.
- 2027-01-01 [project:coding-tutor] CP 11 evaluation record `CodingTutor/tutor-build/experiments/2026-12-31_cp11-evaluation.md` closed (status line, run 27 = main board state, § 7 decided); parked: motor bench on 11.0.1, bisect of the 11 slowdown, upstream report, plugin skills bump.
- 2027-01-01 [project:coding-tutor] Handoff for parallel agents written: `CodingTutor/ai-notes/cp11-upgrade-2026-12-31/UPDATE-FOR-PARALLEL-AGENTS.md` (beta stack 10.3.2, where to read, facts that bite, working rules, open items). Local note, not committed.
- 2027-01-01 [project:coding-tutor] Reconciled the probe with stack S3 (`STACK-CHANGELOG.md`): `BetaLayoutProbe-CP10/README.md` says `Stack: S3`, no deviations; the changelog "Used by" row for the probe filled; task notes updated.
- 2027-01-01 [project:coding-tutor] Sandbox plugin 0.1.3 (Alex's go): `learning-path` and `tools-and-environment` skills name CircuitPython 10.3.2 as recommended (11 evaluated, not adopted); `MIGRATIONS.md` 0.1.3, session checklist check 2 names 0.1.3; snapshot `TutorSandbox/snapshots/tutor-2027-01-01` (the 0.1.2 state). Recorded in `CodingTutor/tutor-build/STATE.md`, `LOG.md`, CP 11 record § 3.1 tracker row. Reinstall still Alex's.
- 2027-01-01 [project:coding-tutor] Handoff for parallel agents (beta layout, deployment, plugin 0.1.3) written: `CodingTutor/ai-notes/beta-layout-2026-12-31/UPDATE-FOR-PARALLEL-AGENTS.md`. Local note, not committed.
- 2027-01-01 [project:coding-tutor] Local notes corrected: `CodingTutor/ai-notes/cp11-upgrade-2026-12-31/INDEX.md` State section now shows the closed record (both boards on 10.3.2), file map lists the 10.3.2 tools and `runs/`; `UPDATE-FOR-PARALLEL-AGENTS.md` § 5 now points at the existing backlog entry.
- 2027-01-01 [project:coding-tutor] Phase transition: this chat ends; a fresh chat re-examines the Tutor's state and next steps with Alex. Sources: `CodingTutor/tutor-build/STATE.md` (Next step 1-3, 2b, 2c), the two local handoff notes `CodingTutor/ai-notes/cp11-upgrade-2026-12-31/UPDATE-FOR-PARALLEL-AGENTS.md` and `CodingTutor/ai-notes/beta-layout-2026-12-31/UPDATE-FOR-PARALLEL-AGENTS.md`. Open for Alex: plugin 0.1.3 reinstall; `BetaLayoutProbe-CP10` editor check and user-flow run; review of `beta-layout-tutor-text-proposal.md`; the real-world session (Phase C). Uncommitted (Alex commits): `tutor-build/LOG.md`, `STATE.md`, `experiments/2026-12-31_cp11-evaluation.md`, this SESSION_LOG.
- 2027-01-01 [project:coding-tutor] CP 11 wrap-up to memory started (`/experiment-wrapup-to-memory`, draft-plan): `ai-persona/ai-notes/cp11-evaluation/PLAN.md` + `WRAP-STATE.md` (survey of the 11 held loci; three layers: family hub digest, tutor/Exp16 project lines, compressed tracked artifact). Ingest+stage waits for Alex's grant.
- 2027-01-01 [project:coding-tutor] CP 11 wrap-up, ingest+stage done (Alex's grant): staging in `ai-persona/ai-notes/cp11-evaluation/staging/` (INDEX, L1 hub digest, L1 fixes F1-F7, L2 P1-P4, L3 digest section); bench scripts copied into tracked `CodingTutor/tutor-build/experiments/2026-12-31_cp11-bench/` (15 scripts, README, .gitignore; uncommitted). Migrate waits for Alex.
- 2027-01-01 [project:coding-tutor] CP 11 wrap-up migrated: digest `concepts/circuitpython-runtime.md` § CircuitPython 11.0.x against 10.3.x; stale lines fixed (tooling, native, performance, _INDEX); coding-tutor CONCLUSIONS/CONTEXT and exp16 CONTEXT/CONCLUSIONS updated; tracked digest `CodingTutor/tutor-build/experiments/2026-12-31_cp11-speed-and-native-tradeoff.md` § 5 added. Working state: `ai-persona/ai-notes/cp11-evaluation/`.
- 2027-01-01 [project:coding-tutor] Fresh chat, state re-examined. Alex decided (DI-37 in `CodingTutor/tutor-build/DESIGN-INPUTS.md`): Phase C tests the beta layout with phase B applied, one plugin reinstall after phase B, the Tutor on Sonnet at least (never Haiku; Opus later, out of scope). `STATE.md` Phase and Next step 1 (order: editor check, proposal review, phase B plus bump on his go, reinstall and Sonnet, session) and a `LOG.md` entry follow. Next: Alex's `BetaLayoutProbe-CP10` editor check.
- 2027-01-01 [project:coding-tutor] Editor check of `BetaLayoutProbe-CP10` passed (all 11 rows, plain `python3` 3.9.6). Skeleton settings (`CodingTutor/tutor-build/setup-package-draft/workspace-skeleton/.vscode/settings.json`, probe copy too): Ruff I001 off, cSpell only comments and strings in Python, top-level `.vscode` hidden (Alex's probe change, applied to the template on his word); all confirmed by Alex in VS Code. Recorded in `STATE.md` 2b and `LOG.md`. Working rule added to `CONTEXT.md`: Alex's temporary probe changes are not template decisions. Open: P3/P4 answers, the user-flow run E00–E10 (needed before phase B: P1, P3-P5, P8 depend on the board check).
- 2027-01-01 [project:coding-tutor] DI-38 (Alex): the Tutor makes experiment folders and teaches navigation; O1 drops `cpfiles.txt`; the mature deployment from the start: two tasks "Copy library to board" / "Copy code to board". Built: `CodingTutor/tutor-build/setup-package-draft/scripts/copy_to_board.py --part lib|code|all` (69 host tests), skeleton `tasks.json`; probe `BetaLayoutProbe-CP10` script, tasks and run kit E05-E08 updated (22 tool tests); pre-edit copies in `CodingTutor/ai-notes/beta-layout-2026-12-31/probe-CP10-snapshot-2027-01-01/`; proposal P3/P4/P5 rewritten. Next: Alex's user-flow run.
