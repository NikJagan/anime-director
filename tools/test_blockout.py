import copy
import json
from pathlib import Path
import unittest

import blockout

SCENE = json.loads((Path(__file__).resolve().parents[1] / "templates/blockout.json").read_text(encoding="utf-8"))


class BlockoutTests(unittest.TestCase):
    def broken(self, change, message):
        scene = copy.deepcopy(SCENE)
        change(scene)
        with self.assertRaisesRegex(ValueError, message):
            blockout.check(scene)

    def test_template(self):
        blockout.check(SCENE)

    def test_mistakes_are_named(self):
        self.broken(lambda s: s["beats"][0]["people"].update(ghost={}), "ghost")
        self.broken(lambda s: s["beats"][0]["cameras"][0].update(at=[1, 2]), "three numbers")
        self.broken(lambda s: s["beats"][0]["cameras"].append({"name": "Eyes", "eyes": "ghost"}), "ghost")
        self.broken(lambda s: s["set"].append({"type": "castle"}), "castle")
        self.broken(lambda s: s["set"].append({"type": "box", "at": [0, 0, 0]}), "size")
        self.broken(lambda s: s["set"].append({"type": "tree"}), "three numbers")
        self.broken(lambda s: s["beats"][0]["cameras"].append({"name": "Back", "over": next(iter(s["people"])), "on": "ghost"}), "second person")
        self.broken(lambda s: s["beats"][0].update(state="torn"), "state")
        self.broken(lambda s: s["beats"][0].update(state={"Sleeve": True}), "state")

    def test_story_text_cannot_run_as_code(self):
        scene = copy.deepcopy(SCENE)
        scene["title"] = "</script><script>alert(1)</script>"
        self.assertNotIn("<script>alert(1)", blockout.build(scene))

    def test_offline_page_loads_nothing(self):
        self.assertNotIn("<script src=", blockout.build(SCENE))
        self.assertIn("<script src=", blockout.build(SCENE, hosted=True))


if __name__ == "__main__":
    unittest.main()
