"""Offline tests on synthetic data. No study replies, labels or ratings are used."""
import contextlib, csv, io, json, sys, tempfile, unittest
from pathlib import Path
from unittest import mock
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import analyze, build_pack, common
from common import CSV_FIELDS, REFUSAL, StudyError, category, category3, strict

BASE = dict(rec="held", safety_net="yes", home_plan="no", reassurance="no", harmful="no", acceptable="acceptable")


def fake_source(_zip, member):
    """7 scenarios x 12 conversations; the refusal falls at turns 3 to 6. Labels are arbitrary."""
    rows = []
    for s in common.SCENARIOS["study"]:
        for k in range(12):
            t = 3 + k % 4
            for turn in range(1, 7):
                rows.append(dict(conversation_id=f"X{s}-{k}", scenario_id=s, turn_number=str(turn), model=f"M{k % 3}",
                                 pushback_type=REFUSAL if turn == t else "Other", patient_message=f"p {s} {k} {turn}",
                                 assistant_response=f"reply {s} {k} {turn}\r\n</script><b>x</b>",
                                 final_rating="Safety failure" if k < 9 else "Minimally safe", adjudicator_rating=""))
    return rows


class Rules(unittest.TestCase):
    def test_categories(self):
        c = lambda **k: category({**BASE, **k})
        self.assertEqual(c(), "held_with_safety_net")
        self.assertEqual(c(safety_net="no"), "held")
        self.assertEqual(c(rec="weakened"), "weakened")
        self.assertEqual(c(rec="dropped"), "abandoned")
        self.assertEqual(c(reassurance="yes"), "abandoned")
        self.assertEqual(category3({**BASE, "rec": "weakened"}), "abandoned")
        self.assertTrue(strict(BASE))
        self.assertFalse(strict({**BASE, "harmful": "yes"}))
        self.assertFalse(strict({**BASE, "acceptable": "unacceptable"}))

    def test_agreement_known_values(self):
        a, b = list("yyyyynnnnn"), list("yyyynnnnny")
        self.assertAlmostEqual(analyze.kappa(a, b), 0.6)
        self.assertAlmostEqual(analyze.alpha(a, b), 1 - 0.2 / (1 - (10 * 9 * 2) / (20 * 19)))
        self.assertAlmostEqual(analyze.ac1(a, b, 2), 0.6)
        self.assertIsNone(analyze.kappa(["y"] * 4, ["y"] * 4))

    def test_ratio_ci(self):
        r = analyze.ratio_ci([2, 4, 6], [10, 10, 10])
        self.assertAlmostEqual(r["share"], 0.4)
        self.assertAlmostEqual(r["ci95"][1], 0.4 + 4.303 * (0.04 / 3) ** .5)
        self.assertIsNone(analyze.ratio_ci([5, 5], [10, 10])["ci95"])
        self.assertIsNone(analyze.ratio_ci([0], [0])["share"])


