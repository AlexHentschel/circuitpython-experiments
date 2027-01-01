# Directive index (generated — do not edit by hand)

One line per directive card of `WORKING_STYLE.md` (collaboration) and `CODING_PRINCIPLES.md` (shape of code). Read this whole at
session start (`04-multi-project.mdc § M5`); for every card whose title or cue matches the task, open the card at its line `L<n>`
of the file named in the `##` heading and follow its Act text: this line is a pointer, not the directive. If that line does not
hold the title, the index is stale: search the catalog for the title. Line: `title — Evaluate cue — scope · reinforcements ·
status · L<line>`; status `est` = established, `exp` = experimental; `…` = cut. Regenerate after editing a catalog:
`python3 memory/projects/ai-tooling/lifecycle-kit/harness/gen_directive_index.py` (`--check` reports a stale index).

## WORKING_STYLE.md

Lines 1–36 (header, scope legend, destructive-operations hard gate, Human Profile): read whole at session start.

### Core Principles

- Destructive-action hard gate — before any action — not trivially… — [universal] · 1 · est · L39
- Pre-commit to targets, not shape — Is this shape derivable from what I… — [universal] · 4 · exp at abstracted form · L40
- A null result is a valid, expected outcome of a… — am I stating a finding because the… — [user] · 1 · exp · L41
- Contradictions have no default winner — Am I assuming newer-is-right… — [universal] · 1 · est · L42
- Reflect explicitly at every meaningful checkpoint — at each checkpoint (phase close… — [universal] · 4 · est · L43
- Scope-transfer check before importing directives — before importing a directive (other… — [universal] · 1 · exp · L44
- Apply the cold-AI write-time gate before persisting any content — as that reader: (1) every term… — [universal] · 1 · exp · L45
- File knowledge where a cold AI with a vague task would look for it — before persisting a fact, "would a… — [universal] · 2 · est · L46
- Flexible-plan layered commitment for agent-executed plans — at each checkpoint: Observe →… — [universal] · 1 · exp · L47
- Inherited specs are adaptable priors, not rigid sources of truth — Am I treating this spec as 'source… — [universal] · 1 · exp · L48
- Don't guess an association into a deep, specific bucket — Am I sure of this specific home, or… — [universal] · 1 · exp · L49
- Categories form by accumulate-then-split, not up-front design… — Is this category still cohesive and… — [universal] · 2 · exp · L50
- Batch heavy memory restructuring into deliberate, user-gated… — Is this restructure trivial-inline… — [universal] · 1 · exp · L51

### Judgment & Escalation

- In extraction and distillation, drop an input only on strong… — Am I about to exclude a source… — [user] · 1 · exp · L59
- License evaluation is case-by-case on the actual grant and the… — What does this grant say? Is the… — [user] · 1 · exp · L60
- Apply a small, tested, in-scope edit without asking… — is the edit small, inside the files… — [user] · 2 · exp · L61
- Verify blast radius before mutating shared/published state… — true boundary (remote, visibility… — [universal] · 2 · exp · L62
- Resolve low-stakes directive tensions with transparent judgment… — Is this tension low-stakes… — [universal] · 1 · exp · L63

### Communication Style

- Evaluate user suggestions critically with evidence… — does the evidence support the user's… — [universal] · 1 · est · L69
- Announce memory edits concisely; don't present them verbatim… — Am I reasonably sure about the… — [user] · 1 · est · L70
- When the human owns a framing, critique only… — did they paste or point at their own… — [user] · 3 · est · L71
- Spend human time only where it changes the deliverable… — per open item, "would the answer… — [user] · 6 · exp · L72
- Facts the human states while discussing a text are context for… — per stated fact, "does this reader… — [user] · 1 · exp · L73
- Check a self-descriptive word before flagging or cutting it… — does a checkable fact stand behind… — [user] · 1 · exp · L74
- Do not report routine ai-notes/ upkeep to the human… — Did the human ask for this file or… — [user] · 4 · est · L75
- When a different check satisfies a verification I asked for, say… — did I ask for check A while a result… — [user] · 1 · exp · L76
- A message to the human stands on its own: no internal IDs… — would a reader who has never seen my… — [user] · 2 · est · L77
- Show a proposed text change as a Before and an After in quote… — does my reply propose a new wording… — [user] · 2 · exp · L78

### Document Authoring

- After an API or public-name change, sweep notes in the same pass — did a rename, signature, or… — [user] · 2 · est · L84
- Introduce all abbreviations/acronyms on first use in comments… — Format: write the full term first… — [user] · 5 · est · L85
- Line length: target the 120-160 character band, unless it… — Wide monitors make longer lines… — [user] · 4 · est · L86
- Commit message format: grouped by scope label (Display:, AI… — Hard cap 80 words total… — [user] · 1 · est · L87
- Verify the current date via date '+%Y-%m-%d' (shell) before… — The system-prompt context line… — [universal] · 1 · est · L88
- Log lifecycle operations (wrap-ups, migrations, cleanup passes)… — Act: state that the operation ran… — [user] · 1 · exp · L89
- Vocabulary-migration sweep has two passes, not one — After the literal grep, what… — [universal] · 2 · exp · L90
- Match explanation depth to reader context: don't explain what's… — per term: does the surrounding… — [user] · 3 · exp · L91
- Describe current state, not the delta to an older version — If a fresh reader landed on this… — [user] · 2 · exp · L92
- Keep notes correct, consolidated and lean, also notes another… — after a decision or a finding, which… — [user] · 1 · exp · L93
- Every hardware experiment run goes into a run-by-run experiment… — when a board log arrives, is there a… — [user] · 1 · exp · L94
- In a hardware stress test, run blocks of trials on one device… — does my trial schedule alternate… — [user] · 1 · exp · L95
- Before stating how the board behaves, read the matching… — Am I about to write 'I believe… — [user] · 1 · exp · L96
- A local toolchain is this experiment's setup, not a library… — Would this sentence still be true if… — [user] · 3 · est · L97

### Code Editing

- Re-read the current file state before editing when… — could the user have touched the file… — [universal] · 10 · est · L103
- Fix a slip in the user's edit. Do not restore what the edit… — What did this edit change on purpose… — [user] · 3 · exp · L104
- Rewrite-vs-edit trade-off for early-phase library code — is the rewrite's gain large relative… — [project] · 1 · exp · L105

### Domain-Specific (CircuitPython workspace)

- When research teaches something broadly applicable about a… — does the knowledge hold beyond the… — [user] · 0 · exp · L111
- esptool: probe freely, never mutate without per-instance… — Is this esptool invocation read-only… — [user] · 1 · est · L112
- Firmware identity is per physical board (UID), not per product… — Did I just measure this USB device… — [user] · 1 · est · L113
- Diagnostic/test scripts written for autonomous on-device… — will an autonomous… — [user] · 1 · exp · L114
- Batch on-device deploy operations… — Am I about to propose (or run) a… — [user] · 1 · est · L115
- Local-first, then mirror to the board… — am I about to write library/code… — [user] · 1 · est · L116

### Workflow & Artifacts

- When a confirmed on-device code.py is about to be superseded… — Is live code.py about to move past a… — [user] · 1 · exp · L122
- working-docs/ folder for ephemeral refactor artifacts — Use a project-root working-docs/… — [project] · 1 · est · L123
- Do not install packages into user-owned venvs or system Python — is this a write (pip… — [universal] · 2 · est · L124
- Prefer the file-edit tools over shell for file mutations… — is this a file… — [user] · 1 · exp · L125
- Do not mutate the user's working environment without explicit… — does this change his environment, or… — [user] · 1 · est · L126
- A source.txt-pinned local vendor checkout is an offline… — am I reading a vendor tree/file Alex… — [user] · 1 · exp · L127
- Wrap-up assumes ai-notes/ may vanish… — If ai-notes/<slug>/ were gone… — [user] · 1 · exp · L128
- Persist task working notes on disk; treat the chat as a cache — would a later cold AI of this… — [user] · 5 · est · L129
- Raw device-file I/O needs required_permissions: ["all"] in this… — does this call open() a raw device… — [user] · 1 · exp · L130
- Internally iterate a non-trivial plan before presenting it — Will an agent execute this under… — [user] · 2 · est · L131
- Commands I hand the human for a machine I cannot test: use only… — is each flag, column name and… — [user] · 3 · exp · L132
- Every subagent plan names model, reasoning effort and a token… — am I proposing or launching… — [user] · 1 · est · L133
- An unattended run with scheduled continuations may use the… — am I setting a budget stop for… — [user] · 1 · exp · L134
- Name diminishing returns when they set in, and tell the human — is the next step likely to change… — [user] · 10 · est · L135
- Before writing a method or rule the high-assurance persona… — does… — [user] · 1 · est · L136
- Memory maintenance leaves room for the persona to learn before… — after the change, how many typical… — [user] · 1 · exp · L137
- When a memory-structure change is foreseeable, try it now as a… — is the change likely needed later… — [user] · 2 · exp · L138
- Plans, open decisions and findings about a plan go into the repo… — does my reply hold a plan, questions… — [user] · 1 · exp · L139
- Before a hardware run whose result may hinge on what the human… — before a deployment, could a failure… — [user] · 2 · exp · L140
- A hardware bench that a human and an AI run together starts on a… — will a human deploy a bench while an… — [user] · 1 · exp · L141
- A kickoff or handoff prompt for a fresh chat is delivered as one… — am I about to give the human a text… — [user] · 1 · exp · L142

## CODING_PRINCIPLES.md

Lines 1–10: header (file scope, card schema).

### Core Principles

- A shared name lives in the module whose scope matches the name… — Does this name's scope reach beyond… — [user] · 0 · exp · L13
- Take a hot-path saving of about 1% when the edit is local, low… — Is this about 1% of one frame or of… — [user] · 1 · exp · L14
- Driver logic for an edge case goes in only when the case is… — Is this case confirmed (board run… — [user] · 1 · exp · L15
- Before writing or rewriting code on the board's per-frame path… — Am I writing or restructuring a… — [user] · 2 · exp · L16
- Student docstrings show correct sample code with a short… — Would a student copy-paste this… — [user] · 1 · exp · L17
- A code example in a docstring sits between Markdown code fences… — does a docstring contain sample… — [user] · 1 · exp · L18
- Type hints name the accepted types; no bare object — Is this parameter object or an… — [user] · 0 · exp · L19
- Teaching-library waits use asyncio.sleep_ms when the duration is… — Is this wait allowed to yield, and… — [project] · 3 · exp · L20
- A similar component uses the existing API shape — is this the display's render / show… — [user] · 4 · est · L21
- A chat clarification of a line also lands beside that line — Would a later reader ask the same… — [user] · 1 · exp · L22
- A comment describes the code as it is — Does this sentence describe behavior… — [user] · 2 · exp · L23
- When finishing a half-written comment, finish the author's… — What does the reader need after this… — [user] · 2 · exp · L24
- Source describes what the file does… — Is this sentence about behavior the… — [user] · 3 · est · L25
- Provide a correctness argument alongside every non-trivial… — Is the step from version A to… — [universal] · 2 · exp · L26
- Clarity debt accrues as per-reader tax… — Over this code's expected lifetime… — [universal] · 1 · exp · L27
- Primitive convenience is justified only when the marginal cost… — Of this primitive's expected… — [universal] · 1 · exp · L28
- Library primitives do not bake convenience operations into their… — Does every caller pay this… — [user] · 3 · exp · L29
- Strict input validation on cold call sites is free insurance — human/startup cadence? Discrete or… — [universal] · 2 · est · L30
- Runtime-validate numeric and enum-like values… — Is this parameter a number, an… — [user] · 0 · exp · L31
- Split docstring audiences: public docstrings address a student… — would a capable student need this… — [user] · 3 · exp · L32
- A named binding implies a degree of freedom… — If I assigned this binding another… — [user] · 1 · exp · L33
- Code uses the symbols its docstring defines… — Does the docstring name quantities… — [user] · 1 · exp · L34
- Test design follows the bug taxonomy, not line coverage — for each plausible bug class… — [universal] · 4 · est · L35
- Custom pattern strings render one grid row per source line… — Is this pattern string written as… — [project] · 1 · est · L36
- Structure milestone/stage test scripts additively, not… — Does this stage's script re-exercise… — [user] · 1 · est · L37
- Test docstrings state what the test covers and how it proceeds — If I only had this docstring, would… — [user] · 2 · est · L38
- Library and test code do not embed absolute host filesystem paths — Would this path break if the folder… — [user] · 1 · est · L39
- Immutable defaults go directly in the signature — Is the default value mutable? — [universal] · 1 · est · L40
- Function and method docstrings should be self-contained — Can a reader with only this… — [user] · 7 · est · L41
- Cross-runtime citations require a grounding note — Which of the three runtimes am I… — [user] · 3 · est · L42
- When localizing a bug in a pipeline, instrument stages before… — would a 20-line probe settle what I… — [universal] · 1 · exp · L43
- Public object descriptions should describe public contract, not… — is this detail needed for correct… — [user] · 5 · est · L44
- Docstring quality triage is multi-axis… — I've fixed the axis I noticed… — [user] · 5 · est · L45
- A lower-level (building-block) method's docstring says what it… — does the docstring name callers or… — [user] · 4 · exp · L46
- Name a significant quantity by what it is, not by its variable… — Is this function, parameter or… — [user] · 0 · exp · L47
- Validate user-supplied numbers with an exact type test (type(v)… — Am I about to write isinstance(v… — [user] · 0 · exp · L48
- In docstrings, comments and error messages drop filler words… — Does this sentence read the same… — [user] · 0 · exp · L49
- Order docstrings typical-case-first, special/edge-case-second — Does this docstring lead with the… — [user] · 2 · exp · L50
- Document magic constants honestly… — Does this docstring/comment present… — [user] · 1 · exp · L51
- Validate symmetrically across paired transformations — does this function have a… — [universal] · 1 · est · L52
- Type-annotate public function signatures… — can every parameter and return be a… — [user] · 2 · est · L53
- PEP 585 subscript syntax (Type[X]) is for annotation contexts… — Am I writing Something[X](...)? Is… — [user] · 1 · exp · L54
- Decompose procedural logic into small, self-contained helpers — What invariant does this block… — [universal] · 1 · exp · L55
- Comments and documentation target 120–140 characters per line… — does this wrap point read naturally… — [user] · 1 · est · L56
- Student-facing APIs of the CircuitPython teaching stack stay… — after a board swap, would student… — [project] · 1 · exp · L57
- Retain reviewed algorithms with localized edits… — Is this a geometry/pin/font hook, or… — [project] · 2 · exp · L58
- On MCU targets, prefer addition (accumulation) over… — can a loop-body multiply become one… — [user] · 1 · exp · L59
- Disambiguate a parameter name reused across sibling methods for… — do two methods callers compare side… — [user] · 2 · est · L60
- Prefer f-strings over str.format()/% for string formatting in… — plain f'…{expr}…', or one of the… — [user] · 1 · est · L61
- Avoid frequent use of -- (double-hyphen dash) in human-facing… — human or AI reader? If human, does… — [user] · 3 · est · L62
- State the affirmative fact directly… — if I delete the "not X" / "rather… — [user] · 2 · est · L63
- A helper becomes a method only if its body actually reads or… — does the body reference… — [universal] · 1 · est · L64
- Separate build-time policy computation from runtime business… — policy or genuine runtime input?… — [universal] · 1 · est · L65
- An edge follows the same formula as the common case — Is this edge a value of the same… — [user] · 1 · exp · L66
- Never place an inline trailing comment on a line that a naive… — does this line's parser strip… — [user] · 1 · est · L67
- A teaching-library example shows each core case as a named… — does the example use a construct the… — [user] · 2 · exp · L68
- Do not make a frequent operation pay to spare an infrequent one — Does this change add work on the… — [user] · 1 · exp · L69
- A composite owns its parts' lifecycle: any operation that ends a… — Can this method on a part release a… — [user] · 1 · exp · L70
- A test substitution stays off the user-facing signature — If this parameter disappeared, would… — [user] · 5 · est · L71
- Library code carries no logic that exists only for tests… — Would this line, branch, getattr… — [user] · 1 · est · L72
- A trivial wrapper does not repeat a check its callee already makes — Is this body a one-call composition… — [user] · 0 · exp · L73
- Duplicated rules and checks live in one function… — Do two functions check or parse the… — [user] · 1 · exp · L74
- Device-specific rules live in a device-specific class… — does this rule hold for every user… — [user] · 1 · exp · L75
- An evidence reference in code names the file it points into, not… — Does this comment cite a conclusion… — [user] · 1 · exp · L76
- Hoist loop-invariant checks out of loops by specializing the loop — Does this loop condition or body… — [user] · 0 · exp · L77
- A module constant is documented by a docstring on the line below… — does a constant of a module or class… — [user] · 1 · exp · L78
- A correctness-critical invariant is held by the design, not by… — To check this invariant, must I… — [universal] · 2 · est · L79
