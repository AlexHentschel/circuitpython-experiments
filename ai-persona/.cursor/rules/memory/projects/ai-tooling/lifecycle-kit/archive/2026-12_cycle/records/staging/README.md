# Persona staging — cycle 2026-12

A holding area for persona learnings that must not, or need not, go into the live tree yet. Each entry says exactly what goes
where in the persona's new layout, so the switchover fold-in can apply it mechanically. Pattern: the high-assurance persona's
*workstream staging mode* (`onflow/high-assurance-engineering` → `.cursor/rules/memory/concepts/agent-self/workstream-staging-mode.md`),
adapted below.

## Who stages (mode in `ACTIVE`)

`ACTIVE` holds one line, `mode: off | opt-in | all`. The SessionStart and Stop hooks installed at switchover read it (any
`ai-notes/*/staging/ACTIVE`) and tell the session to stage.

- `opt-in` (now): sessions told to stage, and sessions under a no-live-edit rule (the cycle executor and its review chats).
  Chats that already write live memory keep doing so (Alex, 2026-12-09); their edits reach the candidate through the git-diff
  fold-in (`SWITCHOVER-KICKOFF.md`), not through this folder.
- `all`: every session in the workspace stages instead of writing live (for a freeze, e.g. between fold-in and mirror).
- `off`: staging closed; entries stay as the record.

## How to stage (one chat, one file)

1. Write only your own file: `entries/<YYYY-MM-DD>_<chat-slug>.md`. Never edit another chat's file, and keep no shared index
   (two chats appending to one file is a co-edit race); the fold-in lists `entries/*.md`.
2. One `## S<n> — <title>` block per learning, with these fields:
   - **kind**: `card` (new directive) · `card-change` (count / status / Last Applied / wording) · `evidence-note` · `concept` ·
     `monitoring` · `backlog` · `session-log` · `conclusion` · `other`.
   - **target**: file and heading in the candidate layout (`personas/v<latest>/`): cards in `universal/WORKING_STYLE.md` /
     `CODING_PRINCIPLES.md`, incidents and quotes in the matching `*_EVIDENCE.md` entry, concepts in `concepts/<domain>.md` plus an
     `_INDEX.md` line. Route by `04-multi-project.mdc § Placement gate`.
   - **scope / status**: directive scope (`[user]`, `[universal]`, …) or content scope tag; status (`experimental`, `evidence-supported`, …).
   - **source**: date, who; Alex's words verbatim in quotes.
   - **apply**: the exact text to insert (fenced block) and where (append to entry X / new row after card Y / replace A with B).
     Counts as deltas (`count +1`), never as absolute numbers, so a concurrent live change is not overwritten.
   - **fold-in**: `pending` (set by the stager) → `folded v<N>` or `dropped: <reason>` (set by the folding chat).
3. Before staging, check that the candidate and the other entries do not already hold it; the same incident in the live diff and
   in a stage entry counts once.
4. Apply the cold-AI write gate (`04-multi-project.mdc § Cold-AI write gate`) to every entry: it must make sense without this chat.

## Fold-in (switchover step 2, after the live patch)

Order: live git-diff patch first, then entries in date order. Re-read each target before applying (it may have moved). Mark each
entry's `fold-in` field. Re-run coverage, checker and `v0check.sh`. Just before the mirror, fold any entry newer than the fold-in.
After the mirror, set `ACTIVE` to `mode: off`. No entry is deleted.

## Paste for another chat that should stage

> Stage, don't write live persona memory: follow `ai-persona/ai-notes/2026-12-09_memory-maintenance-cycle/staging/README.md`;
> your file is `staging/entries/<date>_<chat-slug>.md`.
