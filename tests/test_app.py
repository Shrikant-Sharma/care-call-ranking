"""Smoke test the offline page and its two controls."""
import json
import re
import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]


class TestApp(unittest.TestCase):
    def test_world_and_capacity_change_mayas_results(self):
        data = json.loads((ROOT / "results/page.json").read_text(encoding="utf-8"))
        app = AppTest.from_file(str(ROOT / "page/app.py"), default_timeout=10).run()

        def check_maya(world, calls):
            self.assertFalse(app.exception)
            self.assertEqual(app.selectbox[0].value, world)
            self.assertEqual(app.segmented_control[0].value, calls)
            html = " ".join(item.proto.body for item in app.get("html") if "Maya" in item.proto.body)
            text = " ".join(re.sub("<[^>]+>", " ", html).split())
            places = re.findall(r"#([\d,]+) (Call|Outside list)", text)
            expected = [(f"{rank:,}", "Call" if rank <= calls else "Outside list")
                        for rank in data["example"]["ranks"][world]["places"]]
            self.assertEqual(places, expected)
            return places[data["rules"].index("Risk")][1]

        check_maya("A", 100)
        self.assertEqual(app.selectbox[0].label, "World")
        self.assertEqual(app.segmented_control[0].label, "Calls per month")
        app.selectbox[0].select("D").run()
        self.assertEqual(check_maya("D", 100), "Outside list")
        app.segmented_control[0].select(200).run()
        self.assertEqual(check_maya("D", 200), "Call")
