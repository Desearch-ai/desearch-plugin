import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent

# The plugin offers four things: Web Search, Extract, People Search, Company Search.
SKILLS = {"desearch", "desearch-people-search", "desearch-company-search"}
# Tools and words the plugin's texts must not offer.
OUT = [r"\bai-search\b", r"\bx-search\b", r"\bweb-search\b", r"\bweb-links-search\b", r"\bweb-crawl\b",
       r"\bx-[a-z-]+\b", r"\bmonitor-[a-z-]+\b", r"`balance`", r"AI [Ss]earch", r"X search",
       r"[Mm]onitors?\b", r"\bnpx\b", r"desearch-mcp-server@"]
TEXTS = ["plugin.json", ".antigravity-plugin/plugin.json", ".grok-plugin/plugin.json", ".cursor-plugin/plugin.json", ".claude-plugin/plugin.json",
         "marketplace/grok-marketplace-entry.json"]


class FourToolTests(unittest.TestCase):
    """Skills, manifests and the Grok entry name only Web Search, Extract, People Search and Company Search."""

    def test_only_the_four_skills_ship(self):
        self.assertEqual({p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")}, SKILLS)

    def test_each_skill_folder_matches_its_name(self):
        for path in sorted((ROOT / "skills").glob("*/SKILL.md")):
            with self.subTest(skill=path.parent.name):
                head = path.read_text(encoding="utf-8").split("---")[1]
                self.assertIn("name: " + path.parent.name + "\n", head)

    def test_texts_offer_nothing_outside_the_four(self):
        paths = TEXTS + [str(p.relative_to(ROOT)) for p in sorted((ROOT / "skills").glob("*/SKILL.md"))]
        for rel in paths:
            text = (ROOT / rel).read_text(encoding="utf-8")
            for pattern in OUT:
                with self.subTest(file=rel, pattern=pattern):
                    self.assertIsNone(re.search(pattern, text))


if __name__ == "__main__":
    unittest.main()
