# Missing resources — to obtain

Standalone hand-off list of **things beneficial for the CodingTutor project that we don't yet have**, in two parts:
**Part 1 — inaccessible publications** (paywalled / library-only / not-yet-located papers + books), and **Part 2 —
non-paper resources** (open-source code, datasets/benchmarks, products to study, prompt libraries). Compiled from the
research-loop catalog (`notes-learnings-insights_for_building_tutor/05_research-corpus_iteration-1.md § B/C`) and
consolidated attribution (`REFERENCES.md`). Everything already downloaded lives (git-ignored) in `materials/papers/` and
is **not** repeated here.

Publication entries (Part 1): **title — authors (year). journal/venue, volume(issue):pages. DOI.** `[gated]` = paywall/
library; `[unconfirmed]` = existence/metadata not yet pinned; `[book]` = monograph. Metadata verified 2026-08-14 unless
flagged. Non-paper entries (Part 2) carry a link + a status: `[confirmed]` = link verified · `[to locate]` = need to find ·
`[separate workstream]` = tracked elsewhere.

Last updated: 2026-12-22 (Part 1 reduced to what is still missing; links checked 2026-12-21).

---

# Part 1 — Inaccessible publications

The 18 papers Alex obtained through library access on 2026-12-22 (STAP, Sun et al. 2026, the Socratic vs. non-Socratic study,
productive failure, PRIMM, Chi, Sibley et al., Kruger & Dunning, Lee et al. and all five secondary leads) are now local and
listed in `REFERENCES.md § 2a`. What remains:

