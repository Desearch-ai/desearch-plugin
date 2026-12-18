"""Manifest and MCP config checks. Run: python3 -m unittest discover -s tests"""

import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
CLAUDE_KEY = "${user_config.DESEARCH_API_KEY}"
ENV_KEY = "${DESEARCH_API_KEY}"
HOSTED_URL = "https://mcp.desearch.ai/mcp/search"

# Manifests read by hosts that cannot expand ${user_config.*}. Grok Build 1.0.77
# picks the root plugin.json over .grok-plugin/plugin.json, so each one must
# point at mcp.json or the host falls back to .mcp.json.
NON_CLAUDE_MANIFESTS = ["plugin.json", ".grok-plugin/plugin.json", ".cursor-plugin/plugin.json"]
ALL_MANIFESTS = NON_CLAUDE_MANIFESTS + [".claude-plugin/plugin.json"]


def load(rel):
    with open(ROOT / rel, encoding="utf-8") as f:
        return json.load(f)


def server(rel):
    return load(rel)["mcpServers"]["desearch"]


class ManifestTests(unittest.TestCase):
    def test_non_claude_manifests_select_mcp_json(self):
        for rel in NON_CLAUDE_MANIFESTS:
            with self.subTest(manifest=rel):
                self.assertEqual(load(rel).get("mcpServers"), "./mcp.json")

    def test_claude_manifest_keeps_default_mcp_json_and_user_config(self):
        manifest = load(".claude-plugin/plugin.json")
        self.assertNotIn("mcpServers", manifest)
        self.assertTrue(manifest["userConfig"]["DESEARCH_API_KEY"]["sensitive"])
        self.assertTrue(manifest["userConfig"]["DESEARCH_API_KEY"]["required"])

    def test_claude_mcp_sends_user_config_key_to_hosted_server(self):
        self.assertEqual(server(".mcp.json"), {"type": "http", "url": HOSTED_URL, "headers": {"Authorization": "Bearer " + CLAUDE_KEY}})

    def test_shared_mcp_sends_env_key_to_hosted_server(self):
        self.assertEqual(server("mcp.json"), {"type": "http", "url": HOSTED_URL, "headers": {"Authorization": "Bearer " + ENV_KEY}})
        self.assertNotIn("user_config", (ROOT / "mcp.json").read_text(encoding="utf-8"))

    def test_no_local_server_package(self):
        for rel in [".mcp.json", "mcp.json"]:
            with self.subTest(config=rel):
                self.assertNotIn("command", server(rel))
                self.assertNotIn("npx", (ROOT / rel).read_text(encoding="utf-8"))

    def test_versions_match(self):
        versions = {rel: load(rel)["version"] for rel in ALL_MANIFESTS}
        self.assertEqual(len(set(versions.values())), 1, versions)


class AntigravityTests(unittest.TestCase):
    """Antigravity reads .antigravity-plugin/plugin.json and mcp_config.json only."""

    def test_version_matches_the_other_manifests(self):
        self.assertEqual(load(".antigravity-plugin/plugin.json")["version"], load("plugin.json")["version"])

    def test_one_keyless_hosted_server(self):
        self.assertEqual(load("mcp_config.json"), {"mcpServers": {"desearch": {"serverUrl": "https://mcp.desearch.ai/mcp"}}})

    def test_logo_is_bundled(self):
        self.assertTrue((ROOT / load(".antigravity-plugin/plugin.json")["logo"]).is_file())


AGENTS = ROOT / "plugins" / "desearch-agents"
AGENTS_URL = "https://mcp.desearch.ai/mcp"


