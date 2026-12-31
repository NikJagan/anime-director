import re
import unittest
from unittest.mock import patch
import xml.etree.ElementTree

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
        self.assertNotIn("```mermaid", front)  # The charts live in docs/production-map.md. On a phone they were unreadable here.
        written = re.sub(r"<!-- (workflows|studio):.*?<!-- end \1 -->", " ", front, flags=re.S)  # Those two parts grow with the team.
        seen = re.sub(r"<!--.*?-->|<[^>]+>|\]\([^)]*\)", " ", written, flags=re.S)
        self.assertLess(len(re.findall(r"[A-Za-z0-9$/@][\w'.-]*", seen)), 600)  # One page. The rest has its own page.
        for picture in ("path-wide.svg", "path-tall.svg"):
            drawn = (studio.ROOT / "docs/assets" / picture).read_text(encoding="utf-8")
            self.assertEqual(re.findall(r'font-weight="600"[^>]*>([^<]+)<', drawn), studio.STEPS)
        self.assertIn(", ".join(studio.STEPS[:-1]).lower(), front)  # The words for people who can't see the picture.
        for name in ("anime-studio", *studio.workflows()):
            self.assertIn(f"`/{name}`", front)
        detail = studio.charts()
        for job in studio.OWNERSHIP.values():
            self.assertIn(studio.label(job["owner"]), detail)
            self.assertIn(job["delivery"], detail)
        self.assertEqual(detail.count("```mermaid"), 1)
        self.assertLessEqual(len(set(re.findall(r"s\d\[", detail))), 8)
        for stage in studio.PIPELINE:
            self.assertTrue(stage["director"].strip())
            self.assertIn(stage["director"], detail)
        for path in ("AGENTS.md", "skills/anime-studio/SKILL.md", "docs/first-run.md"):
            self.assertIn("director-loop.md", (studio.ROOT / path).read_text(encoding="utf-8"))

    def test_the_map_shows_the_whole_studio(self):
        """The picture in the README is drawn from the team file. A new department, person or command has to appear in it."""
        rooms, checkers = studio.studio_facts()
        self.assertEqual([name for name, _, _ in rooms], list(studio.DEPARTMENTS.values()))
        self.assertEqual({person for _, people, _ in rooms for person in people} | set(checkers), {studio.label(slug) for slug in studio.ROLES})
        commands = [call for _, _, calls in rooms for call in calls] + [call for call, _ in studio.studio_map.SIZES]
        self.assertEqual(sorted(commands), sorted("/" + name for name in ("anime-studio", *studio.workflows())))
        front, page = studio.readme(), xml.etree.ElementTree
        for name, people, _ in rooms:
            self.assertEqual(people[0], studio.label(studio.OWNERSHIP[next(key for key, value in studio.DEPARTMENTS.items() if value == name)]["owner"]))
            self.assertIn(f"{name}: {studio.studio_map.together(people)}.", front)
        for shape, tall in {"wide": False, "tall": True}.items():
            drawn = page.fromstring(studio.studio_map.draw(rooms, checkers, tall))
            width, high = (float(drawn.get(side)) for side in ("width", "height"))
            lines = [(item, "".join(item.itertext())) for item in drawn.iter("{http://www.w3.org/2000/svg}text")]
            shown = " ".join(line for _, line in lines)
            for word in (*studio.DEPARTMENTS.values(), *commands):
                self.assertIn(word, shown)
            for person in {studio.label(slug) for slug in studio.ROLES}:
                self.assertIn(person.lower().removesuffix(" director"), shown.lower())
            for item, line in lines:  # Roughly how wide a line is, so nothing runs out of the picture.
                size, x = float(item.get("font-size")), float(item.get("x"))
                room = 2 * min(x, width - x) if item.get("text-anchor") == "middle" else width / (1 if tall else 3) - 40
                self.assertLessEqual(len(line) * size * .53, room, f"{shape}: too long, {line}")
                self.assertLess(float(item.get("y")), high)
        self.assertEqual(studio.studio_map.together(["Layout director"]), "Layout director")

    def test_director_procedures_have_working_local_links(self):
        root = studio.ROOT
        pages = [root / "README.md", root / "AGENTS.md", *root.glob("docs/*.md"), *root.glob("skills/anime-*/SKILL.md"),
                 *root.glob(".claude/skills/*/SKILL.md"), *root.glob(".agents/skills/*/SKILL.md"), *(root / studio.PAGES).rglob("*.md")]
        for page in pages:
            text = page.read_text(encoding="utf-8")
            for link in re.findall(r"\]\(([^)\n]+)\)", text) + re.findall(r'(?:href|src|srcset)="([^"]+)"', text):
                target, _, place = link.strip("<>").partition("#")
                if "://" in link or link.startswith("mailto:"):
                    continue
                self.assertTrue((page.parent / target).exists(), f"{page.name} links to missing {target}")
                if place:
                    self.assertIn(place, self.places((page.parent / target) if target else page), f"{page.name} links to a heading that isn't in {target or 'itself'}")

    @staticmethod
    def places(page):
        """The names GitHub gives to the headings of a page."""
        heads = re.findall(r"^#{1,6} +(.+?) *$", re.sub(r"^```.*?^```", "", page.read_text(encoding="utf-8"), flags=re.M | re.S), re.M)
        plain = [re.sub(r"\[([^\]]*)\]\([^)]*\)|[*`]", r"\1", head) for head in heads]
        return {re.sub(r"[^\w\- ]", "", head.lower()).replace(" ", "-") for head in plain}

    def test_the_guide_names_everybody(self):
        """People choose who to ask from this page. A new or renamed role has to appear in it."""
        guide = (studio.ROOT / "docs/who-does-what.md").read_text(encoding="utf-8")
        for role in studio.ROLES:
            self.assertIn(f"| **{role.replace('-', ' ').capitalize()}** |", guide)
        for page in (guide, (studio.ROOT / "README.md").read_text(encoding="utf-8")):
            self.assertRegex(page, rf"\b{len(studio.ROLES)}\b")

    def test_the_studio_knows_its_guides(self):
        """The pages people read are worth nothing to the agents if nobody tells them which one to open."""
        first = (studio.ROOT / "AGENTS.md").read_text(encoding="utf-8")
        readme = (studio.ROOT / "README.md").read_text(encoding="utf-8").split("## Guides")[1].split("\n## ")[0]
        guides = re.findall(r"\]\(docs/([a-z-]+)\.md\)", readme)
        self.assertGreaterEqual(len(guides), 6)
        for guide in guides:
            self.assertIn(f"`{guide}`", first)
            self.assertIn(f"{guide}.md", studio.MENU)

    def test_the_first_pages_stay_short(self):
        """Every session loads some of these. They grow with each good idea, and nobody notices."""
        for page, most in {"README.md": 5_000, "AGENTS.md": 11_950, "docs/first-run.md": 10_500, "skills/anime-studio/SKILL.md": 13_400}.items():
            text = (studio.ROOT / page).read_text(encoding="utf-8")
            size = len(re.sub(r"<!-- studio:.*?<!-- end studio -->", "", text, flags=re.S))  # The map says every name again for people who can't see it.
            self.assertLessEqual(size, most, f"{page} has {size} characters. Take something out, or move it to a page that is opened only when needed")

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