1. **From Blocks to Text: Bridging Programming Misconceptions** — Mladenović, M., Žanko, Ž., & Zaharija, G. (2024).
   *Journal of Educational Computing Research*, 62(5), 1082–1106. DOI **[10.1177/07356331241240047](https://doi.org/10.1177/07356331241240047)**. `[gated]` (SAGE).
   → Our *exact* stack + age band: quasi-experiment, 163 sixth-graders, **MakeCode for micro:bit → Python** mediated
   transfer (bridging method); measures reduced misconceptions in variables/sequencing/selection/loops. **Highest-value
   obtainable paper.**

2. **Scheiter's LLM tutorial-dialogue tutoring system** — Katharina Scheiter et al. (year unknown). `[unconfirmed]`.
   → The system she describes in the *They Talk Tech* podcast ("we tried to build a system that engages the learner in a
   tutorial dialog"; sycophancy suppression; endless-question-loop failure mode). Not found in her Potsdam publication
   list. Candidate origins: an in-progress/workshop paper; a collaborator's system; or the AutoTutor lineage via co-author
   A. C. Graesser. No link: the publication is not identified (Prof. Scheiter did not reply).

3. **Productive Failure** — Kapur, M. (2008). *Cognition and Instruction*, 26(3), 379–424. DOI
   **[10.1080/07370000802212669](https://doi.org/10.1080/07370000802212669)**. `[gated]` (low urgency).
   → The original productive-failure study. The meta-analysis (Sinha & Kapur 2021) and an overview by the originators
   (Kapur & Roll 2023) are local, so this is needed only to check a specific claim against the primary study.

4. **Cognitive Load Theory** — Sweller, J., Ayres, P., & Kalyuga, S. (2011). Springer. DOI
   **[10.1007/978-1-4419-8126-4](https://doi.org/10.1007/978-1-4419-8126-4)**. `[book]` `[gated]`.
   *and* **Multimedia Learning** (2nd ed.) — Mayer, R. E. (2009). Cambridge University Press. DOI
   **[10.1017/CBO9780511811678](https://doi.org/10.1017/CBO9780511811678)**. `[book]` `[gated]`.
   → Canonical CLT / multimedia texts. We hold the Mayer & Moreno (2002) article-level primer; the books only if we go
   deep on load management.

## Related same-lineage (lower priority — same team/finding as #1)

- **Mediated transfer: From text to blocks and back** — Mladenović, M., Žanko, Ž., & Granić, A. (2021). *International
  Journal of Child-Computer Interaction*, 29, 100279. DOI **[10.1016/j.ijcci.2021.100279](https://doi.org/10.1016/j.ijcci.2021.100279)**. `[gated]`.
- **Mediated transfer: impact on programming misconceptions** — Žanko, Ž., Mladenović, M., & Krpan, D. (2023). *Journal of
  Computers in Education*, 10(1), 1–26. DOI **[10.1007/s40692-022-00225-z](https://doi.org/10.1007/s40692-022-00225-z)**. `[gated]`.

---

# Part 2 — Non-paper resources

Resources beyond publications, worth collecting in parallel. Status (all rows located 2026-08-15): `[confirmed]` = openly
available, link verified · `[access by request]` = free but gated behind an email/registration · `[supplement only]` =
no code, but a data/prompt supplement exists · `[proprietary]` = closed product, study via paper/site · `[separate
workstream]` = tracked elsewhere · `[to locate]` = still unresolved (none remain). None of these are on a "fetch"
obligation yet — this is a tracked wishlist; the `[confirmed]` repos/datasets are cloneable whenever we start
building/testing.

## A. Open-source tutor code (we hold the paper; want the running system)

| Resource | Link | Status | Why it matters |
|---|---|---|---|
| **MWPTutor / AutoTutor-meets-LLMs** (Pal Chowdhury et al. 2024) | [github.com/eth-lre/MWPTutor](https://github.com/eth-lre/MWPTutor) | `[confirmed]` | Reference implementation of the **FSM + LLM hybrid** (turn manager, script/state-space authoring) — closest architecture to our Q2 bet. |
| **Ruffle&Riley** (Schmucker et al. 2024) | [github.com/rschmucker/ruffle-and-riley](https://github.com/rschmucker/ruffle-and-riley) (MIT) | `[confirmed]` | Full CTS: LLM script authoring + two-agent learning-by-teaching orchestration; exact prompts + turn logic in-repo. |
| **Betty's Brain** (Vanderbilt OELE) | [dev.teachableagents.org](https://dev.teachableagents.org) (did not respond on 2026-12-21) (no public repo) | `[access by request]` | **No open source.** Free for research/classroom use by emailing Prof. Gautam Biswas ([gautam.biswas@vanderbilt.edu](mailto:gautam.biswas@vanderbilt.edu)). NB: it's a *science* (causal-map) learning-by-teaching env, not programming — value is as a **design reference** (SRL scaffolding, mentor agent), not reusable code. (Third-party log-parser only: [github.com/NaveedMohammed/BB-Data-Formatter](https://github.com/NaveedMohammed/BB-Data-Formatter).) |
| **SocratiCode** (2026) | Zenodo [10.5281/zenodo.20018098](https://doi.org/10.5281/zenodo.20018098) (no code repo) | `[supplement only]` | The paper's tutor has **no public code**; a Zenodo supplement (study materials/prompts) exists — grab that. ⚠️ Name collision: [github.com/giancarloerra/SocratiCode](https://github.com/giancarloerra/SocratiCode) is an **unrelated** MCP code-search tool, not this system. |
| **Sakshm AI** (2025) | [sakshm.com](https://sakshm.com) (Disha AI; site did not respond on 2026-12-21); no public repo | `[proprietary]` | Commercial product (founders ex-Microsoft Research). No open source; study via the paper ([arXiv:2503.12479](https://arxiv.org/abs/2503.12479)) + product site. |

## B. Benchmarks / datasets (to *test* anti-sycophancy + Socratic behaviour — Q3/Q4/Q7)

| Resource | Link | Status | Why it matters |
|---|---|---|---|
| **EduFrameTrap** (Kasneci & Kasneci 2026) | [github.com/KasneciLab/eduframetrap-icml2026](https://github.com/KasneciLab/eduframetrap-icml2026) | `[confirmed]` | 360 misconception "trap families" × confidence × pressure (context-switch / authority / social-affective), **incl. a Computer-Science domain** — near-exact model for Alice's social-engineering attacks. |
| **SYCON-Bench** (Hong et al., Findings EMNLP 2025) | [github.com/JiseungHong/SYCON-Bench](https://github.com/JiseungHong/SYCON-Bench) (MIT) | `[confirmed]` | Multi-turn sycophancy: *Turn-of-Flip* / *Number-of-Flip* under sustained pressure — a concrete "does the tutor cave?" metric. |
| **MathDial** (Macina et al., Findings EMNLP 2023) | [github.com/eth-nlped/mathdial](https://github.com/eth-nlped/mathdial) · HF [eth-nlped/mathdial](https://huggingface.co/datasets/eth-nlped/mathdial) | `[confirmed]` | ~2.9k teacher–student tutoring dialogues with a taxonomy of teacher moves + a solve-success-vs-telling-solutions trade-off metric. Domain is math, but the tutor-move taxonomy transfers. |
| **SocraticMATH** (Ding et al., CIKM 2024) | [github.com/ECNU-ICALK/SocraticMath](https://github.com/ECNU-ICALK/SocraticMath) · HF [ulises-c/SocraticMATH](https://huggingface.co/datasets/ulises-c/SocraticMATH) | `[confirmed]` | 6,846 multi-turn Socratic tutoring dialogues (review→heuristic→rectification→summarization), 513 primary-school math knowledge points. **Chinese-language, math domain; dataset CC BY-NC 4.0 (non-commercial)** — use the *strategy structure* + prompt design, not the content. Fine-tuned model: HF [CogBase-USTC/SocraticLM](https://huggingface.co/CogBase-USTC/SocraticLM). |

## C. Existing tutor products to study (design references)

| Resource | Status | Why it matters |
|---|---|---|
| **Khan Academy Khanmigo** | `[confirmed]` (public blog write-ups) | Mature Socratic-tutoring UX + answer-withholding guardrails, and unusually candid on *how*: 7-step prompt-engineering ([blog.khanacademy.org/khan-academys-7-step-approach-to-prompt-engineering-for-khanmigo/](https://blog.khanacademy.org/khan-academys-7-step-approach-to-prompt-engineering-for-khanmigo/)), "How We Built AI Tutoring Tools", "Building a Better AI Tutor: Our Most Recent Learnings" (both on [blog.khanacademy.org](https://blog.khanacademy.org)) (guardrail metrics: answer-give-away rate, cognitive-engagement; a separate "math agent" verifier; prompt-length degradation). Directly reusable design lessons. |
| **Anthropic Education Report** (Apr 2025) | `[confirmed]` | [anthropic.com/news/anthropic-education-report-how-university-students-use-claude](https://anthropic.com/news/anthropic-education-report-how-university-students-use-claude) — 574,740 student conversations; four interaction patterns; **~47% "direct", minimal-effort** exchanges (the offloading figure); CS students 38.6% overrepresented. Evidence base for the metacog-laziness / cognitive-offloading risk (P3.10). |

## D. Prompt libraries / practitioner materials

| Resource | Status | Why it matters |
|---|---|---|
| **Published Socratic-tutor system prompts** (e.g. from the open-source systems in § A, Khanmigo write-ups) | `[to locate]` | Directly reusable prompt scaffolding for the guide-don't-answer policy. |
| **Raspberry Pi / Teach Computing PRIMM classroom materials** | `[to locate]` | Practitioner PRIMM lesson structures (we hold only the summary PDF). |

## E. Hardware / platform enablement

| Resource | Status | Why it matters |
|---|---|---|
| **CircuitPython driver availability for the Elecfreaks Nezha2 / PlanetX stack** | `[separate workstream]` (in progress with Alex) | Gates the CircuitPython pivot + feeds Q1/Q8. **Tracked outside this file** to avoid double-tracking; fold the outcome into Q1 when resolved. |

---

## How to hand a fetched PDF back for ingestion

Drop the PDF into `materials/papers/` (git-ignored). It'll be triaged + digested in the next research iteration and its
row moved from `REFERENCES.md § 2b` (to-fetch) to `§ 2a` (downloaded).

## Cross-references
- Ranked rationale + agenda mapping: `notes-learnings-insights_for_building_tutor/05_research-corpus_iteration-1.md § B`
- Full attribution incl. the 38 downloaded sources: `REFERENCES.md`
- Podcast that seeded the project: `digests/scheiter-they-talk-tech_digest.md`
