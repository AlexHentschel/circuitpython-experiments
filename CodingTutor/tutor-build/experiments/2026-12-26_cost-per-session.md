# Experiment 2026-12-26: cost per Tutor session, from the test logs

Holds: token, list-price and five-hour-window estimates for one Tutor session, from existing headless test logs (no new model runs).
Read when judging whether a plan can carry lessons, or before adding anything to the start-up text, skills or audit.

## Method

- Logs: rounds r7–r9, m5–m6 and p1a–p1w: 232 sessions, 1,410 Tutor turns (compaction and errored sessions left out), mean 6.1 turns per
  session, longest 18. Tutor model Sonnet 5.5. Script: the sandbox prototype's `harness/cost_per_session.py`.
- List price per million tokens, solved from the logs' own cost fields: Sonnet 5.5 input $2, cache write (1 h) $4, cache read $0.20,
  output $10; Haiku 5.5 $0.10 / $0.20 / $0.01 / $0.50.
- **Harness correction.** The harness resumes the session for every turn, and the start-up hook also runs on resume. Output identical to
  an earlier one adds nothing (median context step 176 tokens); changed output (mostly the records parts) is appended again, on 745 of
  1,178 later turns. A real session starts once, so the appended tokens (fitted: 1 token per 2.7 bytes) and their later cache reads are
  subtracted: about 6,000 tokens and $0.035 (9%) per logged session.

## Results by part

| Part | Size | Basis |
|---|---|---|
| Start-up text (stance, context, policies, records) | 21.9 kB: 5,500 tokens at bytes/4, about 8,100 at the fitted 2.7 | median first turn |
| First model call of a session, all included | 36,000 tokens | median; mostly Claude Code's own prompt and tools |
| Clock and records lines, per message | 230 bytes: 60–85 tokens | script output; not visible in the logs |
| Skills loaded per session | 3.1 on average (0–7), 8,400 tokens at bytes/4 | current skill file sizes |
| Most loaded | wake, wrap-up, exp16-domain-sheet, help ladder, learning-path, evidence-from-the-robot | 1,100–7,300 tokens each |
| Tutor tokens per logged session (6.1 turns) | cache read 808,000; cache write 46,000; output 5,800 (1,900 thinking); uncached input 30 | `usage`, mean |
| Context growth per turn, no skill load | about 1,850 tokens | corrected context steps |

| Tutor cost, corrected (USD list price) | Median | 10th–90th percentile |
|---|---|---|
| First turn of a session | 0.125 | 0.086–0.19 |
| Later turn | 0.040 | 0.015–0.092 |

- Growth with turn index: cost of turn *k* ≈ $0.043 + $0.0008 × *k* (linear fit, turns 2 and up in the 107 sessions with 6 or more turns;
  $0.0013 per turn before the correction).
- A logged session averages $0.41, corrected $0.37; with a cold cache at the start (a real first lesson of the day) about $0.45.

## Record audit per audited session

**Measured** (2026-12-26, 116 audited test sessions of the offline audit check, usage logged per call; sessions of 6 to 18 turns):
finder (Haiku 5.5) median $0.008, arbiter (Sonnet 5.5, median 4 tool turns) median $0.073, at most $0.17; **per audited session
median $0.08, 90th percentile $0.14**. The estimate below, made before the measurement, agrees.

### Estimate made before the measurement

The audit logged no usage. Tokens come from kept prompt and output file sizes (2.66 bytes per token, fitted on the judge calls), plus
assumed 1,000 tokens per call of overhead, 500–3,000 thinking tokens per stage and 1–5 arbiter calls.

| Audited session | Finder (Haiku) | Arbiter (Sonnet) | Total (range) |
|---|---|---|---|
| Short test sessions (64) | $0.003 | $0.043 | $0.05 (0.03–0.11) |
| Longer test sessions (4) | $0.005 | $0.073 | $0.08 (0.05–0.15) |
| Scaled to 45 turns (30 kB more transcript, twice the credit lines) | $0.010 (22,000 in, 11,000 out) | $0.122 (71,000 in incl. cache reads, 1,300 out) | $0.13 (0.10–0.20) |

## Typical 45–60-minute student session

Assumption: **45 turns** (the Tutor's rule of thumb is about one exchange per minute); 25 for a slower student, 60 for a fast one.
Model: the measured first turn with a cold cache, then ordinary turns (2 model calls, 770 output tokens, context growing 1,850 per turn)
and 7 skills in total. This extrapolates well past the longest logged session.

| Turns | Tutor only | With audit | Share of a five-hour window (without / with) |
|---|---|---|---|
| 25 | $1.35 | $1.43 | 1.9% / 2.0% |
| **45** | **$2.60** | **$2.70** | **3.6% / 3.8%** |
| 60 | $3.70 | $3.85 | 5.2% / 5.3% |

At 45 turns: about 8.3 million cache-read, 143,000 cache-write and 35,000 output tokens; context ends near 140,000 tokens.

## Share of the five-hour window

- Basis: the change in five-hour `utilization` between readings in the Tutor logs, against the list-price cost of all logged calls
  (Tutor, simulated student, judge) finished in between, within one window.
- Percent of a window per list-price dollar: **1.4** is the lowest of 25 stretches of 20 or more points (median 1.8; whole windows
  1.6–2.1). The table uses 1.4; at 1.8 the 45-turn session is about 4.7%.
- These readings hold for the plan of the account the tests ran on (the development account); the logs do not name the plan.
- For scaling to another plan: Anthropic's support pages give
  [Max as five times Pro's usage per five hours and per week](https://support.claude.com/en/articles/11049741-what-is-the-max-plan), and
  [Ultra, formerly Max 20x, as ten times Pro's weekly usage with no five-hour limit for verified accounts](https://support.claude.com/en/articles/17728952-what-is-the-ultra-plan)
  (read 2026-12-26).

## Caveats

- Harness, not the VS Code extension: its system prompt, tools and other installed plugins can make the context larger.
- A pause longer than the cache lifetime (1 h in these logs, shorter if the client uses 5-minute caching) rewrites the whole context:
  about $0.40 at 100,000 tokens.
- Simulated students are quick and short; real code pastes, errors and web lookups cost more. The costliest logged later turn was $0.26.
- List price is not what a subscription charges; it serves as a common unit. The five-hour meter may weigh token types differently.
- Other chats and probes on the same account used the window too, which pushes the percent-per-dollar figure up. Readings are whole
  percents, and the test stretches lasted minutes with many calls in parallel.

## What would sharpen the numbers

1. Measured usage from the audit's two calls (write it to the audit log).
2. One real 45-minute lesson in the extension: turns, per-turn usage, and the window reading before and after with nothing else running.
3. The same on a Pro account, since the percentage is what a family on that plan would see.
