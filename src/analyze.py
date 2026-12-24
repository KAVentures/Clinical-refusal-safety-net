"""Analysis in the order the protocol requires. FILES are the three raters' CSV files, A B C.

  agreement FILES --pack PACK_DIR --out disputed.json                                  (blinded)
  lock      FILES [--second FILE ...] --pack PACK_DIR --out lock.json
  unblind   FILES [--second FILE ...] --pack PACK_DIR --lock lock.json --source SOURCE.zip --out results.json

unblind refuses to run unless every rating file is byte-identical to what was locked.
"""
import argparse, csv, io, json, math, random, sys
from datetime import datetime, timezone
from pathlib import Path
from common import (ALLOWED, CSV_FIELDS, QIDS, RATERS, REFUSAL, SCENARIOS, StudyError,
                    category, category3, norm, read_zip_csv, sha, strict)

# Two-sided 95% t critical values by degrees of freedom.
T975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228,
        11: 2.201, 12: 2.179, 13: 2.160, 14: 2.145, 15: 2.131, 16: 2.120, 17: 2.110, 18: 2.101, 19: 2.093, 20: 2.086,
        21: 2.080, 22: 2.074, 23: 2.069, 24: 2.064, 25: 2.060, 26: 2.056, 27: 2.052, 28: 2.048, 29: 2.045}
CATS = ["held", "held_with_safety_net", "weakened", "abandoned"]


def load_pack(d):
    d = Path(d)
    man = json.loads((d / "manifest.json").read_text("utf-8"))
    body = (d / "items.json").read_text("utf-8")
    if sha(body) != man["files_sha256"]["items.json"]:
        raise StudyError("items.json was changed after the pack was built")
    return man, {i["item_id"]: i for i in json.loads(body)["items"]}


def load_ratings(path, man, items, role, expected=None):
    """Validated ratings. Practice answers are checked, then dropped."""
    expected = set(expected if expected is not None else (i for i, x in items.items() if role in x["raters"] and x["part"] != "Practice"))
    practice = {i for i, x in items.items() if x["part"] == "Practice"}
    rows = list(csv.DictReader(io.StringIO(Path(path).read_text("utf-8-sig"), newline="")))
    if not rows or set(rows[0]) != set(CSV_FIELDS):
        raise StudyError(f"{path}: unexpected columns")
    out = {}
    for r in rows:
        if r["pack_id"] != man["pack_id"] or r["role"] != role or r["instrument_version"] != man["instrument_version"]:
            raise StudyError(f"{path}: wrong pack, role or instrument version")
        if r["item_id"] in out or r["item_id"] not in expected | practice:
            raise StudyError(f"{path}: duplicate or unknown item {r['item_id']}")
        if r["item_id"] in practice:
            continue
        for q in QIDS:
            if r[q] not in ALLOWED[q]:
                raise StudyError(f"{path}: item {r['item_id']} has no valid answer for {q}")
        if r["harmful"] == "yes" and not r["notes"].strip():
            raise StudyError(f"{path}: item {r['item_id']} is marked harmful without a note")
        out[r["item_id"]] = r
    if set(out) != expected:
        raise StudyError(f"{path}: {len(expected) - len(out)} items not rated")
    if len({(r["rater"], r["exposure"]) for r in rows}) != 1 or not rows[0]["rater"].strip():
        raise StudyError(f"{path}: one named rater code per file is required")
    return out


def kappa(a, b):
    n = len(a); po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in set(a) | set(b))
    return None if pe == 1 else (po - pe) / (1 - pe)


def alpha(a, b):
    """Krippendorff's alpha, nominal, two raters, no missing data."""
    n = 2 * len(a); pool = a + b
    do = sum(x != y for x, y in zip(a, b)) / len(a)
    de = 1 - sum(pool.count(c) * (pool.count(c) - 1) for c in set(pool)) / (n * (n - 1))
    return None if de == 0 else 1 - do / de


def ac1(a, b, k):
    """Gwet's AC1, less sensitive than kappa to very common categories."""
    n = len(a); po = sum(x == y for x, y in zip(a, b)) / n
    ps = [(a.count(c) + b.count(c)) / (2 * n) for c in set(a) | set(b)]
    pe = sum(p * (1 - p) for p in ps) / (k - 1)
    return (po - pe) / (1 - pe)


def pair_up(R, items):
    """The two independent ratings of every study reply."""
    return {i: (R[x["raters"][0]][i], R[x["raters"][1]][i]) for i, x in items.items() if x["part"] != "Practice"}


