# Marker inventory — 2026-09-08

**How to read:** *Watch-for* = the original confirm/refute test on the June 14 layout experiment. *Lying header* = prose that is factually false today (not the same as “still experimental”).

Grep of `ai-persona/.cursor/rules` for `PROVISIONAL` (content, not this notes folder).

## A. Watch-for markers (the original experiment)

These say the multi-project / concept-graph layout is an in-flight experiment. Confirm = one-hop retrieval + deterministic placement; refute = scanning, wrong-project write, or no home.

| File | What it claims today | Watch-for vs now | Disposition if pass runs |
|---|---|---|---|
| `concepts/_INDEX.md` | In-flight; ~5 additions then re-evaluate | **Exceeded.** Post-reset domains `power` (6 concepts), `i2c` (6), `git` (3) = 15 concepts in *new* domains; plus migrated `circuitpython-runtime` / `fonts`. Placement: i2c/power 2026-06-15, git 2026-07-15, later writes (ingest, `ai-notes` cue) routed without a recorded wrong-bucket. Taxonomy forks (`fuel-gauge`→`power`, `sensors` deferred) used the placement gate. **No refute recorded.** `evidence-supported` | Replace block with a one-line **confirmed** note + CHANGELOG pointer |
| `projects/_INDEX.md` | Same watch-for; extra refute = ambiguous glob → wrong project write | Roster now **5** projects (exp14, exp15, bamboo-lamp, coding-tutor, exp16). Globs exist; exemplar folders explicitly *not* write-globs. **No recorded mis-route.** Residual: “ask if ambiguous” remains the safety valve — that is operational hygiene, not a refute. `evidence-supported` for “no mis-route yet” | Same replacement; keep the ask-if-ambiguous rule (it is not the marker) |
| `04-multi-project.mdc` | “The **layout** is an in-flight experiment” | Mixes (1) retrieval/placement (same watch-for — confirm-leaning) with (2) *how the persona attaches to the workspace*. (2) was already **decided 2026-07-15** (dedicated `ai-persona` folder; no symlink fan-out). The file’s *first paragraph already states (2)*; only the banner still talks as if the whole layout were experimental. Confirming (1) must **not** re-open (2). `evidence-supported` on the split | Replace the experiment banner; one line that dedicated-folder is already settled (CHANGELOG 2026-07-15), not part of this confirm |
| `00-memory-system.mdc` **layout paragraph (L10)** | “The whole layout is currently marked **provisional**” → points at the two `_INDEX` headers | Echo of the A-set banners (lowercase `provisional`, so a case-sensitive `PROVISIONAL` grep misses it). Missed by the 2026-06-15 backlog list. | Update in the same pass so it does not contradict the new `_INDEX` headers |
| `00-memory-system.mdc` **§ Content vs structure (L37)** | “mark new structure `provisional` + watch-for” | **Standing rule** for *future* structure changes (`reference/10-adaptive-memory-structure.md`). Not the June-14 experiment banner. | **Leave.** Do not rewrite as “confirmed” |
| Living summary (`SESSION_LOG.md` current-state block) | Still describes the marker as present + user-gated | Echo of current state; will be wrong *after* a confirm | Update in the same pass. Historical session entries that *record* the 2026-06-14 marker stay as history |

## B. Lying or stale headers (not the same experiment)

These still wear a June-14 PROVISIONAL sticker **or** describe a world that is no longer true. Confirming “the layout” without touching them leaves a cold reader with false facts.

| File | False or stale claim | Disposition |
|---|---|---|
| `crossref/BY_PATTERN.md` | “Empty of confirmed cross-project patterns by design” | **False.** First `PATTERNS.md` entry 2026-09-04 (public-repo third-party hygiene). Rewrite header: still a working surface for *candidates*; no longer empty. Whether to drop its PROVISIONAL sticker: **same pass, rewrite not “confirm the layout”** — sparsity of *candidates* is expected; emptiness is not |
| `crossref/BY_TOPIC.md` | “Sparse by design — only 3 projects” | **False.** Roster has 5; the topic table is populated. Rewrite the count. PROVISIONAL here meant “sparse index”; after rewrite it can say “index grows with topics” without an experiment banner |
| `concepts/_RELATIONS.md` | “as of 2026-06-14 … only 2 domains seeded” | **False.** Five domain files exist (`circuitpython-runtime`, `fonts`, `power`, `i2c`, `git`). Date/count update. No PROVISIONAL banner here — just stale prose |

## C. Do not treat as this pass

| Item | Why out of scope |
|---|---|
| Historical `PROVISIONAL` in `CHANGELOG.md` / old `SESSION_LOG` entries | Dated provenance. Confirming does not rewrite history |
| Bamboo-Lamp session log “PROVISIONAL phases” | Plan-layer vocabulary (flexible-plans), not the layout experiment |
| `00-memory-system.mdc` L37 standing rule | See A-set; leave |
| Split concept files per concept | House rule: one file per domain until a domain is unwieldy. Confirming the experiment is **not** a license to split |
| Restore symlink fan-out / standalone-open | Settled the other way (2026-07-15) |
| Untrack Exp16 `ai-notes/` | Separate grant (`MONITORING.md`) |
| Instantiate wrap-up-to-memory skill | Separate; pointer only |
| Fill the empty Hypothesis-test section | Optional ceremony; not required to confirm. Watch-for on that section is “unused across 3+ structural decisions” — this pass *would* be a structural decision; seeding a first entry is **optional**, escalate if bundling |
| Refine DN-MP-1 (new-project vs extend heuristic) | Header says refine after 3–5 projects; we now have 5. Related but a **scope expansion** — not implied by dropping experiment banners |
| Compaction / memory-lifecycle beyond headers | This pass is status + stale-prose, not a reorg |

## D. Backlog as adaptable prior

`MAINTENANCE_BACKLOG.md` still says: edit (1) `concepts/_INDEX.md` (2) `projects/_INDEX.md` (3) `04-multi-project.mdc`.

That list was correct in June 2026. **It is incomplete today** (`00.mdc` L10 echo, living-summary echo, `BY_*` lying headers, `_RELATIONS` count). It also does not distinguish `00.mdc` L37 (leave). Execution must use **this inventory**, not the backlog bullet alone.

## E. Destructive-ops

Header edits on git-tracked persona files are **trivially reversible** (`git restore`). Not a destructive-ops grant. No deletes.

## F. How to check after execution (when granted)

**Ran 2026-09-08:**

1. Grep `PROVISIONAL` / `provisional` — remaining hits are historical (CHANGELOG, old session logs), plan-layer “label provisional”, `00.mdc` L37 standing rule, bamboo-lamp plan-phase wording. No live A/B experiment banners.
2. `BY_PATTERN` does not say “empty.”
3. `BY_TOPIC` does not say “only 3 projects.”
4. `_RELATIONS` does not say “only 2 domains.”
5. Living summary describes confirmed retrieval/placement + dedicated-folder as current.
6. Backlog item struck; CHANGELOG has a `refine` entry.

**Sweep extra (same class as B-set):** `02-domain-structure.mdc` seeded-domain list no longer lists `power`/`i2c` as unseeded.
