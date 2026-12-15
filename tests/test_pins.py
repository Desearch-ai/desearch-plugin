import json
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
PIN = re.compile(r"desearch-mcp-server@(\d+\.\d+\.\d+)")


def launcher_pin():
    with open(ROOT / "mcp.json", encoding="utf-8") as f:
        args = json.load(f)["mcpServers"]["desearch"]["args"]
    return PIN.fullmatch(args[-1]).group(1)


class PinTests(unittest.TestCase):
    def test_readme_names_the_launched_version(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertEqual(set(PIN.findall(readme)), {launcher_pin()})

    def test_shared_skills_do_not_pin_a_local_launcher(self):
        for path in sorted((ROOT / "skills").glob("*/SKILL.md")):
            with self.subTest(skill=path.parent.name):
                self.assertNotRegex(path.read_text(encoding="utf-8"), PIN)

    def test_each_skill_folder_matches_its_name(self):
        for path in sorted((ROOT / "skills").glob("*/SKILL.md")):
            with self.subTest(skill=path.parent.name):
                head = path.read_text(encoding="utf-8").split("---")[1]
                self.assertIn("name: " + path.parent.name + "\n", head)


if __name__ == "__main__":
    unittest.main()
