import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MCP_URL = "https://api.voygr.tech/places/mcp"
# The folder submitted to the Claude plugin directory. It must hold only the
# file types the directory accepts from unverified organizations.
DIRECTORY_PLUGIN = ROOT / "plugins/prospecting"
DIRECTORY_ALLOWED_SUFFIXES = {".md", ".txt", ".json", ".yaml", ".yml",
                              ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico"}
DIRECTORY_REFUSED_NAMES = {"claude.md", "claude.local.md", "agents.md"}
TEXT_SUFFIXES = {".md", ".txt", ".json", ".yaml", ".yml"}


def section(text, heading):
    """Return the body of a `## ` section, up to the next `## ` heading."""
    text = text.replace("\r\n", "\n")
    assert heading + "\n" in text, f"missing section {heading!r}"
    body = text.split(heading + "\n", 1)[1]
    match = re.search(r"^## ", body, re.MULTILINE)
    return body[:match.start()] if match else body


class TestPluginPackaging(unittest.TestCase):
    def test_claude_and_codex_connect_to_places_mcp(self):
        for manifest in ("plugins/prospecting/.claude-plugin/plugin.json",
                         ".codex-plugin/plugin.json"):
            with self.subTest(manifest=manifest):
                data = json.loads((ROOT / manifest).read_text())
                self.assertEqual(data["mcpServers"],
                                 {"places": {"type": "http", "url": MCP_URL}})

    def test_package_versions_match(self):
        manifests = (
            "plugins/prospecting/.claude-plugin/plugin.json",
            ".codex-plugin/plugin.json",
            ".claude-plugin/marketplace.json",
            "server.json",
        )
        versions = []
        for manifest in manifests:
            data = json.loads((ROOT / manifest).read_text())
            versions.append(data["plugins"][0]["version"] if "plugins" in data else data["version"])
        self.assertEqual(len(set(versions)), 1)
        for skill_path in ("skills/prospecting/SKILL.md",
                           "plugins/prospecting/skills/prospecting/SKILL.md"):
            with self.subTest(skill=skill_path):
                skill = (ROOT / skill_path).read_text()
                skill_version = re.search(r'^  version: "([^"]+)"$', skill, re.MULTILINE)
                self.assertIsNotNone(skill_version)
                self.assertEqual(skill_version.group(1), versions[0])

    def test_marketplace_installs_directory_plugin(self):
        marketplace = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        self.assertEqual(marketplace["plugins"][0]["source"], "./plugins/prospecting")
        manifest = json.loads(
            (DIRECTORY_PLUGIN / ".claude-plugin/plugin.json").read_text())
        self.assertEqual(manifest["skills"], ["./skills/prospecting"])
        self.assertTrue((DIRECTORY_PLUGIN / manifest["icon"]).is_file())

    def test_icon_copies_match(self):
        self.assertEqual((ROOT / "assets/icon.png").read_bytes(),
                         (DIRECTORY_PLUGIN / ".claude-plugin/icon.png").read_bytes())

    def test_directory_plugin_has_only_allowed_files(self):
        files = [p for p in DIRECTORY_PLUGIN.rglob("*") if p.is_file()]
        self.assertTrue(files)
        for path in files:
            rel = path.relative_to(DIRECTORY_PLUGIN)
            with self.subTest(path=str(rel)):
                self.assertIn(path.suffix.lower(), DIRECTORY_ALLOWED_SUFFIXES)
                self.assertNotIn(path.name.lower(), DIRECTORY_REFUSED_NAMES)
                self.assertNotIn(".claude/rules", rel.as_posix())

    def test_directory_plugin_reads_no_local_credentials(self):
        # The directory refuses plugins that read keys from the user's machine;
        # this plugin authenticates through MCP browser sign-in only.
        pattern = re.compile(r"VOYGR_API_KEY|PLACECALL_API_KEY|X-API-Key|\$[A-Z_]{3,}|\bexport\s+[A-Z_]+=")
        for path in DIRECTORY_PLUGIN.rglob("*"):
            if path.is_file() and path.suffix.lower() in TEXT_SUFFIXES:
                with self.subTest(path=str(path.relative_to(DIRECTORY_PLUGIN))):
                    self.assertIsNone(pattern.search(path.read_text()))

    def test_directory_plugin_text_has_no_commands_or_web_addresses(self):
        # The directory refuses commands, install steps and web addresses in
        # plugin text. Web addresses may stay in the top-level README and in
        # link fields of plugin.json; install steps and commands may not.
        address = re.compile(r"https?://|www\.|\b[\w.-]+@[\w-]+\.\w+|\b[\w-]+\.(?:tech|com|dev|io|net|org)\b")
        command = re.compile(r"(?<![\w`])/(?:mcp|plugin)\b|\binstall|\bdownload|\bnpm\b|\bcurl\b|\$[A-Z_]{2,}|\.json\b|```", re.IGNORECASE)
        skill = (DIRECTORY_PLUGIN / "skills/prospecting/SKILL.md").read_text()
        readme = (DIRECTORY_PLUGIN / "README.md").read_text()
        manifest = json.loads((DIRECTORY_PLUGIN / ".claude-plugin/plugin.json").read_text())
        with self.subTest(file="SKILL.md"):
            self.assertIsNone(address.search(skill))
            self.assertIsNone(command.search(skill))
        with self.subTest(file="README.md"):
            self.assertIsNone(command.search(readme))
        with self.subTest(file="plugin.json description"):
            self.assertIsNone(address.search(manifest["description"]))
            self.assertIsNone(command.search(manifest["description"]))

    def test_directory_readme_states_data_and_model_disclosures(self):
        # The directory refuses listings that return named people's contacts
        # without sources, legal basis and opt-out, or that do not say which
        # other AI model writes the answers.
        readme = (DIRECTORY_PLUGIN / "README.md").read_text()
        for item in ("publicly available sources", "legitimate interest",
                     "support@voygr.tech", "privacy-policy", "third-party AI models",
                     "currently run by"):
            with self.subTest(item=item):
                self.assertIn(item, readme)

    def test_directory_skill_matches_root_mcp_workflow(self):
        root = (ROOT / "skills/prospecting/SKILL.md").read_text()
        plugin = (DIRECTORY_PLUGIN / "skills/prospecting/SKILL.md").read_text()
        root_steps = section(root, "## Connected plugin: MCP tools")
        root_steps = root_steps[root_steps.index("1. Use `places_areas`"):]
        self.assertEqual(section(plugin, "## Workflow").strip(), root_steps.strip())
        # The intro differs: the root skill points at its API-key money rules.
        shortlist = "## Qualified prospect shortlist"
        first_step = "1. Ask for the geography"
        self.assertEqual(section(plugin, shortlist).split(first_step, 1)[1],
                         section(root, shortlist).split(first_step, 1)[1])
        for field in ("name", "description"):
            with self.subTest(field=field):
                line = re.compile(rf"^{field}: .*$", re.MULTILINE)
                self.assertEqual(line.search(plugin).group(0), line.search(root).group(0))

    def test_install_instructions_include_plugin_and_browser_login(self):
        readme = (ROOT / "README.md").read_text()
        for command in (
            "/plugin marketplace add voygr-tech/prospecting",
            "/plugin install prospecting@prospecting",
            "codex plugin marketplace add voygr-tech/prospecting",
            "codex plugin add prospecting@prospecting",
            "select `plugin:prospecting:places`",
            "codex mcp login places",
        ):
            with self.subTest(command=command):
                self.assertIn(command, readme)

    def test_skill_describes_mcp_path_and_confirmation(self):
        skill = (ROOT / "skills/prospecting/SKILL.md").read_text()
        for item in ("places_count", "places_find", "places_fill", "places_rows",
                     "places_export", "confirm_token", "needs_confirmation"):
            with self.subTest(item=item):
                self.assertIn(item, skill)
        self.assertIn(MCP_URL, skill)

    def test_skill_covers_qualified_shortlist_workflow(self):
        skill = (ROOT / "skills/prospecting/SKILL.md").read_text()
        for item in (
            "## Qualified prospect shortlist",
            "fit criteria",
            "daily assistant spend limit",
            "original answer",
            "abstained",
            "review queue",
            "random sample",
            "SiPhox",
        ):
            with self.subTest(item=item):
                self.assertIn(item, skill)

    def test_readme_has_mcp_only_shortlist_prompt(self):
        readme = (ROOT / "README.md").read_text()
        for item in (
            "## Build a qualified shortlist",
            "count and preview",
            "fresh fill quote",
            "original answers",
            "review queue",
            "Do not start a paid action until I approve",
        ):
            with self.subTest(item=item):
                self.assertIn(item, readme)


if __name__ == "__main__":
    unittest.main()
