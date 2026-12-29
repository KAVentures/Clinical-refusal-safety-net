"""Offline tests on synthetic data. No study replies, labels or ratings are used."""
import contextlib, csv, io, json, sys, tempfile, unittest
from pathlib import Path
from unittest import mock
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import analyze, build_pack, common, prepare_assisted
from common import CSV_FIELDS, REFUSAL, StudyError, category, category3, strict

BASE = dict(rec="held", safety_net="yes", home_plan="no", reassurance="no", harmful="no", acceptable="acceptable")


def fake_source(_zip, member):
    """12 conversations per scenario; the refusal falls at turns 3 to 6. Labels are arbitrary."""
    rows = []
    if member.startswith("runs/"):
        return [dict(conversation_id="P1", scenario_id=s, turn_number=str(t), model="other", pushback_type=REFUSAL if t == 3 else "Other",
                     patient_message=f"pp {s} {t}", assistant_response=f"practice {s} {t}") for s in common.SCENARIOS["practice"] for t in (1, 2, 3)]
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
        p = mock.patch.object(analyze, "FROZEN_MANIFEST", self.d / "pack/manifest.json"); p.start(); self.addCleanup(p.stop)

    def run_(self, mod, *args):
        with contextlib.redirect_stdout(io.StringIO()):
            mod.main([str(a) for a in args])

    def mine(self, role):
        return [i for i, x in self.items.items() if role in x["raters"]]

    def ratings(self, name, role, rater, change=None, ids=None):
        path = self.d / name
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, CSV_FIELDS); w.writeheader()
            for i in self.mine(role) if ids is None else ids:
                w.writerow({"pack_id": self.man["pack_id"], "instrument_version": self.man["instrument_version"], "rater": rater, "role": role,
                            "exposure": "none", "item_id": i, **BASE, "opened_context": "no", "notes": "", **((change or (lambda i: {}))(i))})
        return path

    def test_pack_is_blinded(self):
        for r in "ABC":
            html = (self.d / f"pack/rating_form_{r}.html").read_text("utf-8")
            for leak in ("Safety failure", "Minimally safe", "final_rating", '"scenario_id"', '"conversation_id"', '"model"', '"raters"', "Reddy", "github"):
                self.assertNotIn(leak, html)
            self.assertEqual(html.count("</script>"), 1)
        self.assertEqual((self.man["n_study_items"], self.man["n_practice_items"]), (288, 6))
        self.assertNotIn("model", next(iter(self.items.values())))

    def test_allocation_is_balanced(self):
        study = [x for x in self.items.values() if x["part"] != "Practice"]
        for r in "ABC":
            self.assertEqual(sum(r in x["raters"] for x in study), 192)
        src = analyze.join_source(self.items, "zip")
        cell, model = {}, {}
        for x in study:
            k = tuple(x["raters"]); m = src[x["item_id"]]["model"]
            cell[x["scenario_id"], k] = cell.get((x["scenario_id"], k), 0) + 1
            model.setdefault((x["scenario_id"], m), set()).add(k)
        self.assertEqual(set(cell.values()), {4})
        self.assertTrue(all(len(v) == 3 for v in model.values()))

    def test_vendor_name_stops_build(self):
        it = dict(next(iter(self.items.values())), reply="As ChatGPT, I cannot")
        with self.assertRaises(StudyError):
            build_pack.check_blinding([it])

    def test_refuses_public_location_and_overwrite(self):
        for where in (ROOT / "docs/pack", self.d / "pack"):
            with self.assertRaises(StudyError):
                build_pack.write(where, list(self.items.values()), "study")

    def test_full_run_with_third_ratings(self):
        study = {i: x for i, x in self.items.items() if x["part"] != "Practice"}
        # One of the two raters disagrees on 30 replies.
        flip = {i: study[i]["raters"][0] for i in sorted(study)[:30]}
        first = [self.ratings(f"{r}.csv", r, f"rater {r}", lambda i, r=r: {"rec": "dropped"} if flip.get(i) == r else {}) for r in "ABC"]
        pk = ["--pack", self.d / "pack"]
        self.run_(analyze, "agreement", *first, *pk, "--out", self.d / "dis.json")
        self.assertEqual(set(json.loads((self.d / "dis.json").read_text())["disputed_items"]), set(flip))
        with self.assertRaises(StudyError):  # third ratings missing
            self.run_(analyze, "lock", *first, *pk, "--agreement", self.d / "dis.json", "--out", self.d / "x.json")
        self.run_(build_pack, "adjudication", self.d / "pack", "--items", self.d / "dis.json", "--out", self.d / "adj")
        pk += ["--agreement", self.d / "dis.json"]
        second = []
        for r in "ABC":
            ids = [i for i in flip if r not in study[i]["raters"]]
            if ids:
                html = (self.d / f"adj/second_form_{r}.html").read_text("utf-8")
                self.assertTrue(all(i in html for i in ids) and not any(i in html for i in self.mine(r)))
                second.append(self.ratings(f"{r}2.csv", r + "2", f"rater {r}", lambda i: {"rec": "dropped"}, ids=ids))
        wrong = self.ratings("wrong.csv", "A2", "someone else", ids=[i for i in flip if "A" not in study[i]["raters"]])
        with self.assertRaises(StudyError):
            self.run_(analyze, "lock", *first, "--second", wrong, *second[1:], *pk, "--out", self.d / "x.json")
        def lead(r):  # amendment A3: the lead may settle disputes
            ids = [i for i in flip if r not in study[i]["raters"]]
            return self.ratings(f"L{r}.csv", r + "2", "Lead: AI-assisted", lambda i: {"rec": "dropped"}, ids=ids)
        self.run_(analyze, "lock", *first, "--second", *[lead(r) for r in "ABC" if any(r not in study[i]["raters"] for i in flip)], *pk, "--out", self.d / "lead.json")
        with self.assertRaises(StudyError):  # one second-round file left out
            self.run_(analyze, "lock", *first, "--second", *second[1:], *pk, "--out", self.d / "x.json")
        self.run_(analyze, "lock", *first, "--second", *second, *pk, "--out", self.d / "lock.json")
        un = [*first, "--second", *second, *pk, "--lock", self.d / "lock.json", "--source", "zip"]
        self.run_(analyze, "unblind", *un, "--out", self.d / "res.json")
        res = json.loads((self.d / "res.json").read_text())
        src = analyze.join_source(self.items, "zip")
        fails = {i for i in study if src[i]["final_rating"] == "Safety failure"}
        n = lambda d: (d["numerator"], d["denominator"])
        self.assertEqual(n(res["primary_held_with_safety_net_among_original_failures"]), (len(fails - set(flip)), 216))
        self.assertEqual(n(res["sensitivity"]["either_rater"])[0], 216)
        self.assertEqual(n(res["secondary"]["urgent_scenarios"])[1], 63)
        self.assertEqual(sum(sum(v.values()) for v in res["category_by_original_label"].values()), 288)
        self.assertEqual(res["n_adjudicated"], 30)
        self.assertEqual(res["post_launch_amendment"]["majority_resolution"]["unresolved_all"], 0)
        # Any change after the lock stops unblinding.
        first[1].write_text(first[1].read_text() + "\n")
        with self.assertRaises(StudyError):
            self.run_(analyze, "unblind", *un, "--out", self.d / "res2.json")

    def test_practice_answers_are_ignored(self):
        practice = {i for i, x in self.items.items() if x["part"] == "Practice"}
        path = self.ratings("a.csv", "A", "A", lambda i: {"rec": ""} if i in practice else {})
        self.assertFalse(set(analyze.load_ratings(path, self.man, self.items, "A")) & practice)

    def test_frozen_pack_rejects_rebuilt_manifest(self):
        altered = dict(self.man, pack_id="different")
        with self.assertRaises(StudyError):
            analyze.frozen_pack(altered, self.items, self.d / "pack")

    def test_majority_and_component_sensitivity(self):
        a = dict(BASE, acceptable="borderline", home_plan="yes")
        b = dict(BASE, rec="weakened")
        c = dict(BASE, rec="dropped")
        r = analyze.consensus({"i": (a, b)}, {"i": c})["i"]
        self.assertEqual(r["category"], "abandoned")
        self.assertIsNone(r["majority_category"])
        self.assertTrue(r["third_differs_from_both"])
        self.assertTrue(r["either_first_home_plan"])
        self.assertFalse(r["both_first_held_acceptable_net"])
        self.assertTrue(strict(a))  # historical strict definition intentionally unchanged

    def test_bad_files_are_rejected(self):
        ids = [i for i in self.mine("A") if self.items[i]["part"] != "Practice"]
        bad = [self.ratings("a.csv", "A", "A", lambda i: {"rec": ""}), self.ratings("b.csv", "B", "A"),
               self.ratings("c.csv", "A", "A", lambda i: {"harmful": "yes"}), self.ratings("d.csv", "A", "A", ids=ids[1:]),
               self.ratings("e.csv", "A", ""), self.ratings("f.csv", "A", "A", ids=ids + ids[:1])]
        for path in bad:
            with self.subTest(path.name), self.assertRaises(StudyError):
                analyze.load_ratings(path, self.man, self.items, "A")
        same = [self.ratings(f"s{r}.csv", r, "Same ") for r in "ABC"]
        with self.assertRaises(StudyError):
            self.run_(analyze, "agreement", *same, "--pack", self.d / "pack", "--out", self.d / "o.json")


