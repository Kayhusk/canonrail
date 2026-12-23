# Live tool guides

Check an instruction file (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, or tool rules) against current tool behavior.
This page holds links only. Do not copy vendor advice into project instructions or CanonRail contracts.

## Procedure

1. Identify the tool or tools the repository uses, and check which instruction files the tool actually loaded in this session. Skip unused vendors.
2. Run a built-in instruction audit first when the active tool has one (in Claude Code: `/doctor prompt-audit` or `/claude-api prompt-audit`, and `/skill-doctor`).
3. Open only the live pages for the active tool below. Open an `llms.txt` index when checking for new or renamed model guides.
4. Check every finding against the actual repository and tool setup before proposing it (real limits, fallback names, rule files, existing files, tool version).
   If a settings file cannot be read, report it as "not checked"; never assume the default and never work around the block.
   Drop any finding that does not hold on that setup.
5. Return proposals only, citing the line, live link, and what improves. Do not edit files automatically. After an approved cut, run project checks on a real task.

## Anthropic (Claude Code and Claude models)

Run `/doctor prompt-audit` (or `/claude-api prompt-audit`) and `/skill-doctor` in Claude Code before reading external pages.

- [Memory and instructions](https://code.claude.com/docs/en/memory.md): `CLAUDE.md`, `AGENTS.md` fallback conditions, `.claude/rules/`, imports, and `/doctor prompt-audit`.
- [Claude Code best practices](https://code.claude.com/docs/en/best-practices.md): keeping instructions short, scoping rules, and separating prose from hooks and skills.
- [Claude Code skills](https://code.claude.com/docs/en/skills.md): skill metadata budgets, on-demand loading, and `/skill-doctor`.
- [Claude prompting guide](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices.md): current model links and migration notes.
- Discovery indexes: [Claude Code index](https://code.claude.com/docs/llms.txt) and [Claude Platform index](https://platform.claude.com/llms.txt).

## OpenAI (Codex and OpenAI models)

- [Codex AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md.md): discovery order, `project_doc_max_bytes`, `project_doc_fallback_filenames`, `AGENTS.override.md`.
- [Codex command rules](https://learn.chatgpt.com/docs/agent-configuration/rules.md): Starlark `.rules` and how Codex splits or blocks compound shell commands.
- [Latest model guide](https://developers.openai.com/api/docs/guides/latest-model.md): current flagship model pointer and pruning broad formatting or style rules.
- [Codex customization](https://learn.chatgpt.com/docs/customization/overview.md): dividing rules across `AGENTS.md`, skills, MCP, and subagents, and when to update `AGENTS.md`.
- Discovery index (model-specific guides and renamed pages): [Codex docs index](https://learn.chatgpt.com/docs/llms.txt).

## Google (Antigravity and Gemini CLI)

### Antigravity

- [Antigravity rules](https://antigravity.google/docs/rules.md): `AGENTS.md`, `GEMINI.md`, `.agents/rules/*.md` triggers, `@` includes, and size or token budgets.
- [Antigravity skills](https://antigravity.google/docs/skills.md): `SKILL.md` metadata, triggers, token budgets, and rule versus skill boundaries.
- Discovery index: [Antigravity docs index](https://antigravity.google/llms.txt).

### Gemini CLI

- [Gemini CLI GEMINI.md](https://raw.githubusercontent.com/google-gemini/gemini-cli/main/docs/cli/gemini-md.md): context hierarchy, `@file` imports, `/memory`, and `context.fileName`.

## Review examples

Each paired example changes only whether the reviewer checked findings against the actual setup.

### Verified proposal against actual setup

A Codex repository has a 40 KiB `AGENTS.md`.
The reviewer reads the live OpenAI guides and notes two points: the 32 KiB default cap and Starlark `.rules` command splitting.
Next, the reviewer checks the local setup.
The config already sets `project_doc_max_bytes = 65536`, so the 40 KiB file fits and the reviewer drops the size warning.
The reviewer proposes only one verified fix: the file forbids chaining plain commands with `&&`, even though Codex splits plain chains.
That proposal cites the exact line and live link.

### Unverified default assumption

Use the same 40 KiB `AGENTS.md` and live guides, but skip checking the local config.
Proposing to cut the file below the 32 KiB default cap omits the setup check.
Reject that proposal until the reviewer inspects `project_doc_max_bytes` in the actual setup.
