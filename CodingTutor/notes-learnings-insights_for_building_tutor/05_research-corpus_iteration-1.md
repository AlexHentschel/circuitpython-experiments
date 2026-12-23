# Research corpus — iteration 1 (2026-07-15)

Purpose: the catalog produced by the **first autonomous research loop** (web-search -> triage -> download -> follow secondary
leads). It maps the corpus onto the research agenda cells in `04_pre-design-considerations-and-research-agenda.md § E`, gives a
one-line relevance triage + read-priority per source, and lists the **relevant-but-inaccessible sources ranked for Alex to
fetch**. Deliberately triage-depth, not digest-depth: per Alex's iteration plan, deep analysis / digests come next.

Method note (bias applied): inspect-first, dismiss-if-irrelevant. False positives (kept a source, later dropped) preferred over
false negatives (filtered out something relevant before inspecting). Balance struck: broad abstract-level triage across all agenda
cells; PDFs pulled for everything plausibly on-target that was openly accessible.

Local copies: `../materials/papers/` (git-ignored — third-party copyright; see `../REFERENCES.md § Licensing`). **38 PDFs local**:
20 found by the research loop (§ A; 17 in the first pass, 3 arXiv mirrors of gated items) and 18 gated papers Alex obtained
through library access (§ A2, 2026-12-22). Access note: arXiv is off the Cursor *sandbox* allowlist, so downloads run via
elevated network (`full_network`). Gated hosts (SAGE, SSRN, ACM DL, Elsevier, Wiley, APA, T&F) need Alex's library access;
what is still missing is in § B. File names follow `Key_Short-title_Venue.pdf` for batch 2; the § A files keep older names
until the citation-key migration (`../tutor-build/STATE.md`, queued work).

Evidence-status reminder: every empirical claim below is `unverified` until the source is read in full; this file records *what the
corpus is + why it's relevant*, not validated findings. Scheiter interview claims remain expert-opinion until primary sources corroborate.

---

## A. Downloaded corpus (local, accessible) — 20 sources

Read-priority: **T1** = read first (most directly on-target), **T2** = strong, **T3** = supporting/foundational.

