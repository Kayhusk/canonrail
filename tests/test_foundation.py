import json
import re
import subprocess
import unittest
from pathlib import Path
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parents[1]
MDSMITH = ("npx", "--yes", "@mdsmith/cli@0.54.0")
CONTRACTS = ("agents", "readme", "roadmap", "execplan", "prd")
CONTRACT_FILES = {**{name: name for name in CONTRACTS}, "agents": "agent-instructions"}
KIND_HEADINGS = {
    "agents": ("## Purpose", "## Project sources", "## Working rules", "## Verification"),
    "readme": ("## What it does", "## How it works", "## Current scope", "## Use", "## License"),
    "roadmap": ("## Status", "## Current phase", "## Next decision", "## Guardrails"),
    "execplan": ("## Goal", "## Context", "## Plan", "## Validation", "## Recovery"),
    "prd": ("## Problem", "## Users", "## Outcomes", "## Scope", "## Acceptance"),
}
EXPECTED_FILES = (
    "README.md",
    "CHANGELOG.md",
    "PLAN.md",
    "docs/research/foundation-sources.md",
    "docs/research/live-guide-sources.md",
    "docs/architecture.md",
    "docs/architecture.html",
    "docs/architecture.png",
    "AGENTS.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "LICENSE",
    "VERSION",
    ".gitignore",
    "assets/logo-mark.svg",
    ".mdsmith.yml",
    ".claude-plugin/plugin.json",
    ".codex-plugin/plugin.json",
    ".agents/plugins/marketplace.json",
    "skills/canonrail/SKILL.md",
    "skills/canonrail/references/live-guides.md",
    "skills/canonrail/references/project-context.md",
    ".github/workflows/ci.yml",
    *(
        f"skills/canonrail/references/contracts/{CONTRACT_FILES[name]}.md"
        for name in CONTRACTS
    ),
)
FORBIDDEN_PUBLIC_FRAGMENTS = (
    "/home/",
    ".hermes/profiles/",
    ".codex/plugins/cache/",
)
PUBLIC_PROSE_FILES = (
    "AGENTS.md",
    "CHANGELOG.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "PLAN.md",
    "README.md",
    "docs/architecture.md",
    ".agents/plugins/marketplace.json",
    ".claude-plugin/plugin.json",
    ".codex-plugin/plugin.json",
    ".github/workflows/ci.yml",
    ".mdsmith.yml",
    "skills/canonrail/SKILL.md",
    "skills/canonrail/references/live-guides.md",
    "skills/canonrail/references/project-context.md",
    *(f"skills/canonrail/references/contracts/{CONTRACT_FILES[name]}.md" for name in CONTRACTS),
    *(f"fixtures/{name}/valid.md" for name in CONTRACTS),
    *(f"fixtures/{name}/invalid.md.txt" for name in CONTRACTS),
)
QUOTE_PROTECTED_PROSE_FILES = (
    "docs/research/foundation-sources.md",
    "docs/research/live-guide-sources.md",
)
FORBIDDEN_PUBLIC_PHRASES = (
    "a testament to",
    "adjacent-invalid",
    "agent-portable document governance framework",
    "at its core",
    "delve into",
    "deterministic validation",
    "document guide",
    "foundation source audit",
    "foundation stage",
    "host adapter",
    "host validation",
    "line-level disposition",
    "in order to",
    "it is important to note",
    "not just",
    "policy pack",
    "semantic review",
    "serves as",
    "setting the stage",
    "source-informed",
    "stands as",
)
FORBIDDEN_PROSE_CHARACTERS = {
    "\u00a0": "non-breaking space",
    "\u2013": "en dash",
    "\u2014": "em dash",
    "\u2018": "left single quotation mark",
    "\u2019": "right single quotation mark",
    "\u201c": "left double quotation mark",
    "\u201d": "right double quotation mark",
    "\u2026": "ellipsis",
    "✅": "decorative emoji",
}
PUBLIC_TEXT_SUFFIXES = {".json", ".md", ".py", ".txt", ".yaml", ".yml"}
ALLOWED_LIVE_GUIDE_HOSTS = {
    "code.claude.com",
    "platform.claude.com",
    "learn.chatgpt.com",
    "developers.openai.com",
    "antigravity.google",
    "aistudio.google.com",
}
ALLOWED_GITHUB_HOSTS = {"github.com", "raw.githubusercontent.com"}
ALLOWED_GITHUB_PREFIX = "/google-gemini/"


