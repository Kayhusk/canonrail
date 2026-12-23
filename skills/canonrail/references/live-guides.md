# Live tool guides

Use this page when checking an instruction file (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, or tool rules) against current tool behavior.
This page holds links only. Do not copy vendor advice into project instructions or CanonRail contracts.

## Procedure

1. Identify the tool or tools the repository uses. Skip vendors the project does not target.
2. Run a built-in instruction audit first when the active tool has one.
   In Claude Code, run `/doctor prompt-audit` (or `/claude-api prompt-audit`) and `/skill-doctor`.
3. Open only the live guide pages for the active tool from the lists below.
   Open a discovery index (`llms.txt`) only when checking for new or renamed model guides.
4. Check every finding against the actual repository and local tool setup before proposing it.
   Check real settings (byte limits, fallback filenames, rule files), existing instruction files, and the tool version.
   Drop any finding that does not hold on that setup.
5. Return proposals only.
   Cite the line in the file, the live guide link, and what improves.
   Do not edit files automatically, and test each proposed cut before keeping it.

## Anthropic (Claude Code and Claude models)

Run `/doctor prompt-audit` (or `/claude-api prompt-audit`) and `/skill-doctor` in Claude Code before reading external pages.

- [Memory and instructions](https://code.claude.com/docs/en/memory.md): `CLAUDE.md`, `AGENTS.md` fallback conditions, `.claude/rules/`, imports, and `/doctor prompt-audit`.
- [Claude Code best practices](https://code.claude.com/docs/en/best-practices.md): keeping instructions short, scoping rules, and separating prose from hooks and skills.
- [Claude Code skills](https://code.claude.com/docs/en/skills.md): skill metadata budgets, on-demand loading, and `/skill-doctor`.
- [Claude prompting guide](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices.md): current model links and migration notes.
- Discovery indexes (for new or renamed guides): [Claude Code index](https://code.claude.com/docs/llms.txt) and [Claude Platform index](https://platform.claude.com/llms.txt).

## OpenAI (Codex and OpenAI models)

Codex has no built-in instruction audit command; open these pages directly.

- [Codex AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md.md): discovery order, `project_doc_max_bytes`, `project_doc_fallback_filenames`, `AGENTS.override.md`.
- [Codex command rules](https://learn.chatgpt.com/docs/agent-configuration/rules.md): Starlark `.rules` and how Codex splits or blocks compound shell commands.
- [Latest model guide](https://developers.openai.com/api/docs/guides/latest-model.md): flagship model pointer and pruning broad formatting or style rules.
- [Codex customization](https://learn.chatgpt.com/docs/customization/overview.md): dividing rules across `AGENTS.md`, skills, MCP, and subagents, and when to update `AGENTS.md`.
- [Prompting GPT-6.2 in Codex](https://learn.chatgpt.com/guides/prompting-gpt-6-2-astra.md): keeping `AGENTS.md` lean and shared-machine build and cleanup guidance.
- Discovery index (for new or renamed model guides): [Codex docs index](https://learn.chatgpt.com/docs/llms.txt).

## Google (Antigravity and Gemini CLI)

Antigravity and Gemini CLI have no built-in instruction audit command; open these pages directly.

- [Antigravity rules](https://antigravity.google/docs/rules.md): `AGENTS.md`, `GEMINI.md`, `.agents/rules/*.md` triggers, `@` includes, and size or token budgets.
- [Antigravity skills](https://antigravity.google/docs/skills.md): `SKILL.md` metadata, triggers, token budgets, and rule versus skill boundaries.
- [Antigravity prompting](https://antigravity.google/docs/learn/prompting.md): layering workspace rules, global rules, skills, and runnable checks.
- [Gemini CLI GEMINI.md](https://raw.githubusercontent.com/google-gemini/gemini-cli/main/docs/cli/gemini-md.md): context hierarchy, `@file` imports, `/memory`, and `context.fileName`.
- Discovery index (for new or renamed guides): [Antigravity docs index](https://antigravity.google/llms.txt).

## Review examples

Each paired example changes only whether the reviewer checked candidate findings against the actual setup.

### Verified proposal against actual setup

A Codex repository has a 28 KiB `AGENTS.md`.
The reviewer reads the live OpenAI guides and notes two rules: the 32 KiB default cap and Starlark `.rules` command splitting.
Next, the reviewer inspects the local setup.
The config already sets `project_doc_max_bytes = 65536`, so the reviewer drops the size warning.
The reviewer proposes only the verified fix where the file gives another tool's shell limit, citing the line and live link.

### Unverified default assumption

Use the same repository and live guides, but skip checking the local config.
Proposing to cut the file to fit the 32 KiB default cap fails this rule.
Flag the proposal as unverified against the actual setup before editing the file.
