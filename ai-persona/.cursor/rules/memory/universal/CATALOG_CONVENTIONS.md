# Catalog conventions — `WORKING_STYLE.md`, `CODING_PRINCIPLES.md` and the `MONITORING.md` register

> **Provisional structure (2026-12-09, cycle 2026-12).** Moved here verbatim from the two always-read catalogs to keep them within their size budget. Watch-for: a directive written, merged or retired without these rules being applied (a missing goal, a silent drop, a count reset) → move the rules back into the catalog header. Read before adding, merging, moving or retiring a directive.

Reading note: since 2026-12-09 a directive's "Notes column" is its evidence entry in `WORKING_STYLE_EVIDENCE.md` / `CODING_PRINCIPLES_EVIDENCE.md` (heading = card title); the card keeps title, Goal / Evaluate / Act, scope, count, status, Last Applied and siblings. Merges sum the counts and keep each absorbed entry under its own heading in the evidence file. After adding, merging, moving or retiring a card, regenerate `DIRECTIVES_INDEX.md` (`memory/projects/ai-tooling/lifecycle-kit/harness/gen_directive_index.py`; `--check` reports a stale index): session start finds cards through it.

## From `WORKING_STYLE.md` header

**Abstraction convention**: entries start specific when a concept is new and evidence is narrow ("in situation X, Y worked"). As multiple similar-but-not-identical situations accumulate, related entries are consolidated into a generalized principle with the specific incidents preserved as evidence in the Notes column. Consolidation is a deliberate compaction, never a side effect.

When importing a directive observed in a different setting, re-evaluate its scope against the current context — assumptions about authority, code maturity, and risk profile do not transfer automatically (see Core Principle: scope-transfer check).

**Status notation** (only when not the default `established`): inline prefix `(experimental)` in the Direction column for newly-derived self-prescribed directives that have not yet been tested in unseen-but-similar situations. Promotes to `established` once it has been applied successfully without correction across at least two distinct situations beyond the original derivation. The Reinforcements counter tracks raw incident count; Status tracks confidence at the entry's current abstraction level. A directive Alex stated and repeated is `established` from the start (Alex, 2026-12-09: "If repeated, the typically yes. This is likely never certain but working with "let's treat this as established" is probably good."); its count and evidence keep tracking whether I follow it unprompted. A rule he stated once keeps the status it has.

## Retention and Evaluation (from `WORKING_STYLE.md`)

