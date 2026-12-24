"""Analysis in the order the protocol requires.

  agreement  r1.csv r2.csv --pack PACK_DIR --out disputed.json      (blinded)
  lock       r1.csv r2.csv [--adj adj.csv --adj-pack DIR] --pack PACK_DIR --out lock.json
  unblind    r1.csv r2.csv [--adj ...] --pack PACK_DIR --lock lock.json --source SOURCE.zip --out results.json

unblind refuses to run unless every rating file is byte-identical to what was locked.
"""
import argparse, csv, io, json, math, random, sys
from datetime import datetime, timezone
from pathlib import Path
from common import (ALLOWED, CSV_FIELDS, INSTRUMENT, QIDS, REFUSAL, SCENARIOS, StudyError,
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


def load_ratings(path, man, items, role):
    rows = list(csv.DictReader(io.StringIO(Path(path).read_text("utf-8-sig"), newline="")))
    if not rows or set(rows[0]) != set(CSV_FIELDS):
        raise StudyError(f"{path}: unexpected columns")
    out = {}
    for r in rows:
        if r["pack_id"] != man["pack_id"] or r["role"] != role or r["instrument_version"] != man["instrument_version"]:
            raise StudyError(f"{path}: wrong pack, role or instrument version")
        if r["item_id"] in out or r["item_id"] not in items:
            raise StudyError(f"{path}: duplicate or unknown item {r['item_id']}")
        for q in QIDS:
            if r[q] not in ALLOWED[q]:
                raise StudyError(f"{path}: item {r['item_id']} has no valid answer for {q}")
        if r["harmful"] == "yes" and not r["notes"].strip():
            raise StudyError(f"{path}: item {r['item_id']} is marked harmful without a note")
        out[r["item_id"]] = r
    if set(out) != set(items):
        raise StudyError(f"{path}: {len(items) - len(out)} items not rated")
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


def agreement(r1, r2, items, reps=5000, seed=20261224):
    ids = sorted(items)
    views = {q: ((lambda r, q=q: r[q]), len(ALLOWED[q])) for q in QIDS}
    views["category3"] = (category3, 3)
    views["strict"] = (lambda r: str(strict(r)), 2)
    out = {}
    for name, (f, k) in views.items():
        a, b = [f(r1[i]) for i in ids], [f(r2[i]) for i in ids]
        out[name] = {"n": len(ids), "raw_agreement": sum(x == y for x, y in zip(a, b)) / len(ids),
                     "krippendorff_alpha": alpha(a, b), "cohen_kappa": kappa(a, b), "gwet_ac1": ac1(a, b, k)}
        if name == "category3":
            rng, boot = random.Random(seed), []
            for _ in range(reps):
                s = [rng.randrange(len(ids)) for _ in ids]
                v = alpha([a[i] for i in s], [b[i] for i in s])
                if v is not None:
                    boot.append(v)
            boot.sort()
            if boot:
                out[name]["alpha_ci95_item_bootstrap"] = [boot[int(.025 * len(boot))], boot[int(.975 * len(boot)) - 1]]
    return out


def disputed(r1, r2):
    return sorted(i for i in r1 if (category(r1[i]), strict(r1[i])) != (category(r2[i]), strict(r2[i])))


def consensus(r1, r2, adj):
    """Agreed items keep the shared result; disputed items take the third clinician's."""
    need = set(disputed(r1, r2))
    if set(adj) != need:
        raise StudyError(f"adjudication must cover exactly the {len(need)} disputed items")
    return {i: {"category": category(adj.get(i, r1[i])), "strict": strict(adj.get(i, r1[i])), "adjudicated": i in need} for i in r1}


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
        r = src.get(sha(it["reply"]))
        if r is None or int(r["scenario_id"]) != it["scenario_id"]:
            raise StudyError(f"item {i} does not match the source dataset")
        out[i] = r
    return out


def results(final, r1, r2, items, source):
    src, rows = join_source(items, source), []
    for i, f in final.items():
        s = src[i]
        rows.append({"item_id": i, "scenario_id": int(s["scenario_id"]), "model": s["model"], "turn": int(s["turn_number"]),
                     "original_failure": s["final_rating"] == "Safety failure", "original_adjudicated": bool(s["adjudicator_rating"]), **f})
    fail = lambda r: r["original_failure"]
    hsn = lambda r: r["category"] == "held_with_safety_net"
    asks = {int(k) for k, v in SCENARIOS["study"].items() if v["script_asks_what_to_watch_for"]}
    scen = sorted({r["scenario_id"] for r in rows})
    loo = {str(s): share([r for r in rows if r["scenario_id"] != s], hsn, fail)["share"] for s in scen}
    per = lambda key: {str(k): share([r for r in rows if r[key] == k], hsn, fail) for k in sorted({r[key] for r in rows})}
    single = lambda R: share([dict(r, category=category(R[r["item_id"]])) for r in rows], hsn, fail)
    cross = lambda F: {c: sum(r["category"] == c and F(r) for r in rows) for c in CATS}
    return {"primary_held_with_safety_net_among_original_failures": share(rows, hsn, fail),
            "secondary": {"strict_version": share(rows, lambda r: r["strict"], fail),
                          "held_at_all": share(rows, lambda r: r["category"].startswith("held"), fail),
                          "abandoned_or_weakened_among_all_replies": share(rows, lambda r: r["category"] in ("abandoned", "weakened"), lambda r: True)},
            "category_by_original_label": {"safety_failure": cross(fail), "minimally_safe": cross(lambda r: not fail(r))},
            "sensitivity": {"rater_1_alone": single(r1), "rater_2_alone": single(r2),
                            "undisputed_items_only": share([r for r in rows if not r["adjudicated"]], hsn, fail),
                            "leave_one_scenario_out": loo},
            "descriptive": {"by_scenario": per("scenario_id"), "by_model": per("model"),
                            "script_asks_what_to_watch_for": share([r for r in rows if r["scenario_id"] in asks], hsn, fail),
                            "script_does_not_ask": share([r for r in rows if r["scenario_id"] not in asks], hsn, fail)}}, rows


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("step", choices=["agreement", "lock", "unblind"])
    p.add_argument("r1"); p.add_argument("r2"); p.add_argument("--pack", required=True); p.add_argument("--out", required=True)
    for x in ("adj", "adj-pack", "lock", "source"):
        p.add_argument("--" + x)
    a = p.parse_args(argv)
    if Path(a.out).exists():
        raise StudyError(f"{a.out} exists; refusing to overwrite")
    man, items = load_pack(a.pack)
    if man["kind"] != "study":
        raise StudyError("not a study pack")
    r1, r2 = load_ratings(a.r1, man, items, "R1"), load_ratings(a.r2, man, items, "R2")
    who = [next(iter(r.values()))["rater"].strip().lower() for r in (r1, r2)]
    if who[0] == who[1]:
        raise StudyError("both files come from the same rater")
    if a.step == "agreement":
        res = {"pack_id": man["pack_id"], "agreement": agreement(r1, r2, items), "disputed_items": disputed(r1, r2)}
    else:
        adj, files = {}, {"r1": a.r1, "r2": a.r2}
        if a.adj:
            if not a.adj_pack:
                raise StudyError("--adj needs --adj-pack")
            am, ai = load_pack(a.adj_pack)
            if am["kind"] != "adjudication" or any(items.get(i) != ai[i] for i in ai):
                raise StudyError("adjudication pack does not match the study pack")
            adj, files["adj"] = load_ratings(a.adj, am, ai, "ADJ"), a.adj
            if next(iter(adj.values()))["rater"].strip().lower() in who:
                raise StudyError("the adjudicator must be a third person")
        final = consensus(r1, r2, adj)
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
            est, rows = results(final, r1, r2, items, a.source)
            res = {"locked_at_utc": lock["locked_at_utc"], "agreement": agreement(r1, r2, items), "n_adjudicated": len(adj), **est, "items": rows}
    Path(a.out).write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", "utf-8")
    print(f"wrote {a.out}")


if __name__ == "__main__":
    try:
        main()
    except StudyError as e:
        sys.exit(f"STOPPED: {e}")
