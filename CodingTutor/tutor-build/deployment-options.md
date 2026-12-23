# Deployment options: how Claude Code can load the Tutor

Holds: the Claude Code mechanisms that can package and load the Tutor in a student's VS Code, as documented and as tested. Read
when: designing the Tutor's install, startup or record layout (`architecture.md`, `setup-proposal.md`). Docs read 2026-12-23
(Claude Code 2.1.285); docs root `https://code.claude.com/docs/en/`, page names below are relative to it. "Tested" = run headless
in a sandbox folder outside every workspace on 2026-12-23; "docs" = stated in the docs, not tested.

## Summary

- **Ship the Tutor core as a plugin** (skills, hooks, agents in one folder, enabled per workspace). Tested: a plugin's
  SessionStart hook injects the startup text and a student roster; its skills run as `/tutor:wake <nickname>` and as `/wake`.
  A plugin loads only where it is enabled, so the plugin folder can sit in this repository without loading into development
  sessions (no `CLAUDE.md` or `.claude/` in the repo).
- **Keep student data in a separate local workspace** that the student opens in VS Code; it enables the plugin and holds the
  record folders. Updating the checkout updates the core; the workspace stays untouched (DI-1, DI-5).
- **Instructions are context, not enforcement.** CLAUDE.md and injected text are followed, not guaranteed. A PreToolUse hook is
  the one deterministic gate (it can deny or ask even in bypass mode), useful for installs and deletions; deny rules are not a
  security boundary, which matches DI-14 (trust, no defences against a determined student).

## Mechanisms

| Mechanism | What it does | Facts that matter for the Tutor | Source |
|---|---|---|---|
| `CLAUDE.md` | memory file loaded as context | Loaded from the working directory and every directory above it, concatenated. A `CLAUDE.md` in a **subdirectory loads on demand** once Claude reads or edits a file there (the auto-load hazard). Delivered "as a user message after the system prompt"; target under 200 lines. Project-root file survives `/compact`; subdirectory files reload only when touched again. `@path` imports, relative to the importing file, max depth 4. | `memory.md` |
| `.claude/rules/*.md` | rules, optionally path-scoped | Without `paths:` loaded at launch; with `paths:` loaded when Read/Write/Edit touches a matching file. | `memory.md` |
| Auto memory | Claude's own notes per project | On by default, stored under the user's Claude config folder, outside the workspace. Off per project with `"autoMemoryEnabled": false`. | `memory.md` |
| Skills | `/name` commands and model-invoked procedures | `skills/<name>/SKILL.md` with frontmatter (`description`, `argument-hint`, `disable-model-invocation`, `allowed-tools`, ...); `$ARGUMENTS`, `$0`; can run bundled scripts. Skills in a nested `.claude/skills` load on demand like nested `CLAUDE.md`. Tested: project skill and plugin skill with an argument. | `skills.md` |
| Hooks | commands run on events | SessionStart (matchers `startup`, `resume`, `clear`, `compact`): stdout becomes context; it cannot block, so a broken hook fails open. Output over about 10,000 characters is saved to a file and reaches the model only as a 2 KB preview; several hook commands each under the limit all arrive in full (tested 2026-12-23 with CLI 2.1.285, plain and JSON `additionalContext` alike). PreToolUse: `permissionDecision` deny or ask, effective in every permission mode. Stop: exit 2 continues the turn (overridden after 8 blocks in a row). Tested: SessionStart from project settings and from a plugin. | `hooks.md`, `hooks-guide.md` |
| Subagents | separate contexts with their own prompt | `agents/*.md`; a subagent gets the CLAUDE.md hierarchy but not the conversation. | `sub-agents.md` |
| Output styles | replace the coding section of the system prompt | Without `keep-coding-instructions: true` the coding instructions are dropped; tone and format only, no guarantee of behaviour. | `output-styles.md` |
| Settings | permissions, hooks, env | Scopes managed > local > project > user; lists merge. `auto` and `bypassPermissions` cannot be set from project settings. Managed settings (macOS `/Library/Application Support/ClaudeCode/`) are the only lock a parent could set. | `settings.md`, `permissions.md`, `managed-settings.md` |
| Plugins | bundle of skills, agents, hooks, MCP, output styles | Manifest `.claude-plugin/plugin.json`; installed from a local marketplace folder or a git repository (`/plugin marketplace add`, `claude plugin install name@marketplace --scope project`), or per session with `--plugin-dir`. No `CLAUDE.md` component: startup text goes through a SessionStart hook reading `${CLAUDE_PLUGIN_ROOT}`. A plugin runs code with the user's privileges. | `plugins/overview.md`, `plugins/install.md` |

## VS Code extension

The extension bundles its own Claude Code and shares settings, hooks and conversation history with the CLI (`vs-code-settings.md`);
`/` opens a menu with commands, skills, memory, hooks and plugins. Conversations start in auto mode by default from v2.1.283
(`vs-code.md`). Not yet tested in the extension: that plugin skills and the SessionStart hook behave there as in the CLI.

## Headless testing (tested)

`claude -p "<message>" --setting-sources project --plugin-dir <plugin> --output-format json < /dev/null` from inside the test
workspace runs a cold session: it loads the workspace's project settings and the plugin, and excludes the developer's own
user-level `CLAUDE.md`, settings and skills (without `--setting-sources project` the user-level `CLAUDE.md` is loaded). The JSON
result carries `session_id`; `--resume <id>` continues the same conversation, so a second agent can play the student turn by
turn. `--bare` would isolate further but needs an API key instead of the subscription login.

## Open (test before relying on it)

1. Plugin skills and SessionStart hook in the VS Code chat panel.
2. Whether a Bash deny or ask rule reliably catches installs (`pip`, `brew`, `npm`, via `python -m pip`); the PreToolUse hook is
   the stronger option.
3. Who controls settings on a student's machine (STATE open question 1): only managed settings bind a student who edits files.