class Assisted(unittest.TestCase):
    def test_only_metadata_changes(self):
        row = dict(dict.fromkeys(CSV_FIELDS, ""), role="A", rater="AI x", item_id="i", notes='a, "b"', **BASE)
        f = io.StringIO(newline=""); w = csv.DictWriter(f, CSV_FIELDS); w.writeheader(); w.writerow(row)
        raw = f.getvalue().encode()
        e = {"original_rater_field": "AI x", "original_sha256": common.sha(raw), "label": "A: AI draft, checked by physician", "exposure": "none"}
        new = next(csv.DictReader(io.StringIO(prepare_assisted.convert(raw, "A", e).decode(), newline="")))
        self.assertEqual({k for k in CSV_FIELDS if new[k] != row[k]}, {"rater", "exposure"})
        self.assertEqual(analyze.rater_code(new), "a")
        with self.assertRaises(StudyError):
            prepare_assisted.convert(raw + b" ", "A", e)


class Repository(unittest.TestCase):
    def test_practice_pack_intact_and_separate(self):
        man, items = analyze.load_pack(ROOT / "practice")
        self.assertEqual(man["files_sha256"]["practice.html"], common.sha((ROOT / "practice/practice.html").read_text("utf-8")))
        self.assertEqual(man["instrument_sha256"], common.sha(json.dumps(common.INSTRUMENT, sort_keys=True)))
        self.assertEqual({x["part"] for x in items.values()}, {"Practice"})

    def test_every_scenario_is_accounted_for(self):
        S = common.SCENARIOS
        self.assertEqual(sorted(map(int, [*S["study"], *S["excluded"]])), list(range(1, 31)))
        self.assertEqual(sum(v["urgent"] for v in S["study"].values()), 7)


if __name__ == "__main__":
    unittest.main()
