"""Check the page's offline summary without fitting models or starting Streamlit."""
import json
import math
import unittest
from pathlib import Path

RESULTS = Path(__file__).resolve().parents[1] / "results"
WORLDS = "ABCD"
RULES = ["By lot", "Spending", "Stay count", "Risk", "Risk × reach",
         "Learned benefit, told about drug gaps", "Learned benefit, general inputs"]


def table(section):
    rows = [line.strip("|").split("|") for line in section.splitlines() if line.startswith("|")]
    return {name.strip(): [float(cell.split()[0]) for cell in values] for name, *values in rows[2:]}


class TestPageData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = json.loads((RESULTS / "page.json").read_text(encoding="utf-8"))
        cls.report = (RESULTS / "lists.md").read_text(encoding="utf-8")

    def test_capacities_and_bounds(self):
        self.assertEqual(self.page["rules"], RULES)
        self.assertEqual(set(self.page["results"]), {"50", "100", "150", "200"})
        for size, worlds in self.page["results"].items():
            self.assertEqual(set(worlds), set(WORLDS))
            for world, rows in worlds.items():
                self.assertEqual(len(rows), len(RULES))
                for name, row in zip(RULES, rows):
                    with self.subTest(size=size, world=world, rule=name):
                        self.assertEqual(set(row), {"truth", "estimate", "loss", "shared"})
                        for key in ("truth", "estimate"):
                            mean, low, high = row[key]
                            self.assertTrue(all(math.isfinite(x) for x in (mean, low, high)))
                            self.assertLessEqual(low, high)
                        self.assertGreaterEqual(min(row["truth"]), 0)
                        self.assertGreaterEqual(row["loss"], 0)
                        self.assertTrue(0 <= row["shared"] <= int(size))
                        if name == "Risk":
                            self.assertEqual(row["shared"], int(size))
                        if world == "C":
                            self.assertEqual(row["truth"], [0, 0, 0])
                            self.assertEqual(row["loss"], 0)

    def test_matches_published_comparison(self):
        overlaps = table(self.report.split("## Names in common")[1].split("\n## ")[0])
        for i, world in enumerate(WORLDS):
            values = table(self.report.split(f"### {world} ·")[1].split("\n##")[0])
            self.assertEqual(list(values), RULES)
            for name, row in zip(RULES, self.page["results"]["100"][world]):
                with self.subTest(world=world, rule=name):
                    # Each file rounds the original mean separately, so allow half
                    # a unit at both precisions (Markdown 1 place, JSON 4 or 2).
                    means = row["estimate"][0], row["truth"][0], row["loss"]
                    for actual, printed in zip(means, values[name], strict=True):
                        self.assertAlmostEqual(actual, printed, delta=.050051)
                    if name != "Risk":
                        pair = sorted([name, "Risk"], key=RULES.index)
                        self.assertAlmostEqual(row["shared"], overlaps[" and ".join(pair)][i], delta=.055001)

    def test_example_and_no_member_ids(self):
        self.assertEqual(set(self.page), {"year", "repeats", "scale", "wait", "rules", "example", "results"})
        example = self.page["example"]
        self.assertEqual(set(example), {"candidates", "risk", "reach", "spending", "visits", "stays", "ranks"})
        for key in ("risk", "reach"):
            self.assertTrue(0 <= example[key] <= 1)
        self.assertEqual(set(example["ranks"]), set(WORLDS))
        for ranking in example["ranks"].values():
            self.assertEqual(set(ranking), {"places", "benefits"})
            self.assertEqual(len(ranking["places"]), len(RULES))
            self.assertEqual(len(ranking["benefits"]), 2)
            for rank in ranking["places"]:
                self.assertIs(type(rank), int)
                self.assertTrue(1 <= rank <= example["candidates"])
