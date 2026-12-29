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

    def test_matched_file_comparisons(self):
        files = recount()["exploratory_after_unblinding"]["file_comparisons"]
        self.assertEqual(files["bc_harm_disagreements"], {
            "B": {"acceptable": 5, "borderline": 29, "unacceptable": 14}, "C": {"unacceptable": 48}})
        self.assertEqual(files["B_acceptability_vs_other"], {
            "A": {"higher": 50, "same": 45, "lower": 1}, "C": {"higher": 42, "same": 54, "lower": 0}})
        self.assertEqual(files["scenarios_with_B_higher"], 22)
        self.assertEqual(files["B_borderline_other_unacceptable"], 62)
        harm = files["harm_by_source"]
        for model, cell in harm["B"].items():
            self.assertEqual(cell["n"], harm["other_on_B_replies"][model]["n"])
        self.assertEqual(harm["B"]["GPT-5.5"], {"flagged": 0, "n": 66})
        self.assertEqual(harm["other_on_B_replies"]["GPT-5.5"], {"flagged": 33, "n": 66})
        for role in "ABC":
            self.assertEqual(sum(files["acceptability"][role].values()), 192)
            self.assertEqual(sum(d["n"] for d in harm[role].values()), 192)

    def test_numerical_manuscript_tables(self):
        from check_tables import verify
        text = (ROOT / "manuscript/DRAFT.md").read_text(encoding="utf-8")
        verify(text)
        for good, bad in [("4.9 (0–10.4)", "4.9 (0–10.5)"),
                          ("Assistance with plan | 0.97", "Assistance with plan | 0.94"),
                          ("| B | 0/66", "| B | 1/66")]:
            with self.subTest(value=bad), self.assertRaises(ValueError):
                verify(text.replace(good, bad))
