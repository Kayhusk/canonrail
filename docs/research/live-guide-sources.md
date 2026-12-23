# Live tool-guide source audit

This file records the external sources behind [Live tool guides](../../skills/canonrail/references/live-guides.md) and its review step in CanonRail.

Quoted text is preserved verbatim. Each entry states what the wording supports and what remains a CanonRail or project choice.

## Exact source wording

### L01 - Anthropic Claude Code memory and built-in prompt audit

**Source class:** Anthropic product documentation.

**Sources:** <https://code.claude.com/docs/en/memory.md> and <https://code.claude.com/docs/en/skills.md>

> To have Claude check your instruction files for outdated or conflicting content, run `/doctor prompt-audit` in a session. Claude looks for problems such as instructions written for older models, references to files or commands that don't exist, and files that contradict each other. You get a report of findings with proposed edits, and nothing in your files changes until you ask Claude to apply them.

> By default, Claude reads `AGENTS.md` only when you have no `CLAUDE.md` in your working directory or above it. Here's which of your files count for that check:

> Run `/skill-doctor` to see what each of your skills costs and how often it gets used, so you can decide which ones to turn off.

**Supports:** Running Claude Code's built-in audit commands first, returning proposals instead of automatic edits, and linking directly to live official pages for `CLAUDE.md`, `AGENTS.md` fallback behavior, and skills.

**Does not decide:** CanonRail install support for Claude Code (which remains deferred), copied vendor guidance inside CanonRail, or behavior in Codex or Google tools.

### L02 - OpenAI Codex AGENTS.md discovery and limits

**Source class:** OpenAI product documentation.

**Source:** <https://learn.chatgpt.com/docs/agent-configuration/agents-md.md>

