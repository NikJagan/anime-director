import re
import unittest
from unittest.mock import patch

import studio


class Departments(unittest.TestCase):
    def test_team(self):
        self.assertEqual(len(studio.ROLES), 21)
        self.assertEqual(len(studio.DEPARTMENTS), 6)
        workers = [role for key in studio.DEPARTMENTS for role in studio.department_team(key)]
        self.assertEqual(len(workers), 16)
        self.assertEqual(set(workers) | set(studio.GATES), set(studio.ROLES))
        self.assertTrue(set(workers).isdisjoint(studio.GATES))
        for key, job in studio.OWNERSHIP.items():
            self.assertIn(job["owner"], studio.department_team(key))
            self.assertIn(studio.DEPARTMENTS[key], studio.organization())
            self.assertIn(job["delivery"], studio.organization_chart())

    def test_public_guides_follow_team_and_director_decisions(self):
        front = studio.readme()
        self.assertEqual(front.count("```mermaid"), 2)
        for job in studio.OWNERSHIP.values():
            self.assertIn(studio.label(job["owner"]), front)
            self.assertIn(job["delivery"], front)
        detail = studio.charts()
        for stage in studio.PIPELINE:
            self.assertTrue(stage["director"].strip())
            self.assertIn(stage["director"], detail)
        for path in ("AGENTS.md", "skills/anime-director/SKILL.md", "docs/first-run.md"):
            self.assertIn("director-loop.md", (studio.ROOT / path).read_text(encoding="utf-8"))

    def test_director_procedures_have_working_local_links(self):
        root = studio.ROOT
        pages = [root / "README.md", root / "AGENTS.md", *root.glob("docs/*.md"),
                 root / "skills/anime-director/SKILL.md", *(root / studio.PAGES).rglob("*.md")]
        for page in pages:
            for link in re.findall(r"\]\(([^)\n]+)\)", page.read_text(encoding="utf-8")):
                target = link.split("#", 1)[0].strip("<>")
                if target and "://" not in target and not target.startswith("mailto:"):
                    self.assertTrue((page.parent / target).exists(), f"{page.name} links to missing {target}")

    def test_both_hosts_get_same_assignment(self):
        rendered = dict(studio.adapters())
        for role in studio.ROLES:
            text = studio.instruct(role)
            self.assertIn(text, rendered[f".claude/agents/anime-{role}.md"])
            self.assertEqual(text, studio.tomllib.loads(rendered[f".codex/agents/anime-{role}.toml"])["developer_instructions"])

    def test_reviewers_cannot_own_departments(self):
        with patch.dict(studio.OWNERSHIP["art"], owner="style-reviewer"):
            with self.assertRaises(ValueError):
                studio.verify_ownership()

    def test_prompt_handoff(self):
        owners = {job["owner"] for job in studio.OWNERSHIP.values()}
        for tag in ("still", "motion", "prompt"):
            self.assertTrue(owners <= set(studio.plan([tag])))
        for s in ("pictures", "motion"):
            stage = studio.stage(s)
            self.assertIn("Motion director", studio.describe(stage))
            self.assertTrue(owners <= set(sum(studio.who(stage)[:-1], [])))
            self.assertEqual(studio.who(stage)[-2], ["motion-director"])
            with patch.dict(stage, waves=list(reversed(stage["waves"]))):
                with self.assertRaises(ValueError):
                    studio.verify_ownership()
            with patch.dict(stage, gate={"style-reviewer": "PASS"}):
                with self.assertRaises(ValueError):
                    studio.verify_ownership()

    def test_single_performance_lead(self):
        for scene, data in studio.SCENES.items():
            self.assertEqual(studio.who(studio.stage("plan"), scene)[0], [data["lead"]])
            self.assertEqual(studio.stage("shots")["owner"], "shot-director")
        self.assertEqual(studio.stage("cut")["owner"], "picture-editor")
