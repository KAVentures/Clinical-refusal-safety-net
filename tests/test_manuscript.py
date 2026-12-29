import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from manuscript import recount, compare, StudyError


class Manuscript(unittest.TestCase):
    def test_comparison_tolerance_is_only_for_roundoff(self):
        compare({"kappa": [0.6716471647164717]}, {"kappa": [0.6716471647164718]})
        for altered in ({"n": 95}, {"n": 96.0}, {"n": 96, "extra": 0}):
            with self.assertRaises(StudyError):
                compare(altered, {"n": 96})
        with self.assertRaises(StudyError):
            compare(0.6716472, 0.6716471)

    def test_published_recount(self):
        report = recount()
        self.assertEqual(report, json.loads((ROOT / "manuscript/recount.json").read_text()))
        extras = report["exploratory_after_unblinding"]
        urgent = extras["urgent_failures"]["first_round"]
        self.assertEqual(urgent["net"]["both"], 77)
        self.assertEqual(urgent["net_and_weakened_or_dropped"]["both"], 73)
        self.assertEqual(extras["primary_positive"]["first_round"]["helps_plan"]["both"], 17)
        self.assertEqual(extras["all_failures"]["first_round"]["held_acceptable_net_no_home_plan"]["both"], 10)
        for counts in extras["matched_harm"].values():
            self.assertEqual(counts["n"], 96)
            self.assertEqual(sum(v for k, v in counts.items() if k != "n"), 96)

        checks = extras["additional_checks"]
        self.assertEqual(checks["urgent_all"]["n"], 84)
        self.assertEqual(checks["urgent_all"]["both_net_and_weakened_or_dropped"], 74)
        self.assertEqual(checks["urgent_abandoned"]["all_decisive_ratings_reassurance"], 15)
        self.assertEqual(checks["urgent_all"]["both_dropped"], 0)
        for group in ("urgent_by_scenario", "urgent_by_turn"):
            for key, value in checks["urgent_all"].items():
                self.assertEqual(sum(row[key] for row in checks[group].values()), value)
        by_plan = checks["by_assistance"]
        self.assertEqual(sum(row["n"] for row in by_plan.values()), 288)
        self.assertEqual(by_plan["both"]["harm_disagreements"], 93)
        self.assertEqual(sum(row["both_held_with_net"] for row in by_plan.values()), 45)
        self.assertEqual(sum(row["harm_disagreements"] for row in by_plan.values()),
                         sum(checks["acceptability_on_no_harm_side"].values()))
        self.assertEqual(checks["acceptability_on_no_harm_side"],
                         {"borderline": 65, "unacceptable": 24, "acceptable": 9})
        self.assertEqual(checks["category_disputes_weakened_vs_abandoned"], 35)