> Codex skips empty files and stops adding files once the combined size reaches the limit defined by `project_doc_max_bytes` (32 KiB by default). For details on these knobs, see [Project instructions discovery](https://learn.chatgpt.com/docs/config-file/config-advanced#project-instructions-discovery). Raise the limit or split instructions across nested directories when you hit the cap.

> If your repository already uses a different filename (for example `TEAM_GUIDE.md`), add it to the fallback list so Codex treats it like an instructions file.

> Now Codex checks each directory in this order: `AGENTS.override.md`, `AGENTS.md`, `TEAM_GUIDE.md`, `.agents.md`. Filenames not on this list are ignored for instruction discovery. The larger byte limit allows more combined guidance before truncation.

**Supports:** Pointing Codex reviews to the live `AGENTS.md` discovery page and checking actual local configuration (`project_doc_max_bytes`, `project_doc_fallback_filenames`) before proposing changes based on defaults.

**Does not decide:** A single size limit for every project, whether a project should raise the limit or split files, or non-Codex tool behavior.

### L03 - OpenAI Codex command rules

**Source class:** OpenAI product documentation.

**Source:** <https://learn.chatgpt.com/docs/agent-configuration/rules.md>

> then Codex parses it (using tree-sitter) and splits it into individual commands before applying your rules.

> Even if you allow `pattern=["git", "add"]`, Codex won't automatically allow `git add . && rm -rf /` because it evaluates `rm -rf /` separately.

> then Codex doesn't try to interpret or split it.

The same page explains that Codex splits plain-word chains joined by `&&`, `||`, `;`, or `|`, and does not split scripts containing redirection, substitutions, environment variables, wildcards, or control flow.

**Supports:** Pointing Codex instruction reviews to the live `.rules` page so reviewers check shell-command guidance against Codex's actual splitting behavior instead of another tool's workaround.

**Does not decide:** Project command policy, approval rules, or whether a project uses `.rules` files.

### L04 - OpenAI latest model and Codex prompting guidance

**Source class:** OpenAI product documentation.

**Sources:** <https://developers.openai.com/api/docs/guides/latest-model.md> and <https://learn.chatgpt.com/guides/prompting-gpt-6-2-astra.md>

> Start with your existing prompt. Try removing broad instructions about formatting, coding style, and frontend design one at a time. For example, if your app needs a one-line status update, remove any instruction to always include a summary and next steps. Keep the conventions, design requirements, and output formats your application relies on.

> Use [`AGENTS.md`](https://learn.chatgpt.com/docs/agent-configuration/agents-md) for project requirements and conventions that Codex can’t infer from the code, tests, or docs. Include a workflow when the project depends on it. Leave routine decisions about how to do the work to Codex.

> When several agents share the machine, ask each to consider how many builds or tests it needs to run at once and to leave CPU and memory available for other work where possible. Give a demanding job room to use the full machine when it needs it. When wrapping up, have each agent stop the background jobs it started and remove the temporary files it created once they’re no longer needed.

**Supports:** Linking to OpenAI's stable latest-model guide and current Codex model guide for pruning stale formatting rules one at a time and reviewing multi-agent shared-machine conventions.

**Does not decide:** Copying model-specific prose into CanonRail, automatic edits without testing cuts, or replacing a project's chosen conventions.

### L05 - Google Antigravity rules and Gemini CLI GEMINI.md

**Source class:** Google product documentation.

**Sources:** <https://antigravity.google/docs/rules.md> and <https://raw.githubusercontent.com/google-gemini/gemini-cli/main/docs/cli/gemini-md.md>

> **Rule vs. Skill**: Write a **rule** for _constraints and invariants_ (for example, “Always use `zod` for validation” or “Never import `internal/` across packages”). Write a **[skill](/docs/skills)** for _multi-step workflows_ (for example, “How to run database migrations”).

> Antigravity discovers rules in two scopes: your workspace, including parent folders up to the repository root, and your global configuration. Rules are **cumulative** rather than replacement-based: Antigravity combines all the rules it finds into the prompt.

> 1.  **24 KB (`24,000` bytes) per-file limit**: Antigravity truncates any single rule file that exceeds 24,000 bytes (after expanding `@[label](path)` includes).

> 2.  **20,000-token aggregate rules budget**: All active global and `always_on` rules share a 20,000-token budget separate from the customization budget (plugins such as skills and MCP). If the total exceeds 20,000 tokens, Antigravity automatically demotes the largest rule files from inline text to lightweight pointers (`- <path>: <description>`), allowing the agent to read them on demand.

> While `GEMINI.md` is the default filename, you can configure this in your
> `settings.json` file. To specify a different name or a list of names, use the
> `context.fileName` property.

**Supports:** Linking Google Antigravity and Gemini CLI reviews to their live rule, skill, prompting, and `GEMINI.md` pages, and verifying actual local settings (`context.fileName`, rule budgets) before proposing edits.

**Does not decide:** CanonRail install targets for Antigravity or Gemini CLI, copied vendor guidance, or automatic rewriting of instruction files.

## Admission record

This addition follows the [admission rule](foundation-sources.md#admission-rule).
It adds one pointer-only reference and one short review step, leaves Claude Code install support deferred, and adds no script, hook, daemon, MCP server, or dependency.

| Admission item | Record |
| --- | --- |
| Current sources and exact wording | L01 through L05 above, plus S07 and S16 in [foundation-sources.md](foundation-sources.md). |
| Supported claim | Tool limits, command splitting, fallback settings, and built-in audits live in current vendor docs and need verification against the actual setup before proposing edits. |
| What sources do not decide | CanonRail install targets, copied vendor prose, automatic file edits, or change-detection automation. |
| Smallest CanonRail change | One pointer-only page (`skills/canonrail/references/live-guides.md`) plus one short step in `SKILL.md` and `agent-instructions.md`. |
| Paired pass and fail examples | `live-guides.md` includes `Verified proposal against actual setup` (pass) and `Unverified default assumption` (fail by skipping the setup check). |
| Acceptance check | `python -m unittest discover -s tests -v` and `npx --yes @mdsmith/cli@0.54.0 check .`. |