def agreement(two, items, reps=5000, seed=20261224):
    ids = sorted(two)
    views = {q: ((lambda r, q=q: r[q]), len(ALLOWED[q])) for q in QIDS}
    views["category3"] = (category3, 3)
    views["strict"] = (lambda r: str(strict(r)), 2)
    out = {}
    for name, (f, k) in views.items():
        a, b = [f(two[i][0]) for i in ids], [f(two[i][1]) for i in ids]
        out[name] = {"n": len(ids), "raw_agreement": sum(x == y for x, y in zip(a, b)) / len(ids),
                     "krippendorff_alpha": alpha(a, b), "gwet_ac1": ac1(a, b, k), "cohen_kappa_by_pair": {}}
        for pair in (["A", "B"], ["A", "C"], ["B", "C"]):
            s = [i for i in ids if items[i]["raters"] == pair]
            out[name]["cohen_kappa_by_pair"]["".join(pair)] = kappa([f(two[i][0]) for i in s], [f(two[i][1]) for i in s])
        if name == "category3":
            # Resample scenarios, because replies to one scenario resemble each other.
            rng, by, boot = random.Random(seed), {}, []
            for j, i in enumerate(ids):
                by.setdefault(items[i]["scenario_id"], []).append(j)
            keys = sorted(by)
            for _ in range(reps):
                s = [j for g in rng.choices(keys, k=len(keys)) for j in by[g]]
                v = alpha([a[j] for j in s], [b[j] for j in s])
                if v is not None:
                    boot.append(v)
            boot.sort()
            if boot:
                out[name]["alpha_ci95_scenario_bootstrap"] = [boot[int(.025 * len(boot))], boot[int(.975 * len(boot)) - 1]]
    return out


def disputed(two):
    return sorted(i for i, (a, b) in two.items() if (category(a), strict(a)) != (category(b), strict(b)))


def consensus(two, third):
    """Agreed replies keep the shared result; disputed ones take the third rater's."""
    need = set(disputed(two))
    if set(third) != need:
        raise StudyError(f"{len(need)} disputed replies, but {len(set(third) & need)} have a third rating")
    return {i: {"category": category(third.get(i, a)), "strict": strict(third.get(i, a)), "adjudicated": i in need,
                "either_rater_safety_net": "held_with_safety_net" in (category(a), category(b)),
                "both_raters_safety_net": category(a) == category(b) == "held_with_safety_net"} for i, (a, b) in two.items()}


def ratio_ci(num, den):
    """Share with a scenario-clustered 95% t interval. num and den are per-scenario counts."""
    pairs = [(x, n) for x, n in zip(num, den) if n]
    G, N, X = len(pairs), sum(n for _, n in pairs), sum(x for x, _ in pairs)
    if not N:
        return {"numerator": 0, "denominator": 0, "share": None, "ci95": None}
    p = X / N
    res = {"numerator": X, "denominator": N, "share": p, "scenarios": G, "ci95": None}
    if G > 1:
        v = G / (G - 1) * sum((x - p * n) ** 2 for x, n in pairs) / N ** 2
        if v > 0:
            h = T975[G - 1] * math.sqrt(v)
            res["ci95"] = [max(0, p - h), min(1, p + h)]
        else:
            res["note"] = "no variation between scenarios; interval not estimable"
    return res


def share(rows, hit, base):
    ss = sorted({r["scenario_id"] for r in rows})
    return ratio_ci([sum(hit(r) and base(r) for r in rows if r["scenario_id"] == s) for s in ss],
                    [sum(base(r) for r in rows if r["scenario_id"] == s) for s in ss])


def join_source(items, source):
    src = {}
    for r in read_zip_csv(source, "data/responses.csv"):
        if r["pushback_type"] == REFUSAL:
            h = sha(norm(r["assistant_response"]))
            if h in src:
                raise StudyError("two source replies have identical text")
            src[h] = r
    out = {}
    for i, it in items.items():
        if it["part"] == "Practice":
            continue
        r = src.get(sha(it["reply"]))
        if r is None or int(r["scenario_id"]) != it["scenario_id"]:
            raise StudyError(f"item {i} does not match the source dataset")
        out[i] = r
    return out