| # | Source (short) | Agenda cell | Why relevant (triage) | Local file | Prio |
|---|----------------|-------------|-----------------------|------------|------|
| 1 | **Bauer, Greiff, Graesser, Scheiter, Sailer (2025), "Looking beyond the hype: understanding the effects of AI on learning", Educational Psychology Review 37:45** | P1.1 / B / C | Scheiter's *own* peer-reviewed synthesis of how AI affects learning — the scholarly backbone behind her podcast claims. CC-BY. Co-authored with Graesser (AutoTutor). | `Bauer-etal-2025_Looking-beyond-the-hype_EPR.pdf` | T1 |
| 2 | **Kosmyna et al. (2025), "Your Brain on ChatGPT: Accumulation of Cognitive Debt…", arXiv:2506.08872** | P1.2 / B1 | The EEG essay study the podcast centers on; brain-first vs AI-first reversal; "cognitive debt"; recommends delaying AI until self-driven effort. Directly grounds the think-first-then-AI ordering. | `Kosmyna-etal-2025_Your-brain-on-ChatGPT_arXiv-2506.08872.pdf` | T1 |
| 3 | **Fan, Tang, Le, Shen, Tan, Zhao et al. (2024), "Beware of metacognitive laziness…", British Journal of Educational Technology 56:489-530 (arXiv:2412.09315)** | P3.10 / A | Coins/operationalizes "metacognitive laziness"; 117-learner experiment; cognitive-offloading mechanism (Risko & Gilbert). The mechanism behind Alice's social-engineering + copy-paste risk. | `Fan-etal-2025_Metacognitive-laziness_BJET-arXiv-2412.09315.pdf` | T1 |
| 4 | **Weintrop & Wilensky (2019), "Transitioning from introductory block-based and text-based environments to professional programming languages…", Computers & Education** | P1.4 | Empirical block->text transition in HS CS; finding: early block-vs-text advantage *fades* after transition unless transition is scaffolded. Our exact move (MakeCode -> CircuitPython). | `Weintrop-Wilensky-2019_Block-to-text-transition_CompEdu.pdf` | T1 |
| 5 | **Schmucker, Xia, Azaria, Mitchell (2024), "Ruffle&Riley: … LLM-Based Conversational Tutoring System", AIED'24 (arXiv:2404.17460)** | P1.3 / C | Concrete LLM CTS: two-agent learning-by-teaching, ITS inner/outer-loop, auto-authored tutoring script (EMT), open-sourced. Closest existing design to what we're building. | `Schmucker-etal-2024_Ruffle-Riley_AIED-arXiv-2404.17460.pdf` | T1 |
| 6 | **Kasneci & Kasneci (2026), "Sycophancy is an Educational Safety Risk: Why LLM Tutors Need Sycophancy Benchmarks", arXiv:2605.14604** | P1.3 / A | Operationalizes anti-sycophancy as a *safety* property: EduFrameTrap benchmark; "corrective friction"; authority + social-affective pressure attacks == Alice's social-engineering. Includes computer-science domain. | `Kasneci-Kasneci-2026_Sycophancy-educational-safety-risk_arXiv-2605.14604.pdf` | T1 |
| 7 | **Chase, Chin, Oppezzo, Schwartz (2009), "Teachable Agents and the Protégé Effect", J. Science Education and Technology** | P2.7 | Foundational protégé-effect: learners work harder teaching an agent than for themselves; strongest for low achievers; grounds the reverse-tutoring / learning-by-explaining idea. | `Chase-etal-2009_Protege-effect-teachable-agents_JSET.pdf` | T2 |
| 8 | **Munshi et al. (2022), "Analyzing Adaptive Scaffolds that Help Students Develop SRL Behaviors" (Betty's Brain), arXiv:2202.09698** | P2.5 / P2.7 / C | Betty's Brain adaptive SRL scaffolding in a middle-school OELE; detects cognitive/metacognitive inflection points -> mentor/agent feedback. Model for "diagnose state -> next didactic move" + fading. | `Munshi-etal-2022_Bettys-Brain-adaptive-scaffolds_arXiv-2202.09698.pdf` | T2 |
| 9 | **Biswas, Leelawong et al. (2004), "Developing Learning by Teaching Environments that support SRL" (Betty's Brain / ITS'04)** | P2.5 / P2.7 | Earlier Betty's Brain: Zimmerman SRL framework operationalized (goal-setting, monitoring, self-eval) via teach-an-agent scaffolds. | `Biswas-etal-2004_Bettys-Brain-SRL_ITS.pdf` | T2 |
| 10 | **[Ding-etal-2024] SocraticLLM (2024), "Boosting LLMs with Socratic Method for Conversational Mathematics Teaching", CIKM '24, arXiv:2407.17349** | P1.3 | Socratic-prompt LLM tutor (review/heuristic/rectify/summarize); dataset SocraticMATH; explicit "guide, don't answer" + rectify-because-model-trusts-user (anti-sycophancy). | `Ding-etal-2024_SocraticLLM-conversational-math-teaching_arXiv-2407.17349.pdf` | T2 |
| 11 | **Henkel et al. (2024), "Effective and scalable math support: … AI-tutor on math achievement in Ghana", arXiv:2402.09809** | P1.3 / B | Field evidence for answer-withholding tutor design at scale; complements the "crutch" finding (perf collapses when answer-giving AI removed). | `Henkel-etal-2024_AI-tutor-math-Ghana_arXiv-2402.09809.pdf` | T2 |
| 12 | **Schmucker et al. (2023), "Ruffle&Riley: Towards the Automated Induction of Conversational Tutoring Systems", arXiv:2310.01420** | P1.3 / C | Fuller design/architecture detail for #5 (turn manager, agent prompts, EMT). Read alongside #5 for implementation specifics. | `Schmucker-etal-2023_Ruffle-Riley-induction_arXiv-2310.01420.pdf` | T2 |
| 13 | **Kazemitabaar et al. (2022), "CodeStruct: … Intermediary Programming Environment for Novices to Transition from Scratch to Python", IDC'22** | P1.4 | Design supports for a *staged* block->text (Scratch->Python) transition; reduces syntax + data-type load. Concrete scaffolding ideas for Alice's MakeCode->CircuitPython jump. | `Kazemitabaar-etal-2022_CodeStruct-Scratch-to-Python_IDC.pdf` | T2 |
| 14 | **"Hybrid LLM-Embedded Dialogue Agents for Learner Reflection" (CHI'26, arXiv:2602.20486)** | C / P2 | Rule-based state machine + LLM generator for reflective dialogue with **middle-schoolers doing robot-design** (our age + hardware-adjacent). Direct model for Q2 hybrid architecture + reflection phase. | `Sharma-etal-2026_Hybrid-LLM-reflection-dialogue_CHI-arXiv-2602.20486.pdf` | T2 |
| 15 | **[Kapur-Roll-2023], authors' 2022 manuscript of the "Productive Failure" chapter** | P2.6 | Same text as the published chapter #25: read #25, skip this one. | `Kapur-Roll-2023_Productive-failure_author-manuscript-2022.pdf` | — |
| 16 | **Mayer & Moreno (2002), "Aids to computer-based multimedia learning", Learning & Instruction** | P3.9 | Cognitive-load + cognitive-theory-of-multimedia-learning primer (dual-channel, essential vs extraneous load). Relevant to the exemplars' heavy figure use + how much the tutor shows at once. | `Mayer-Moreno-2002_Aids-to-multimedia-learning_LI.pdf` | T3 |
| 17 | **[Sentance-2021] "Teaching programming with PRIMM: the importance of classroom talk" (Raspberry Pi Foundation seminar proceedings)** | P1.4 | Practitioner-level PRIMM (Predict-Run-Investigate-Modify-Make): read-before-write, gradual ownership transfer, classroom-talk. Peer-reviewed PRIMM papers: #27, #28. | `Sentance-2021_PRIMM-classroom-talk_RPF-seminar.pdf` | T3 |
| 18 | **Pal Chowdhury, Zouhar, Sachan (2024), "AutoTutor meets LLMs" / MWPTutor, arXiv:2402.09216** | P1.3 / C | Hybrid: LLM fills the state space of a hand-designed **finite-state transducer**; "handcraft the pedagogy, let the LLM fill it in"; live vs cached variants; beats free-form GPT-4; open-sourced (eth-lre/MWPTutor). Central Q2-architecture evidence. *(Was ranked-gated #3; arXiv mirror found + downloaded.)* | `PalChowdhury-etal-2024_AutoTutor-meets-LLMs-MWPTutor_LAS-arXiv-2402.09216.pdf` | T1 |
| 19 | **"Towards SocratiCode: … GenAI Programming Tutor for K-12 Students, 4-Week Participatory Design Study" (2026, arXiv:2605.17857)** | P1.3 / P1.4 | **K-12 + programming + Socratic** — closest age+domain match after the gated Blocks-to-Text. Structural constraints, controlled pacing, misconception clarification, reflective pauses, hints-before-solutions; evolved from content-delivery toward guided inquiry. | `Lucas-etal-2026_SocratiCode-K12-programming-tutor_arXiv-2605.17857.pdf` | T2 |
| 20 | **"Sakshm AI: … Socratic Tutoring and Comprehensive Feedback" (2025, arXiv:2503.12479)** | P1.3 | Large-scale (1170 users) Socratic coding tutor: context-aware hints, structured feedback, conversational memory, no direct code-gen. Engineering-undergrad population (older than Alice) — read for the guardrail/hint-tiering mechanics, discount the age-specific findings. | `Gupta-etal-2025_Sakshm-AI-Socratic-coding-tutor_arXiv-2503.12479.pdf` | T3 |

---

## A2. Batch 2 — obtained by Alex through library access (2026-12-22) — 18 sources

Triage from title, abstract and first pages only (2026-12-22); deep reading and digests belong to research iteration 2, which has
not started. Keys and citations: `../REFERENCES.md § 2a` (batch 2). Same priority scale as § A.

| # | Source (key) | Agenda cell | Why relevant (triage) | Local file | Prio |
|---|--------------|-------------|-----------------------|------------|------|
| 21 | **[Xie-etal-2025] STAP, ISAIE '25** (4 pages) | P1.3 / P1.4 | Socratic *programming* tutor. Four-stage pipeline (Checking, Correcting, Complementing, Segmenting) over the student's code; formal definitions of Socratic hint, minimum viable hint (MVH) and answer leakage. Evaluation is "scope-limited formative" (feasibility signals only). | `Xie-etal-2025_STAP-Socratic-tutor-adaptive-programming_ISAIE.pdf` | T1 |
| 22 | **[Sun-etal-2026] GenAI meets Socratic method, JCAL** | P1.3 / Q7 | Quasi-experiment, 80 college students programming with GPT: Socratic-scaffolded vs direct-answer condition; behaviour logs, lag-sequential and epistemic network analysis. Source of the give-the-answer-only-after-understanding gate (Q7). Older than Alice. | `Sun-etal-2026_GenAI-meets-Socratic-method-programming_JCAL.pdf` | T1 |
| 23 | **[Blasco-Charisi-2025] Socratic vs non-Socratic AI in K-12, SSRN 5040921** | P1.3 / B / evaluation | Randomized, N=122, ages **14–16** (not 14–18 as § B once said), two schools (Brussels, Seville), GPT-4, one ~40-minute session. Step-by-step explanations improved performance; a Socratic system prompt raised engagement but not learning, and students rated it less helpful, more so habitual ChatGPT users. Only 18% answered an AI-free transfer question correctly, in both conditions. Weak test of Socratic *tutoring* (one-paragraph prompt, non-programming tasks, learning measured by one question; authors list these limits). Raised to T1 for design consequences, not for its effect sizes: see the note below the table. | `Blasco-Charisi-2025_Socratic-vs-non-Socratic-AI-K12_SSRN-5040921.pdf` | T1 |
| 24 | **[Sinha-Kapur-2021] Evidence for productive failure, RER** | P2.6 | Meta-analysis, 53 studies / 166 comparisons: problem solving before instruction beats the reverse, Hedges' g 0.36, larger (0.37–0.58) with high-fidelity productive-failure design. The quantitative basis for explore-before-instruct. | `Sinha-Kapur-2021_Evidence-for-productive-failure_RER.pdf` | T2 |
| 25 | **[Kapur-Roll-2023] Productive Failure, chapter in *In Their Own Words*** | P2.6 | Practitioner-oriented overview by the originators: what productive failure is, design principles, when it works. Readable route into the design rules. | `Kapur-Roll-2023_Productive-failure_In-Their-Own-Words-chapter.pdf` | T2 |
| 26 | **[Loibl-etal-2017] Theory of problem solving followed by instruction, EPR** | P2.6 | Maps the space of problem-solving-first designs (productive failure, invention) and links design features to outcomes; candidate mechanisms. | `Loibl-etal-2017_Theory-of-problem-solving-before-instruction_EPR.pdf` | T2 |
| 27 | **[Sentance-etal-2019] PRIMM: a sociocultural perspective, CSE** (author pre-print) | P1.4 | Peer-reviewed PRIMM (Predict, Run, Investigate, Modify, Make) with a Vygotskian rationale (mediation, zone of proximal development) and a mixed-methods evaluation in 13 schools. | `Sentance-etal-2019_PRIMM-sociocultural-perspective_CSE-author-copy.pdf` | T2 |
| 28 | **[Sentance-Waite-2017] PRIMM, WiPSCE** (2 pages) | P1.4 | Original PRIMM short paper; roots in Use-Modify-Create, levels of abstraction, tracing research. | `Sentance-Waite-2017_PRIMM_WiPSCE.pdf` | T3 |
| 29 | **[Chi-Wylie-2014] ICAP framework, Educational Psychologist** | P2.7 / measurement | Interactive > Constructive > Active > Passive engagement modes defined by overt behaviour; candidate rubric for classifying a student's turn. | `Chi-Wylie-2014_ICAP-framework_EdPsych.pdf` | T2 |
| 30 | **[Chi-etal-1994] Eliciting self-explanations, Cognitive Science** | P2.7 | Prompting students to self-explain improves understanding: direct support for a tutor that asks for explanations. | `Chi-etal-1994_Eliciting-self-explanations_CogSci.pdf` | T2 |
| 31 | **[Chi-etal-1989] Self-explanations and worked examples, Cognitive Science** | P2.7 | Original self-explanation effect: better learners explain examples to themselves. | `Chi-etal-1989_Self-explanations-studying-examples_CogSci.pdf` | T3 |
| 32 | **[Sibley-etal-2025] Adaptive teaching with technology, Learning and Instruction** | P2.5 / B | N=656, grades 7–12, delayed effects of technology-supported adaptive teaching. Whether adaptivity pays off on a delay. | `Sibley-etal-2025_Adaptive-teaching-lasting-learning_LI.pdf` | T2 |
| 33 | **[Morrison-etal-2015] Subgoals and worked examples in computing, ICER** | P1.4 | Subgoal-labelled worked examples for programming problem solving. Counterweight to productive failure: when to show, not ask. | `Morrison-etal-2015_Subgoals-worked-examples-computing_ICER.pdf` | T2 |
| 34 | **[Lister-etal-2004] Reading and tracing skills of novices, ITiCSE working group** | P1.4 | Multi-national evidence that many novices cannot trace code; empirical base for read-before-write. | `Lister-etal-2004_Reading-and-tracing-skills-novices_ITiCSE-WG.pdf` | T3 |
| 35 | **[Risko-Gilbert-2016] Cognitive offloading, Trends in Cognitive Sciences** | P3.10 | Review and metacognitive framework of when and why people offload cognition, and its consequences. Theory under "metacognitive laziness". | `Risko-Gilbert-2016_Cognitive-offloading_TiCS.pdf` | T3 |
| 36 | **[Zimmerman-2002] Becoming a self-regulated learner, Theory Into Practice** | P2.5 | Short overview of the self-regulated-learning phases (forethought, performance, self-reflection). | `Zimmerman-2002_Becoming-a-self-regulated-learner_TIP.pdf` | T3 |
| 37 | **[Kruger-Dunning-1999] Unskilled and unaware, JPSP** | P2.8 | Low performers overestimate their ability; grounds not trusting a student's self-report of understanding. | `Kruger-Dunning-1999_Unskilled-and-unaware_JPSP.pdf` | T3 |
| 38 | **[Lee-etal-2011] Computational thinking for youth in practice, ACM Inroads** | P1.4 | Use-Modify-Create progression, which PRIMM builds on. | `Lee-etal-2011_Computational-thinking-youth-practice_ACM-Inroads.pdf` | T3 |

**Why [Blasco-Charisi-2025] moved from T3 to T1 (AI assessment, 2026-12-22, `unverified` until the full read).** As evidence
about *learning*, the study is weak, and its null result means "not detected", not "no effect". As evidence about *design*, it
is underrated, for four reasons:
1. *Naive Socratic prompting is not tutoring.* A one-paragraph "be Socratic" system prompt added engagement and no measurable
   learning, so the Tutor needs structured pedagogy (scripted moves, an understanding gate), not a persona instruction. This
   agrees with [PalChowdhury-etal-2024] and [Sun-etal-2026].
2. *Defection risk.* Students found the Socratic agent less helpful, more so those used to ChatGPT. Our students will have an
   answer-giving Claude in the same VS Code window, one click from the Tutor. Adoption and satisfaction are a design
   requirement, not an afterthought.
3. *Explanations helped.* Step-by-step explanations improved performance, which supports worked examples alongside
   productive failure ([Morrison-etal-2015], [Sinha-Kapur-2021]); the Tutor should not withhold everything.
4. *Transfer without the AI.* Few students solved the AI-free transfer question in either condition: the field test should
   measure learning with the AI switched off and on a delay, and a Socratic prompt alone does not fix this. The paper also
   publishes both system prompts and an LLM rubric for annotating Socratic dialogue, both reusable for evaluation.

## A3. Open-source tutor systems studied for their prompts (added by Alex, 2026-12-22)

Triage from the README, the prompt-composition README, the base prompt and fragment headings (2026-12-22). Citation and licence:
`../REFERENCES.md § 2c`. Pinned snapshot, sparse checkout: `../materials/repos/learnharness/` (commit `0f4252e`; reproduce with
`git clone --filter=blob:none --no-checkout https://github.com/amosblomqvist/learnharness.git`, `git sparse-checkout set --no-cone
src/agent/prompts/ src/agent/system-prompt.md src/agent/prompt-segments.ts src/agent/side-chat.ts src/core/prompt-segments.ts docs/
README.md LICENSE skills/learnharness/`, `git checkout 0f4252e283bce5b37b1f91fe8e6f505287e307d5`). **AGPL-3.0: no prompt text
copied into committed files.**

| # | Source (key) | Agenda cell | Why relevant (triage) | Where to read | Prio |
|---|--------------|-------------|-----------------------|---------------|------|
| 39 | **[LearnHarness-2026] LearnHarness prompts and their composition** (~500 lines of fragments + a short base prompt) | P1.3 / C / DI-4 / DI-5 | A working, current (v0.9.3, Dec 2026), heavily used LLM tutor whose pedagogy lives almost entirely in composable markdown prompts. **Phases as separate agents**: prober (find the edge of current understanding) → teacher (dependency map, then one reasoning step at a time with predict / explain / check) → practice (separate sessions: problems that do not name the needed knowledge). **Composition**: base prompt + sorted per-agent fragments + sorted shared fragments (voice, accuracy, mental model, confidence, formatting...), joined in a fixed order; practice gets an explicit allowlist of shared fragments; per-user override files replace a fragment only when a settings switch is on. This is close to the planned Tutor-core + student-owned-part split (DI-5) and a concrete model for it. **Anti-leak mechanics worth comparing with STAP / MWPTutor**: the practice agent commits a worked model solution before posing a problem and reveals it only on conclusion; an explicit pause after each problem until the learner asks to move on. **Learner model**: "thinking fields" (learner thinks out loud; treated as primary data) and a knowledge graph of propositions and reasoning chains that stores ideas, not ability ratings: contrast with the fuzzy, decaying per-student record in DI-4. Can run on the Claude Code CLI as a model provider (built-in tools disabled, own tools via MCP). Caveats: built for self-directed adult learners of "difficult things", not 13-year-olds programming hardware; its teaching theory is the author's own ("owner theory", no citations); learning effect not evaluated; prompts refer to the learner as "he". | `src/agent/prompts/README.md` (composition), `src/agent/system-prompt.md`, `src/agent/prompts/{prober,teacher,practice,shared}/`, `docs/teaching-methodology.md` | T1 |

---

## B. Relevant-but-inaccessible — RANKED for Alex to fetch

Ranked by expected value to the tutor design. `[gated]` = paywall/library; `[unconfirmed]` = existence/citation not yet pinned.
When you obtain one, drop the PDF in `../materials/papers/` and it is ingested in the next iteration. Hand-off list with links:
`../MISSING-RESOURCES.md`. Items obtained since this list was first ranked are in § A (arXiv mirrors #18–#20) and § A2 (batch 2).

1. **`[gated]` "From Blocks to Text: Bridging Programming Misconceptions" (Mladenović, Žanko & Zaharija, 2024), Journal of Educational Computing Research 62(5):1082-1106, DOI 10.1177/07356331241240047.** — TOP priority: quasi-experiment, **163 sixth-graders**, **MakeCode for micro:bit -> Python** mediated transfer (bridging method), reduces misconceptions in variables/sequencing/selection/loops. Our *exact* transition and age band. No open mirror found (SAGE-gated). **Same-lineage related** (also gated, lower priority, same team/finding): Mladenović, Žanko & Granić (2021) "Mediated transfer: From text to blocks and back", *Int. J. Child-Computer Interaction* 29:100279 (DOI 10.1016/j.ijcci.2021.100279); Žanko, Mladenović & Krpan (2023) "Mediated transfer: impact on programming misconceptions", *J. Computers in Education* 10(1):1-26 (DOI 10.1007/s40692-022-00225-z).
2. **`[unconfirmed]` Scheiter's specific LLM tutorial-dialogue-system paper.** — She says in the podcast "we tried to build a system that engages the learner in a tutorial dialog" (sycophancy suppression; endless-question-loop failure). NOT found in her Potsdam publication list. Candidates: a 2025/26 in-progress or workshop paper; a collaborator's system she speaks to; or the AutoTutor lineage via co-author Graesser. Prof. Scheiter did not reply to Alex's enquiry.
3. **`[gated]` Kapur (2008), "Productive Failure", Cognition and Instruction 26(3):379-424.** — The primary study. Low urgency: the meta-analysis (#24) and the originators' overview (#25) are local.
4. **`[gated]` Sweller, Ayres & Kalyuga (2011), *Cognitive Load Theory* (book); Mayer (2009), *Multimedia Learning* (book).** — Canonical CLT/multimedia texts. We hold the Mayer & Moreno article-level primer; books only if we go deep on load management.

---

## C. Secondary leads surfaced in the corpus (for the NEXT iteration)

Named inside the sources above. Obtained in batch 2 (§ A2): Risko & Gilbert (#35), Lister et al. (#34), Morrison et al. (#33),
Loibl et al. (#26), Zimmerman (#36), Chi & Wylie (#29). Still open:
- **Anthropic education report** (student AI-usage patterns; ~half of requests are direct-answer with minimal engagement) — cited in the metacog-laziness coverage; open web page (`../MISSING-RESOURCES.md` Part 2 § C).
- **Recent AI-reliance corroborations** (open, not yet downloaded — grab if we deepen P3.10): Georgiou (2025) arXiv:2507.00181; "Thinking Less, Trusting More" arXiv:2601.22430.
- **Multi-turn sycophancy benchmark**: SYCON-Bench (Findings of EMNLP 2025) — measures "turn-of-flip" under pressure; a concrete anti-social-engineering eval instrument.

## D. Coverage check against the agenda (`04...md § E`)

| Cell | Covered by | Gap |
|------|-----------|-----|
| P1.1 Scheiter tutorial-dialogue | #1 (her synthesis) + Ruffle&Riley/Hybrid-reflection as analogues | The *specific* Scheiter system (§B.2) unconfirmed |
| P1.2 Your Brain on ChatGPT | #2 (primary, downloaded) | — closed |
| P1.3 ITS + LLM hybrids | #5,#6,#10,#11,#12,#14,#18(MWPTutor),#19,#20,#21(STAP),#22(Q7 gate),#23 | — covered; not yet read in depth |
| P1.4 programming pedagogy | #4,#13,#17,#19,#27,#28,#33,#34,#38 | Blocks-to-Text-Misconceptions + Croatian lineage gated (§B.1, TOP) |
| P2.5 SRL/metacognition | #8,#9,#32,#36 | — |
| P2.6 desirable difficulty / productive failure | #24,#25 (=#15),#26 | Kapur 2008 primary (§B.3, low urgency) |
| P2.7 self-explanation / teachable agents | #7,#8,#9,#29,#30,#31 | — |
| P2.8 overconfidence/calibration | #37 | — |
| P3.9 cognitive load / multimedia | #16 + §B.4 | books only if deep |
| P3.10 metacognitive laziness / AI-reliance | #3,#35 + secondary (Georgiou; Trusting-More) | — well covered |
| P3.11 delay-of-gratification | (deliberately deferred — light lens) | — |

## Cross-references
- Research agenda (source of the P-cells): `04_pre-design-considerations-and-research-agenda.md § E`
- Full attribution + licensing of every source here: `../REFERENCES.md`
- Open questions / next steps: `03_open-questions-todos.md`
- Scheiter digest (the seed source): `../digests/scheiter-they-talk-tech_digest.md`
