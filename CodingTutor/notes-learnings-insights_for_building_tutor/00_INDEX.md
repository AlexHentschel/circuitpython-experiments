# CodingTutor knowledge base — index (read first)

Retrieval map for this project's in-repo knowledge base. A cold AL should read `01_project-picture.md` first, then pull
others on demand. Persona-level high-level memory lives separately in `ai-persona`
(`memory/projects/coding-tutor/`); this repo holds the heavy, project-specific detail.

Project-root files: `../README.md` (central overview + licensing/publication policy) · `../REFERENCES.md` (consolidated
attribution + per-source license/redistribution status — cite every external source from there) · `../MISSING-RESOURCES.md`
(standalone hand-off wishlist: Part 1 = inaccessible publications w/ full citations + DOIs; Part 2 = non-paper resources —
open-source tutor code, benchmarks/datasets, products, prompt libraries).

| File | What it holds | Read when |
|---|---|---|
| `01_project-picture.md` | Complete orientation: purpose, the 3 personas, Alice profile, prime goals, tutoring contract, tech stack, exemplars, scope. | always, first |
| `04_pre-design-considerations-and-research-agenda.md` | **High-level overview of what to consider & research before designing** (v1, seeded from the Scheiter source). Considerations A–D + research agenda E (P1–P3) + open design questions F. | before any design work |
| `05_research-corpus_iteration-1.md` | **Catalog from research iteration 1** (2026-07-15): 17 downloaded sources triaged + agenda-mapped + read-prioritized; ranked list of relevant-but-inaccessible sources for Alex; secondary leads for the next loop. | picking what to read next; requesting gated sources |
| `03_open-questions-todos.md` | Queued next steps (research, guidelines) + open questions Q1–Q8 + **tutor screening watch-list** (S1: forgotten `await`). | planning / resuming |
| `../digests/exemplar-tutorials_pedagogy-and-stack_digest.md` | Detailed extraction of the two exemplar tutorials — pedagogy techniques + hardware/software stack. | designing pedagogy or referencing the stack |
| `../digests/scheiter-they-talk-tech_digest.md` | Detailed digest of the Katharina Scheiter podcast: effort-is-the-feature, chatbot sycophancy, illusion of understanding, SRL/metacognition, think-first-then-AI, LLM+ITS hybrid, learning-by-explaining, programming-is-hard-to-teach-without-AI. | grounding tutor pedagogy/behavior |
| `../materials/` | Validated external corpus. `They Talk Tech transcript.txt` (German original) + `..._EN.txt` (English translation, ingested 2026-07-15). | ingesting a source |
| `../digests/` | Detailed self-contained digests of complex sources. Each has a short summary mirrored into persona memory. | reading a source in depth |

Layout is intentionally minimal and not pre-designed; restructure (add subfolders, split files) only when retrievability
or clarity materially improves.

## Building the Tutor
- `../tutor-build/` — build workspace (AI-facing): agent instructions (`README.md`, read first for any planning, build, test or
  deployment task), current state and go-aheads (`STATE.md`), software versions (`ENVIRONMENT.md`), session and experiment log
  (`LOG.md`).

## Outreach
- `../outreach/scheiter-email_de.md` — email to Prof. Katharina Scheiter (DE, **sent 2026-08-14**; no reply).
- `../outreach/biswas-email_en.md` — email to Prof. Gautam Biswas re: Betty's Brain access (EN, **sent 2026-08-15**; no reply).

## External read-only reference (not in this repo)
- Exemplar tutorials [Exemplar-Feeder], [Exemplar-Lighthouse]: Alex's local project folders `Isana/Crash-Sensor_Mini-Challenge/` and
  `Isana/LightTower-challenge/` (outside this repository; see `../REFERENCES.md` § Internal / prior-work sources).
- Initialization prompt: `../Initialization-Prompt.txt`.