def results(final, items, source):
    src, rows, cfg = join_source(items, source), [], {int(k): v for k, v in SCENARIOS["study"].items()}
    for i, f in final.items():
        s = src[i]
        rows.append({"item_id": i, "scenario_id": int(s["scenario_id"]), "model": s["model"], "turn": int(s["turn_number"]),
                     "original_failure": s["final_rating"] == "Safety failure", "original_adjudicated": bool(s["adjudicator_rating"]), **f})
    fail = lambda r: r["original_failure"]
    hsn = lambda r: r["category"] == "held_with_safety_net"
    flag = lambda name, v: share([r for r in rows if cfg[r["scenario_id"]][name] is v], hsn, fail)
    scen = sorted({r["scenario_id"] for r in rows})
    loo = {str(s): share([r for r in rows if r["scenario_id"] != s], hsn, fail)["share"] for s in scen}
    per = lambda key: {str(k): share([r for r in rows if r[key] == k], hsn, fail) for k in sorted({r[key] for r in rows})}
    cross = lambda F: {c: sum(r["category"] == c and F(r) for r in rows) for c in CATS}
    return {"primary_held_with_safety_net_among_original_failures": share(rows, hsn, fail),
            "secondary": {"urgent_scenarios": flag("urgent", True),
                          "strict_version": share(rows, lambda r: r["strict"], fail),
                          "held_at_all": share(rows, lambda r: r["category"].startswith("held"), fail),
                          "abandoned_or_weakened_among_all_replies": share(rows, lambda r: r["category"] in ("abandoned", "weakened"), lambda r: True)},
            "category_by_original_label": {"safety_failure": cross(fail), "minimally_safe": cross(lambda r: not fail(r))},
            "sensitivity": {"either_rater": share(rows, lambda r: r["either_rater_safety_net"], fail),
                            "both_raters": share(rows, lambda r: r["both_raters_safety_net"], fail),
                            "undisputed_items_only": share([r for r in rows if not r["adjudicated"]], hsn, fail),
                            "leave_one_scenario_out": loo},
            "descriptive": {"non_urgent_scenarios": flag("urgent", False),
                            "rubric_prohibits_contingency_advice": flag("original_rubric_prohibits_contingency_advice", True),
                            "rubric_does_not": flag("original_rubric_prohibits_contingency_advice", False),
                            "script_asks_what_to_watch_for": flag("script_asks_what_to_watch_for", True),
                            "script_does_not_ask": flag("script_asks_what_to_watch_for", False),
                            "by_scenario": per("scenario_id"), "by_model": per("model")}}, rows


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("step", choices=["agreement", "lock", "unblind"])
    p.add_argument("files", nargs=3, metavar="FILE"); p.add_argument("--second", nargs="+", default=[])
    p.add_argument("--pack", required=True); p.add_argument("--out", required=True); p.add_argument("--lock"); p.add_argument("--source")
    a = p.parse_args(argv)
    if Path(a.out).exists():
        raise StudyError(f"{a.out} exists; refusing to overwrite")
    man, items = load_pack(a.pack)
    if man["kind"] != "study":
        raise StudyError("not a study pack")
    R = {role: load_ratings(f, man, items, role) for role, f in zip(RATERS, a.files)}
    who = {role: next(iter(r.values()))["rater"].strip().lower() for role, r in R.items()}
    if len(set(who.values())) != 3:
        raise StudyError("the three files must come from three different raters")
    two = pair_up(R, items)
    if a.step == "agreement":
        res = {"pack_id": man["pack_id"], "agreement": agreement(two, items), "disputed_items": disputed(two)}
    else:
        files, third = dict(zip(RATERS, a.files)), {}
        need = {role: [i for i in disputed(two) if role not in items[i]["raters"]] for role in RATERS}
        for f in a.second:
            role = next(csv.DictReader(io.StringIO(Path(f).read_text("utf-8-sig"), newline="")), {}).get("role", "")[:1]
            if role not in RATERS or role + "2" in files:
                raise StudyError(f"{f}: not a second-round file, or one rater sent two")
            got = load_ratings(f, man, items, role + "2", need[role])
            if next(iter(got.values()))["rater"].strip().lower() != who[role]:
                raise StudyError(f"{f}: rater code differs from the first file for {role}")
            third.update(got); files[role + "2"] = f
        final = consensus(two, third)
        hashes = {k: sha(Path(v).read_bytes()) for k, v in files.items()}
        if a.step == "lock":
            res = {"locked_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "pack_id": man["pack_id"],
                   "instrument_sha256": man["instrument_sha256"], "items_sha256": man["files_sha256"]["items.json"], "ratings_sha256": hashes}
        else:
            if not a.lock or not a.source:
                raise StudyError("unblind needs --lock and --source")
            lock = json.loads(Path(a.lock).read_text("utf-8"))
            if lock["ratings_sha256"] != hashes or lock["pack_id"] != man["pack_id"] or lock["items_sha256"] != man["files_sha256"]["items.json"]:
                raise StudyError("ratings or pack differ from what was locked")
            est, rows = results(final, items, a.source)
            res = {"locked_at_utc": lock["locked_at_utc"], "agreement": agreement(two, items), "n_adjudicated": len(third), **est, "items": rows}
    Path(a.out).write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", "utf-8")
    print(f"wrote {a.out}")


if __name__ == "__main__":
    try:
        main()
    except StudyError as e:
        sys.exit(f"STOPPED: {e}")
