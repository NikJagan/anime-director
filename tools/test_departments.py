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