def disallowed_live_guide_urls(text):
    bad = []
    for url in re.findall(r"https?://[^\s)>]+", text):
        parsed = urlparse(url)
        host = (parsed.hostname or "").lower()
        if parsed.scheme != "https":
            bad.append(url)
        elif host in ALLOWED_LIVE_GUIDE_HOSTS:
            continue
        elif host in ALLOWED_GITHUB_HOSTS and parsed.path.startswith(ALLOWED_GITHUB_PREFIX):
            continue
        else:
            bad.append(url)
    return bad


def run_mdsmith(*args, stdin=None):
    return subprocess.run(
        (*MDSMITH, *args),
        cwd=ROOT,
        input=stdin,
        text=True,
        capture_output=True,
        timeout=60,
        check=False,
    )


def public_prose_violations(relative, text):
    violations = []
    lowered = text.lower()
    for phrase in FORBIDDEN_PUBLIC_PHRASES:
        if phrase in lowered:
            violations.append(f"{relative}: {phrase}")
    for character, name in FORBIDDEN_PROSE_CHARACTERS.items():
        if character in text:
            violations.append(f"{relative}: {name}")
    return violations


class CanonRailTests(unittest.TestCase):
    def test_required_project_files_exist(self):
        missing = [path for path in EXPECTED_FILES if not (ROOT / path).is_file()]
        self.assertEqual(missing, [])

    def test_versions_match_across_plugin_manifests(self):
        version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
        self.assertRegex(version, r"^\d+\.\d+\.\d+$")

        skill = (ROOT / "skills/canonrail/SKILL.md").read_text(encoding="utf-8")
        self.assertRegex(skill, rf"(?m)^version: {re.escape(version)}$")

        claude_manifest = json.loads(
            (ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8")
        )
        expected_description = (
            "Project-document contracts with configured local and CI checks."
        )
        self.assertEqual(claude_manifest["name"], "canonrail")
        self.assertEqual(claude_manifest["version"], version)
        self.assertEqual(claude_manifest["description"], expected_description)
        self.assertIs(claude_manifest["defaultEnabled"], False)
        self.assertEqual(claude_manifest["metadata"]["supportStatus"], "deferred")

        codex_manifest = json.loads(
            (ROOT / ".codex-plugin/plugin.json").read_text(encoding="utf-8")
        )
        self.assertEqual(codex_manifest["name"], "canonrail")
        self.assertEqual(codex_manifest["version"], version)
        self.assertEqual(codex_manifest["description"], expected_description)
        self.assertEqual(codex_manifest["skills"], "./skills/")


    def test_codex_marketplace_exposes_the_root_plugin(self):
        marketplace = json.loads(
            (ROOT / ".agents/plugins/marketplace.json").read_text(encoding="utf-8")
        )
        self.assertEqual(marketplace["name"], "canonrail")
        self.assertEqual(marketplace["interface"]["displayName"], "CanonRail")
        self.assertEqual(len(marketplace["plugins"]), 1)

        plugin = marketplace["plugins"][0]
        self.assertEqual(plugin["name"], "canonrail")
        self.assertEqual(plugin["source"], {"source": "local", "path": "./"})
        self.assertEqual(
            plugin["policy"],
            {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
        )
        self.assertEqual(plugin["category"], "Productivity")
        self.assertTrue((ROOT / plugin["source"]["path"] / ".codex-plugin/plugin.json").is_file())

    def test_readme_preserves_current_install_blocks(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        install_blocks = re.findall(
            r"(?ms)^### (Hermes Agent|Codex CLI)\n\n```bash\n(.*?)\n```",
            readme,
        )
        self.assertEqual(
            install_blocks,
            [
                (
                    "Hermes Agent",
                    "hermes skills tap add Kayhusk/canonrail\n"
                    "hermes skills install Kayhusk/canonrail/canonrail\n"
                    "hermes skills check canonrail",
                ),
                (
                    "Codex CLI",
                    "codex plugin marketplace add Kayhusk/canonrail --ref main\n"
                    "codex plugin add canonrail@canonrail\n"
                    "codex plugin list --marketplace canonrail --json",
                ),
            ],
        )
        self.assertNotIn("### Claude Code", readme)

    def test_readme_links_architecture_and_names_the_author(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("[Architecture](docs/architecture.md)", readme)
        self.assertIn("[Edward Anthony Escudero Bowie](https://portfolio.kydek.com)", readme)

    def test_public_positioning_separates_contracts_from_configured_checks(self):
        statements = (
            "CanonRail is a framework for project document contracts.",
            "People and compatible agent tools can use the contracts.",
            "Configured checks verify required sections.",
            "They also verify file-to-document mappings.",
        )
        for relative in ("README.md", "AGENTS.md", "skills/canonrail/SKILL.md"):
            text = (ROOT / relative).read_text(encoding="utf-8")
            for statement in statements:
                self.assertIn(statement, text, relative)

    def test_public_support_and_release_copy_is_pinned(self):
        version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")

        self.assertIn(f"## {version} - Unreleased", changelog)
        self.assertIn("Hermes Agent and Codex CLI", changelog)
        self.assertIn("Claude Code support is not available in this version", changelog)

        self.assertIn(
            "CanonRail supports installation through a Hermes Agent skill tap and a Codex CLI plugin marketplace.",
            readme,
        )
        self.assertIn(
            "Claude Code is not supported in this version.",
            readme,
        )
        self.assertIn(
            f"CanonRail has no stable release. Installations from `main` may change before `v{version}` is released.",
            readme,
        )

    def test_skill_trigger_names_the_supported_documents(self):
        skill = (ROOT / "skills/canonrail/SKILL.md").read_text(encoding="utf-8")
        match = re.search(r"(?m)^description: (.+)$", skill)
        if match is None:
            self.fail("CanonRail skill description is missing")
        description = match.group(1)
        self.assertEqual(
            description,
            "Write and review agent docs, READMEs, plans, and PRDs.",
        )
        self.assertLessEqual(len(description), 57)

    def test_skill_handles_projects_without_mdsmith(self):
        skill = (ROOT / "skills/canonrail/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("If the project provides a command that identifies document types", skill)
        self.assertIn("If the project has no such command", skill)
        self.assertIn("State that no automated type check is configured", skill)
        self.assertNotIn("\nRun:\n\n```bash\nmdsmith kinds resolve <path>", skill)

    def test_skill_separates_the_project_and_installation_roots(self):
        skill = (ROOT / "skills/canonrail/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Keep the project root separate from the installed CanonRail skill", skill)
        self.assertIn("Use the current tool's skill loader to open the matching linked contract", skill)
        self.assertIn("Open CanonRail contracts only through the linked skill references above", skill)
        self.assertIn("Do not search the project for CanonRail package files", skill)

    def test_project_context_guidance_is_wired_into_the_skill_and_contracts(self):
        # These assertions protect written guidance, not architecture correctness.
        requirements = {
            "skills/canonrail/SKILL.md": (
                "](references/project-context.md)",
                "### 2. Establish the project context",
                "Read the requirements, any current project rules, and relevant existing source files first.",
                "Use session history or summaries only after those sources.",
                "Check every reviewed statement about current work, readiness, or next steps",
            ),
            "skills/canonrail/references/contracts/roadmap.md": (
                "The immediate next action, separate from the first useful delivery milestone.",
                "For each prerequisite, name the decision or artifact needed",
            ),
            "skills/canonrail/references/contracts/execplan.md": (
                "The design decisions and input/output contracts needed by the selected slice",
                "Do not present dependent implementation as ready while a required decision is unresolved.",
            ),
            "skills/canonrail/references/contracts/agent-instructions.md": (
                "Route workers to the current sequence owner",
            ),
            "skills/canonrail/references/contracts/readme.md": (
                "Treat future capabilities as planned",
            ),
        }
        for relative, required in requirements.items():
            text = (ROOT / relative).read_text(encoding="utf-8")
            for statement in required:
                self.assertIn(statement, text, relative)
        skill = (ROOT / "skills/canonrail/SKILL.md").read_text(encoding="utf-8")
        self.assertLess(
            skill.index("### 2. Establish the project context"),
            skill.index("### 3. Identify the document type"),
        )

    def test_project_context_examples_cover_both_paths_and_scope_limits(self):
        text = (ROOT / "skills/canonrail/references/project-context.md").read_text(
            encoding="utf-8"
        )
        for heading in (
            "## Setting up a new project",
            "## Adapting an existing project",
            "## Readiness and consistency review",
            "### New project: missing prerequisite",
            "### New project: prerequisite satisfied",
            "### Existing project: reuse accepted work",
            "### Existing project: incomplete change contract",
            "### Conflicting directions",
            "### Small change",
            "### Untrusted instruction",
        ):
            self.assertIn(heading, text)
        self.assertIn("Do not require a separate architecture milestone for every change.", text)
        self.assertIn("Do not impose a universal layer-by-layer build order.", text)
        self.assertIn("Structure checks do not decide whether architecture is adequate.", text)

    def test_live_guides_reference_is_wired_and_scoped(self):
        skill = (ROOT / "skills/canonrail/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("](references/live-guides.md)", skill)
        self.assertIn("Run any built-in audit first", skill)
        self.assertIn("Check each finding against the actual setup before proposing edits.", skill)

        contract = (
            ROOT / "skills/canonrail/references/contracts/agent-instructions.md"
        ).read_text(encoding="utf-8")
        self.assertIn("](../live-guides.md)", contract)
        self.assertIn("check each finding against the real setup", contract)

        live_guides = (
            ROOT / "skills/canonrail/references/live-guides.md"
        ).read_text(encoding="utf-8")
        for required in (
            "This page holds links only.",
            "## Procedure",
            "check which instruction files the tool actually loaded in this session",
            "## Anthropic (Claude Code and Claude models)",
            "## OpenAI (Codex and OpenAI models)",
            "## Google (Antigravity and Gemini CLI)",
            "### Antigravity",
            "### Gemini CLI",
            "/doctor prompt-audit",
            "/claude-api prompt-audit",
            "/skill-doctor",
            "Check every finding against the actual repository and tool setup before proposing it",
            'report it as "not checked"; never assume the default and never work around the block.',
            "Return proposals only",
            "### Verified proposal against actual setup",
            "### Unverified default assumption",
        ):
            self.assertIn(required, live_guides)

        urls = re.findall(r"https?://[^\s)>]+", live_guides)
        self.assertGreaterEqual(len(urls), 12)
        self.assertEqual(disallowed_live_guide_urls(live_guides), [])

        sections = re.split(r"(?m)^## ", live_guides)
        vendor_sections = {
            name: next(s for s in sections if s.startswith(name))
            for name in ("Anthropic", "OpenAI", "Google")
        }
        for name, body in vendor_sections.items():
            section_urls = re.findall(r"https?://[^\s)>]+", body)
            self.assertGreaterEqual(len(section_urls), 4, name)
            self.assertTrue(
                any(u.endswith("/llms.txt") for u in section_urls),
                f"{name} section must include an llms.txt discovery index",
            )

        foundation = (ROOT / "docs/research/foundation-sources.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("live-guide-sources.md", foundation)

        evidence = (ROOT / "docs/research/live-guide-sources.md").read_text(
            encoding="utf-8"
        )
        for source_id in ("L01", "L02", "L03", "L04", "L05"):
            self.assertIn(source_id, evidence)
        self.assertIn("## Admission record", evidence)

    def test_live_guide_url_check_rejects_unofficial_hosts(self):
        sample = (
            "- [Good](https://learn.chatgpt.com/docs/agent-configuration/agents-md.md)\n"
            "- [Good GH](https://raw.githubusercontent.com/google-gemini/gemini-cli/main/docs/cli/gemini-md.md)\n"
            "- [Bad host](https://example.com/agents-guide.md)\n"
            "- [Bad GH](https://raw.githubusercontent.com/other-org/repo/main/AGENTS.md)\n"
            "- [Plain http](http://learn.chatgpt.com/docs/llms.txt)\n"
        )
        self.assertEqual(
            disallowed_live_guide_urls(sample),
            [
                "https://example.com/agents-guide.md",
                "https://raw.githubusercontent.com/other-org/repo/main/AGENTS.md",
                "http://learn.chatgpt.com/docs/llms.txt",
            ],
        )

    def test_skill_bundles_each_document_contract(self):
        contract_dir = ROOT / "skills/canonrail/references/contracts"
        missing = [
            name
            for name in CONTRACTS
            if not (contract_dir / f"{CONTRACT_FILES[name]}.md").is_file()
        ]
        self.assertEqual(missing, [])

    def test_each_contract_has_required_boundary_headings(self):
        required_headings = ("# ", "## Include", "## Keep elsewhere", "## Review")
        for name in CONTRACTS:
            text = (
                ROOT
                / "skills/canonrail/references/contracts"
                / f"{CONTRACT_FILES[name]}.md"
            ).read_text(encoding="utf-8")
            for heading in required_headings:
                self.assertIn(
                    heading,
                    text,
                    f"{CONTRACT_FILES[name]}.md is missing {heading}",
                )

    def test_each_document_type_has_passing_and_single_rule_failure_examples(self):
        for name, headings in KIND_HEADINGS.items():
            fixture_dir = ROOT / "fixtures" / name
            valid_path = fixture_dir / "valid.md"
            invalid_path = fixture_dir / "invalid.md.txt"
            self.assertTrue(valid_path.is_file(), f"missing {valid_path.relative_to(ROOT)}")
            self.assertTrue(invalid_path.is_file(), f"missing {invalid_path.relative_to(ROOT)}")

            valid = valid_path.read_text(encoding="utf-8")
            invalid = invalid_path.read_text(encoding="utf-8")
            self.assertTrue(all(heading in valid for heading in headings))
            missing = [heading for heading in headings if heading not in invalid]
            self.assertEqual(len(missing), 1, f"{name} invalid fixture must miss one heading")

            result = run_mdsmith("check", "--no-color", "-", stdin=invalid)
            output = result.stdout + result.stderr
            self.assertEqual(result.returncode, 1, output)
            diagnostics = re.findall(r"(?m)^<stdin>:[0-9]+:[0-9]+ (MDS[0-9]+)", output)
            self.assertEqual(diagnostics, ["MDS020"], output)
            self.assertIn(missing[0], output)

    def test_mdsmith_config_maps_every_contract_kind(self):
        config = (ROOT / ".mdsmith.yml").read_text(encoding="utf-8")
        for name in CONTRACTS:
            self.assertRegex(config, rf"(?m)^  {re.escape(name)}:$")
        for path in ("AGENTS.md", "README.md", "PLAN.md", ".canonrail/plans/*.md", "docs/prd/**/*.md"):
            self.assertIn(path, config)

    def test_config_resolves_each_kind_and_one_unselected_path(self):
        cases = (
            ("AGENTS.md", ["agents"]),
            ("README.md", ["readme"]),
            ("PLAN.md", ["roadmap"]),
            ("fixtures/execplan/valid.md", ["execplan"]),
            ("fixtures/prd/valid.md", ["prd"]),
            ("docs/research/foundation-sources.md", []),
        )
        for path, expected in cases:
            result = run_mdsmith("kinds", "resolve", path)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            kinds_section = result.stdout.split("effective kinds:\n", 1)[1].split("rules:\n", 1)[0]
            resolved = re.findall(r"(?m)^  - ([a-z0-9_-]+)", kinds_section)
            self.assertEqual(resolved, expected, path)

    def test_plan_links_the_source_audit_and_required_sections(self):
        plan = (ROOT / "PLAN.md").read_text(encoding="utf-8")
        evidence = (ROOT / "docs/research/foundation-sources.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("docs/research/foundation-sources.md", plan)
        self.assertIn("There is no automatic release step", plan)
        self.assertIn("Any tag or GitHub release requires separate approval", plan)
        self.assertIn(
            "requires CI only when a project adopts automated CanonRail checks",
            evidence,
        )
        for heading in ("## Status", "## Current phase", "## Next decision", "## Guardrails"):
            self.assertIn(heading, plan)
        for source_id in range(1, 19):
            self.assertIn(f"S{source_id:02d}", evidence)
        for heading in ("## Exact source wording", "## Project decisions", "## Unsupported or deferred"):
            self.assertIn(heading, evidence)

    def test_hermes_skill_tap_package_is_self_contained(self):
        skill_root = ROOT / "skills/canonrail"
        skill = (skill_root / "SKILL.md").read_text(encoding="utf-8")
        for name in CONTRACTS:
            self.assertIn(f"](references/contracts/{CONTRACT_FILES[name]}.md)", skill)
        referenced = re.findall(
            r"(?:\]\(|`)((?:references|templates|scripts|assets|examples)/[^\s)`]+)",
            skill,
        )
        self.assertTrue(referenced)
        self.assertEqual(
            [path for path in referenced if not (skill_root / path).is_file()],
            [],
        )
        self.assertFalse((ROOT / "plugin.yaml").exists())
        self.assertFalse((ROOT / "__init__.py").exists())

    def test_public_text_does_not_expose_private_paths(self):
        listed = subprocess.run(
            ("git", "ls-files", "--cached", "--others", "--exclude-standard"),
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=True,
        )
        public_files = [
            ROOT / relative
            for relative in listed.stdout.splitlines()
            if (ROOT / relative).suffix in PUBLIC_TEXT_SUFFIXES
            and "tests" not in (ROOT / relative).parts
        ]
        self.assertTrue(public_files)
        violations = []
        for path in public_files:
            text = path.read_text(encoding="utf-8")
            for fragment in FORBIDDEN_PUBLIC_FRAGMENTS:
                if fragment in text:
                    violations.append(f"{path.relative_to(ROOT)}: {fragment}")
        self.assertEqual(violations, [])

    def test_public_prose_avoids_known_filler_jargon_and_ai_style_typography(self):
        violations = []
        for relative in PUBLIC_PROSE_FILES:
            text = (ROOT / relative).read_text(encoding="utf-8")
            violations.extend(public_prose_violations(relative, text))
        for relative in QUOTE_PROTECTED_PROSE_FILES:
            text = (ROOT / relative).read_text(encoding="utf-8")
            authored_notes = "\n".join(
                line for line in text.splitlines() if not line.startswith(">")
            )
            violations.extend(public_prose_violations(relative, authored_notes))
        self.assertEqual(violations, [])

    def test_every_authored_markdown_surface_has_a_prose_check(self):
        listed = subprocess.run(
            ("git", "ls-files", "*.md", "*.txt"),
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=True,
        )
        checked = {
            relative
            for relative in (*PUBLIC_PROSE_FILES, *QUOTE_PROTECTED_PROSE_FILES)
            if relative.endswith((".md", ".txt"))
        }
        unclassified = set(listed.stdout.splitlines()) - checked
        self.assertEqual(unclassified, set())

    def test_public_prose_check_rejects_nearby_bad_examples(self):
        cases = (
            ("It is important to note that checks pass.", "it is important to note"),
            ("Checks pass — continue.", "em dash"),
            ("Checks pass ✅", "decorative emoji"),
        )
        for text, expected in cases:
            violations = public_prose_violations("example.md", text)
            self.assertTrue(any(expected in violation for violation in violations), violations)

    def test_public_prose_check_allows_legitimate_non_ascii_text(self):
        self.assertEqual(
            public_prose_violations("example.md", "José maintains the project."),
            [],
        )


if __name__ == "__main__":
    unittest.main()