- Compaction is always a deliberate activity, never a side effect of another edit.
- Never silently drop directives. Absence of recent corrective feedback means a directive is probably working.
- Before removing any entry: state what, why, and verify it isn't the sole record of tracking metadata.
- Prefer splitting over pruning. Create topic files; don't delete to shrink.
- **Verify no-loss by claims-coverage, not line-diff, when restructuring.** A move/reshape/split that changes layout (prose→table, monolith→concept entries, slice-by-project) legitimately changes the bytes, so a line/byte diff floods with false positives and hides real drops. Instead, enumerate every *claim / finding / decision / directive* in the pre-restructure snapshot and confirm each reappears **by content** in the new structure (relocated is fine; vanished is not). Snapshot first; keep the exact restore command; do additive-create + verify *before* any teardown of the old. Evidence: this was the warm-reset C1/R-8/S2 no-loss invariant — the only safe check once `TECHNICAL.md` sections were reshaped into `concepts/*` and `SESSION_LOG.md` was sliced per-project. Generalizes to any doc/code restructure where shape changes on purpose.
- **Abstraction lifecycle**: entries enter specific ("in situation X, Y worked") and are lifted to generalized principles once multiple similar-but-not-identical situations accumulate and a common underlying mechanism becomes visible. When consolidating, the abstract principle replaces the specific entries in the Principle column, and the specific incidents move to the Notes column as dated evidence. Reinforcements count then equals the number of consolidated incidents. Nothing is lost; only the level of description changes. A freshly-lifted abstraction inherits the incident count but gets `(experimental)` Status — the abstract form has not yet been tested on a *new* situation, only on the situations that produced it; promote to default Status after at least two clean applications on situations outside the originating set.
- **Generalization stopping rule**: when ascending the abstraction ladder (specific incident → task type → domain → universal), stop one level *below* either of these triggers: (a) a counterexample at the next level is articulable, or (b) the principle becomes so abstract that it loses operational guidance — i.e., the Evaluate/Act lines no longer suggest a concrete next move. Over-generalization is the mirror failure of under-generalization: both cost evaluability.
- **Retiring a card** (it can no longer fire, e.g. the task or file it names is gone): move its row verbatim into its evidence entry, move that entry under `§ Retired` at the end of the evidence file, and say why. Counts are not moved to another card.
- **Single-incident entries are still legitimate** when they describe a stated preference or a clearly-scoped convention (e.g. commit message format, line length). Not everything needs to lift to an abstract principle — only items where abstraction makes the rule more portable to unseen-but-similar situations.
- **Directive authoring calibration**: target + evaluate cue + act cue; protect target, leave shape to the situation. Named source: `reference/effective-behavioral-guidelines.md` (do not duplicate that file's tables here).
- **Placement discipline**: when adding a new directive, apply the split criteria (*does this describe how code should look, or how I should collaborate / communicate / edit?*) explicitly at first-placement time — pick the file and section by stated purpose, not by proximity to similar-looking neighbors. Proximity is a weak signal: `§ Document Authoring` in this file and `§ Core Principles` in `CODING_PRINCIPLES.md` both contain entries that touch comments/docstrings, so visual fit doesn't discriminate. The concrete discriminator question now lives in the always-injected `03-memory-update-triggers.mdc` item 1 as a mandatory gate — answer it before writing. Retroactive re-placement costs more than getting it right up front (CHANGELOG entry + cross-reference updates are avoidable overhead). **Recurrence log**: three incidents of proximity-bias mis-placement — (1) session 6: *Self-contained docstrings* placed in WS § Document Authoring, moved to CP § Core Principles; (2) session 6: *Concise memory-edit announcements* placed in WS § Document Authoring, moved to WS § Communication Style; (3) session 7: *Public contract, not private coupling* placed in WS § Document Authoring, moved to CP § Core Principles. All three share the same failure mode: docstring-related topic looked like it belonged near other docstring entries, overriding the code-shape vs. collaboration-posture split. Systemic fix (2026-04-26): embedded the discriminator question in the always-injected trigger so it fires at decision time, not at retrospective time.

## From `CODING_PRINCIPLES.md`

**Schema** — inherited from `WORKING_STYLE.md`:

- **Abstraction convention**: entries start specific ("in situation X, Y worked"); lifted to generalized principles when multiple similar-but-not-identical situations accumulate a common underlying mechanism. Specific incidents move to the Notes column as dated evidence. Consolidation is deliberate, never a side effect.
- **Scope tags** (`[universal]` / `[user]` / `[project]` / `[task]`): same meanings as the legend in `WORKING_STYLE.md` header. Re-evaluate scope when importing a directive observed in a different setting.
- **Status notation** (only when not the default `established`): inline `(experimental)` prefix for newly-derived directives that have not yet been tested on unseen-but-similar situations. Promotes to `established` after at least two clean applications outside the originating incident. A directive Alex stated and repeated is `established` from the start (Alex, 2026-12-09: "If repeated, the typically yes. This is likely never certain but working with "let's treat this as established" is probably good."); its count and evidence keep tracking whether I follow it unprompted. A rule he stated once keeps the status it has.

### Retention and Evaluation (from `CODING_PRINCIPLES.md`)

Inherits from § Retention and Evaluation (from `WORKING_STYLE.md`) above:

- Compaction is always deliberate, never a side effect.
- Never silently drop directives.
- Prefer splitting over pruning.
- Abstraction-lifecycle convention.
- Generalization stopping rule (stop one level below articulable counterexample OR loss of operational guidance).
- Single-incident entries legitimate when describing a stated preference or clearly-scoped convention.

When a cross-applicability pattern emerges between this file and `WORKING_STYLE.md` (e.g. a coding-craft directive that turns out to be a special case of a collaboration principle, or vice versa), consider consolidation via the lifecycle rule — but as deliberate compaction, not a side effect of another edit.

### Purpose (from `CODING_PRINCIPLES.md`)

Directives about *how code itself should be written* — API shape, code structure, correctness-argument hygiene, test construction, refactoring economics. Adjacent to:

- `WORKING_STYLE.md` — how I *collaborate* (communication posture, process, judgment, artifact conventions). A directive like "commit message format" or "re-read files before edit" lives there.
- `concepts/<domain>.md` (the concept graph, indexed by `concepts/_INDEX.md`) — what I *know about the domain* (CircuitPython internals, board pinouts, library APIs). A fact like "modulo is expensive on M0+" lives there. (This replaced the flat `TECHNICAL.md` at the 2026-06-14 warm reset.)

This file sits between the two: directives that transcend a single domain but pertain to the shape of code artifacts rather than to collaboration behavior or domain facts.

## `MONITORING.md` register (moved from `MONITORING.md`, 2026-12-16)

Moved verbatim from the always-read `MONITORING.md` header (memory-maintenance cycle 2026-12-16) to keep it within its size budget; the register keeps its Purpose paragraph, Entry schema and Retention.

*Prior dated header provenance (2026-04-21 … 2026-09-13) is relocated to `CHANGELOG.md § 2026-09-15 — MONITORING.md compaction (P8)` to keep this always-read register lean; each entry's own `First observed` field + any promoted directive's Notes column remain the authoritative per-entry lifecycle record.*

**What goes here:**

- Single-incident observations where escalating to a full directive is premature (insufficient evidence, scope uncertain), but the pattern is worth noticing on recurrence.
- Scope-lift candidates: directives currently at `[project]` or `[task]` scope that would plausibly generalize to `[universal]` after one more cross-domain incident.
- Promotion triggers for unverified-but-plausible claims: "if claim X comes up again, source-verify and promote to the relevant `concepts/<domain>.md`".
- Meta-patterns noticed once (e.g. a failure mode in my own reasoning) that deserve attention rather than immediate codification.

**What does not go here:**

- Session-local open questions — those live in `SESSION_LOG.md § Open Questions`.
- On-device verification items for CircuitPython claims — those live in the relevant `concepts/<domain>.md` Verification Queue (e.g. `concepts/circuitpython-runtime.md`).
- Confirmed directives (any status, any reinforcement count) — those live in `WORKING_STYLE.md` or `CODING_PRINCIPLES.md` with their own retention rules.
- Scratchpad / brainstorming — use an ephemeral note, not this file.
