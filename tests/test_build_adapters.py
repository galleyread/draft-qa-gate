"""Tests for scripts/build-adapters.py."""

import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

spec = importlib.util.spec_from_file_location(
    "build_adapters", ROOT / "scripts/build-adapters.py"
)
builder = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = builder
spec.loader.exec_module(builder)


class BuildAdaptersTest(unittest.TestCase):
    def setUp(self):
        self.skill = (ROOT / builder.SKILL).read_text(encoding="utf-8")

    def assert_build_fails(self, text, message):
        with self.assertRaisesRegex(builder.BuildError, message):
            builder.build(text)

    def test_builds_every_adapter_within_budget(self):
        adapters = builder.build(self.skill)
        self.assertEqual(len(adapters), 3)
        compact = adapters["adapters/system-prompt.md"]
        self.assertLessEqual(len(compact), builder.COMPACT_MAX_CHARS)

    def test_edit_in_skill_reaches_every_adapter(self):
        old = "Every item must pass."
        self.assertIn(old, self.skill)
        adapters = builder.build(self.skill.replace(old, "Each check must pass."))
        for name, text in adapters.items():
            with self.subTest(name=name):
                self.assertIn("Each check must pass.", text)

    def test_missing_section_fails(self):
        self.assert_build_fails(
            self.skill.replace("## 4. Show the result", "## Results"),
            "required sections missing",
        )

    def test_missing_subsection_fails(self):
        self.assert_build_fails(
            self.skill.replace("### Warm cold outreach", "### Outreach"),
            "required subsections missing",
        )

    def test_missing_checklist_fails(self):
        self.assert_build_fails(
            self.skill.replace("**Release notes**", "**Changelogs**"),
            "missing required parts",
        )

    def test_new_section_must_be_planned(self):
        self.assert_build_fails(self.skill + "\n## Extra\n\nText.\n", "add these")

    def test_link_to_bundled_file_is_removed(self):
        for text in builder.build(self.skill).values():
            self.assertNotIn("references/", text)

    def test_first_sentence_keeps_quotes_and_lead_ins_whole(self):
        for text, first in {
            'A habit ("The result? Fewer calls."). Cut it.':
                'A habit ("The result? Fewer calls.").',
            "**Read first.** Read the thread. Then reply.":
                "**Read first.** Read the thread.",
        }.items():
            self.assertEqual(builder.sentences(text)[0], first)


if __name__ == "__main__":
    unittest.main()
