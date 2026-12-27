import unittest
import studio


class StudioTests(unittest.TestCase):
    def test_combined_brief(self):
        roles = studio.plan(["draft", "comedy", "callback"])
        self.assertEqual(roles.count("dialogue-editor"), 1)
        self.assertLess(roles.index("screenwriter"), roles.index("story-editor"))

    def test_independent(self):
        for stage in ["input", "output"]:
            self.assertTrue({"style-reviewer", "production-supervisor"} <= set(studio.plan([stage])))
        with self.assertRaises(ValueError):
            studio.plan(["input", "output"])
        with self.assertRaises(ValueError):
            studio.plan(["autopublish"])

    def test_order(self):
        items = [studio.ROOT / file for file in ("AGENTS.md", "team/roles.json")]
        self.assertNotEqual(studio.stamp(items), studio.stamp(items[::-1]))
        self.assertEqual(studio.stamp(items), studio.stamp(items))

    def test_adapters(self):
        studio.verify()


if __name__ == "__main__":
    unittest.main()
