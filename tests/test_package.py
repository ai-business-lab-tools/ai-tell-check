from __future__ import annotations

import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).parents[1]
SKILL = ROOT / "skills" / "ai-tell-check"


class PublicPackageTest(unittest.TestCase):
    def test_required_files_exist(self) -> None:
        required = (
            ROOT / ".codex-plugin" / "plugin.json",
            ROOT / "LICENSE",
            ROOT / "README.md",
            ROOT / "THIRD_PARTY_NOTICES.md",
            SKILL / "SKILL.md",
            SKILL / "agents" / "openai.yaml",
            SKILL / "eval.md",
            SKILL / "references" / "patterns.md",
            SKILL / "scripts" / "scan_ai_tells.py",
        )
        self.assertEqual([str(path) for path in required if not path.is_file()], [])

    def test_skill_name_matches_directory(self) -> None:
        contents = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        match = re.search(r"^name:\s*([^\n]+)$", contents, re.MULTILINE)
        self.assertIsNotNone(match)
        self.assertEqual(match.group(1).strip(), SKILL.name)

    def test_readme_lists_all_catalog_tells_in_order(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        catalog = (SKILL / "references" / "patterns.md").read_text(encoding="utf-8")
        public_names = re.findall(r"^\d+\. \*\*(.+?)\*\*", readme, re.MULTILINE)
        catalog_entries = re.findall(r"^### (\d+)\. (.+)$", catalog, re.MULTILINE)
        self.assertEqual([int(number) for number, _ in catalog_entries], list(range(1, 30)))
        self.assertEqual(public_names, [name for _, name in catalog_entries])

    def test_public_package_has_no_private_paths(self) -> None:
        forbidden = (
            "/" + "Users/",
            "Obsidian" + " Vault",
            "Michael" + "'s prose",
            "Michael" + "’s prose",
            "The vault" + " remains the authoring source",
        )
        text_suffixes = {".json", ".md", ".py", ".txt", ".yaml", ".yml"}
        for path in ROOT.rglob("*"):
            if path.is_file() and path.suffix in text_suffixes and ".git" not in path.parts:
                text = path.read_text(encoding="utf-8")
                for needle in forbidden:
                    self.assertNotIn(needle, text, f"{needle!r} found in {path.relative_to(ROOT)}")

    def test_versions_and_repository_match(self) -> None:
        manifest = json.loads((ROOT / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8"))
        skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        version = re.search(r'^\s+version:\s+"([^"]+)"$', skill, re.MULTILINE)
        self.assertIsNotNone(version)
        self.assertEqual(manifest["version"], version.group(1))
        self.assertEqual(
            manifest["repository"],
            "https://github.com/ai-business-lab-tools/ai-tell-check",
        )

    def test_third_party_license_is_preserved(self) -> None:
        notice = (ROOT / "THIRD_PARTY_NOTICES.md").read_text(encoding="utf-8")
        self.assertIn("Copyright (c) 2026 Peter Yang", notice)
        self.assertIn("Permission is hereby granted", notice)


if __name__ == "__main__":
    unittest.main()