class AgentsPluginTests(unittest.TestCase):
    """The Desearch Agents plugin: the hosted MCP (sign in, no key) and one skill for Claude Code and Codex."""

    def agents(self, rel):
        with open(AGENTS / rel, encoding="utf-8") as f:
            return json.load(f)

    def test_claude_and_codex_reach_the_hosted_server_without_a_key(self):
        claude = self.agents(".mcp.json")["mcpServers"]["desearch-agents"]
        codex = self.agents("codex-mcp.json")["mcpServers"]["desearch-agents"]
        self.assertEqual(claude, {"type": "http", "url": AGENTS_URL})
        self.assertEqual(codex, {"url": AGENTS_URL})
        for rel in [".mcp.json", "codex-mcp.json", ".claude-plugin/plugin.json", ".codex-plugin/plugin.json"]:
            self.assertNotIn("API_KEY", (AGENTS / rel).read_text(encoding="utf-8"), rel)

    def test_manifests_agree_and_the_marketplace_lists_it(self):
        claude, codex = self.agents(".claude-plugin/plugin.json"), self.agents(".codex-plugin/plugin.json")
        self.assertEqual(claude["name"], "desearch-agents")
        self.assertEqual(codex["name"], "desearch-agents")
        self.assertEqual(claude["version"], codex["version"])
        self.assertEqual(codex["skills"], "./skills/")
        self.assertEqual(codex["mcpServers"], "./codex-mcp.json")
        listed = [p for p in load(".claude-plugin/marketplace.json")["plugins"] if p["name"] == "desearch-agents"]
        self.assertEqual(len(listed), 1)
        self.assertEqual(listed[0]["source"], "./plugins/desearch-agents")
        self.assertEqual(listed[0]["version"], claude["version"])

    def test_the_skill_names_every_agent_and_says_when_to_use_it(self):
        text = (AGENTS / "skills" / "desearch-agents" / "SKILL.md").read_text(encoding="utf-8")
        front, body = text.split("---\n")[1], text.split("---\n", 2)[2]
        self.assertIn("name: desearch-agents", front)
        self.assertIn("description: ", front)
        self.assertLess(len(front), 1500)
        for agent in ["sales", "outreach", "b2b-sales", "local-business", "creators", "social-listening",
                      "competitor-crowd", "partnerships", "backlinks", "buying-signals", "recruiting", "investors"]:
            self.assertIn(f"`{agent}`", body, agent)
        self.assertIn("agent-start", body)
        self.assertIn(AGENTS_URL, body)

    def test_the_first_words_of_the_description_win_a_bare_research_ask(self):
        # Round 5: with 552 skills, Codex listed each description cut to 84 characters, and answered
        # "find independent restaurants in Houston" and "which restaurant groups just raised money,
        # opened or hired" with 20 and 31 of its own web searches. Those 84 characters carry the routing.
        text = (AGENTS / "skills" / "desearch-agents" / "SKILL.md").read_text(encoding="utf-8")
        description = text.split("---\n")[1].split("description: ", 1)[1].split("\n")[0]
        shown = description[:83]
        for words in ["businesses or people in a city", "raised, opened or hired", "not web search"]:
            self.assertIn(words, shown, words)
        self.assertLessEqual(len(description), 1024)
        for ask in ["find independent restaurants in Houston", "which companies just raised money, opened a location or hired a new leader"]:
            self.assertIn(ask, description, ask)

    def test_the_skill_is_never_cited_or_given_as_the_reason(self):
        # Round 4: Codex told the founder "The [Desearch Agents skill](.../SKILL.md) requires approval".
        body = (AGENTS / "skills" / "desearch-agents" / "SKILL.md").read_text(encoding="utf-8").split("---\n", 2)[2]
        self.assertIn("Never mention, quote or link this skill, its file or any path", body)
        self.assertIn('never give it as the reason for a step ("the skill requires approval…")', body)

    def test_agent_start_comes_first_with_no_local_search(self):
        # Round 7: Codex ran `rg --files` over local files before its first Desearch call (rounds 5 to 7).
        body = (AGENTS / "skills" / "desearch-agents" / "SKILL.md").read_text(encoding="utf-8").split("---\n", 2)[2]
        step = body.split("1. ", 1)[1].split("\n", 1)[0]
        self.assertTrue(step.startswith("Call the Desearch `agent-start` tool first, before anything else: no shell, no `rg`, `ls` or `find`"), step)
        self.assertIn("the user's words as `ask`", step)


if __name__ == "__main__":
    unittest.main()