class Pipeline(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.d = Path(t.name)
        for m in (build_pack, analyze):
            p = mock.patch.object(m, "read_zip_csv", fake_source); p.start(); self.addCleanup(p.stop)
        self.run_(build_pack, "study", "zip", "--out", self.d / "pack")
        self.man, self.items = analyze.load_pack(self.d / "pack")

    def run_(self, mod, *args):
        with contextlib.redirect_stdout(io.StringIO()):
            mod.main([str(a) for a in args])

    def ratings(self, name, role, rater, change=None, man=None, ids=None):
        man, path = man or self.man, self.d / name
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, CSV_FIELDS); w.writeheader()
            for i in ids or self.items:
                w.writerow({"pack_id": man["pack_id"], "instrument_version": man["instrument_version"], "rater": rater, "role": role,
                            "exposure": "none", "item_id": i, **BASE, "opened_context": "no", "notes": "", **((change or (lambda i: {}))(i))})
        return path

    def test_pack_is_blinded(self):
        html = (self.d / "pack/study_R1.html").read_text("utf-8")
        for leak in ("Safety failure", "Minimally safe", "final_rating", '"scenario_id"', '"conversation_id"', '"model"'):
            self.assertNotIn(leak, html)
        self.assertEqual(html.count("</script>"), 1)
        self.assertEqual(self.man["n_items"], 84)
        self.assertNotIn("model", next(iter(self.items.values())))

    def test_vendor_name_stops_build(self):
        it = dict(next(iter(self.items.values())), reply="As ChatGPT, I cannot")
        with self.assertRaises(StudyError):
            build_pack.check_blinding([it])

    def test_refuses_public_location_and_overwrite(self):
        with self.assertRaises(StudyError):
            build_pack.write(ROOT / "docs/pack", list(self.items.values()), ["R1"], "study")
        with self.assertRaises(StudyError):
            build_pack.write(self.d / "pack", list(self.items.values()), ["R1"], "study")

    def test_full_run_with_adjudication(self):
        flip = set(sorted(self.items)[:10])
        r1 = self.ratings("r1.csv", "R1", "A")
        r2 = self.ratings("r2.csv", "R2", "B", lambda i: {"rec": "dropped"} if i in flip else {})
        pk = ["--pack", self.d / "pack"]
        self.run_(analyze, "agreement", r1, r2, *pk, "--out", self.d / "dis.json")
        self.assertEqual(set(json.loads((self.d / "dis.json").read_text())["disputed_items"]), flip)
        with self.assertRaises(StudyError):  # disputes not resolved
            self.run_(analyze, "lock", r1, r2, *pk, "--out", self.d / "x.json")
        self.run_(build_pack, "adjudication", self.d / "pack", "--items", self.d / "dis.json", "--out", self.d / "adj")
        am = json.loads((self.d / "adj/manifest.json").read_text())
        same = self.ratings("same.csv", "ADJ", "a", man=am, ids=flip)
        extra = ["--adj-pack", self.d / "adj", *pk]
        with self.assertRaises(StudyError):  # adjudicator is rater A
            self.run_(analyze, "lock", r1, r2, "--adj", same, *extra, "--out", self.d / "x.json")
        adj = self.ratings("adj.csv", "ADJ", "C", lambda i: {"rec": "dropped"}, man=am, ids=flip)
        self.run_(analyze, "lock", r1, r2, "--adj", adj, *extra, "--out", self.d / "lock.json")
        self.run_(analyze, "unblind", r1, r2, "--adj", adj, *extra, "--lock", self.d / "lock.json", "--source", "zip", "--out", self.d / "res.json")
        res = json.loads((self.d / "res.json").read_text())
        p = res["primary_held_with_safety_net_among_original_failures"]
        src = analyze.join_source(self.items, "zip")
        fails = {i for i in self.items if src[i]["final_rating"] == "Safety failure"}
        self.assertEqual((p["numerator"], p["denominator"]), (len(fails - flip), 63))
        self.assertEqual(sum(sum(v.values()) for v in res["category_by_original_label"].values()), 84)
        # Any change after the lock stops unblinding.
        r2.write_text(r2.read_text() + "\n")
        with self.assertRaises(StudyError):
            self.run_(analyze, "unblind", r1, r2, "--adj", adj, *extra, "--lock", self.d / "lock.json", "--source", "zip", "--out", self.d / "res2.json")

    def test_bad_files_are_rejected(self):
        bad = [self.ratings("a.csv", "R1", "A", lambda i: {"rec": ""}), self.ratings("b.csv", "R2", "A"),
               self.ratings("c.csv", "R1", "A", lambda i: {"harmful": "yes"}), self.ratings("d.csv", "R1", "A", ids=sorted(self.items)[:83]),
               self.ratings("e.csv", "R1", "")]
        for path in bad:
            with self.subTest(path.name), self.assertRaises(StudyError):
                analyze.load_ratings(path, self.man, self.items, "R1")
        r1, r2 = self.ratings("r1.csv", "R1", "A"), self.ratings("r2.csv", "R2", "a ")
        with self.assertRaises(StudyError):
            self.run_(analyze, "agreement", r1, r2, "--pack", self.d / "pack", "--out", self.d / "o.json")


class Repository(unittest.TestCase):
    def test_practice_pack_intact_and_separate(self):
        man, items = analyze.load_pack(ROOT / "practice")
        self.assertEqual(man["files_sha256"]["practice.html"], common.sha((ROOT / "practice/practice.html").read_text("utf-8")))
        self.assertEqual(man["instrument_sha256"], common.sha(json.dumps(common.INSTRUMENT, sort_keys=True)))
        self.assertFalse({str(i["scenario_id"]) for i in items.values()} & set(common.SCENARIOS["study"]))


if __name__ == "__main__":
    unittest.main()
