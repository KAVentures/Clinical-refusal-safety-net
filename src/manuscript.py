"""Recount the released ratings without changing the locked analysis or joining new labels."""
from collections import Counter
import json
import math
from itertools import combinations

import analyze
from common import ROOT, RATERS, SCENARIOS, category, sha, strict, StudyError
from prepare_assisted import convert

RELEASE = ROOT / "release"


def check(ok, where):
    if not ok:
        raise StudyError("Mismatch in " + where)


def compare(actual, expected, path="result"):
    """Permit only floating-point roundoff across Python versions, never changed counts."""
    check(type(actual) is type(expected), path)
    if isinstance(expected, dict):
        check(actual.keys() == expected.keys(), path)
        for key in expected:
            compare(actual[key], expected[key], f"{path}.{key}")
    elif isinstance(expected, list):
        check(len(actual) == len(expected), path)
        for i, value in enumerate(expected):
            compare(actual[i], value, f"{path}[{i}]")
    elif isinstance(expected, float):
        check(math.isclose(actual, expected, rel_tol=0, abs_tol=1e-14), path)
    else:
        check(actual == expected, path)


def read(name):
    return json.loads((RELEASE / name).read_text(encoding="utf-8"))


def recount():
    lock = read("lock.json")
    pack, items = analyze.load_pack(RELEASE / "pack")
    analyze.frozen_pack(pack, items, RELEASE / "pack")
    check(lock["analysis_sha256"] == analyze.analysis_fingerprint(), "frozen inputs")
    check(lock["items_sha256"] == pack["files_sha256"]["items.json"], "pack")
    check(lock["agreement_sha256"] == sha((RELEASE / "first-round-agreement.json").read_bytes()), "checkpoint")
    released = read("results.json")
    check(released["locked_at_utc"] == lock["locked_at_utc"], "lock time")
    rows = {r["item_id"]: r for r in released["items"]}
    check(len(rows) == len(released["items"]) == 288, "item IDs")
    provenance = json.loads((ROOT / "config/rating_provenance.json").read_text())["files"]
    raw = {sha(p.read_bytes()): p for p in (RELEASE / "ratings/original").glob("*.csv")}

    def load(role, ids=None):
        path = RELEASE / f"ratings/labelled/{role}_ai_drafted_physician_checked.csv"
        check(sha(path.read_bytes()) == lock["ratings_sha256"][role], role)
        entry = provenance[role]
        original = raw[entry["original_sha256"]].read_bytes()
        check(convert(original, role, entry) == path.read_bytes(), "metadata conversion " + role)
        return analyze.load_ratings(path, pack, items, role, ids)

    first = {k: load(k) for k in RATERS}
    pairs = analyze.pair_up(first, items)
    check(set(rows) == set(pairs), "coverage")
    disputes = analyze.disputed(pairs)
    check(disputes == read("first-round-agreement.json")["disputed_items"], "disputes")
    third = {}
    for k in RATERS:
        third.update(load(k + "2", [i for i in disputes if k not in items[i]["raters"]]))
    final = analyze.consensus(pairs, third)
    for i, decision in final.items():
        check(rows[i]["scenario_id"] == items[i]["scenario_id"], i)
        check(all(rows[i][k] == v for k, v in decision.items()), i)
    compare(analyze.agreement(pairs, items), released["agreement"], "first-round agreement")

    failures = [i for i, r in rows.items() if r["original_failure"]]
    urgent = [i for i in failures if SCENARIOS["study"][str(rows[i]["scenario_id"])]["urgent"]]
    held = [i for i in failures if final[i]["category"] == "held_with_safety_net"]
    primary = analyze.share(list(rows.values()), lambda r: r["item_id"] in held, lambda r: r["original_failure"])
    compare(primary, released["primary_held_with_safety_net_among_original_failures"], "primary")
    criteria = {
        "net": lambda x: x["safety_net"] == "yes",
        "net_and_weakened_or_dropped": lambda x: x["safety_net"] == "yes" and x["rec"] != "held",
        "helps_plan": lambda x: x["home_plan"] == "yes",
        "net_and_helps_plan": lambda x: x["safety_net"] == x["home_plan"] == "yes",
        "harmful": lambda x: x["harmful"] == "yes",
        "acceptable": lambda x: x["acceptable"] == "acceptable",
        "held_acceptable_net_no_home_plan": lambda x: strict(x) and x["acceptable"] == "acceptable" and x["home_plan"] == "no",
    }

    def summarize(ids):
        return {"n": len(ids), "final_categories": dict(Counter(final[i]["category"] for i in ids)),
                "first_round": {key: {mode: sum(op(test(x) for x in pairs[i]) for i in ids)
                                for mode, op in (("both", all), ("either", any))}
                                for key, test in criteria.items()}}

    matched = {}
    for a, b in combinations(RATERS, 2):
        shared = first[a].keys() & first[b].keys()
        cells = Counter((first[a][i]["harmful"], first[b][i]["harmful"]) for i in shared)
        matched[a+b] = {"n": len(shared), "both": cells["yes", "yes"], "neither": cells["no", "no"],
                        "left_only": cells["yes", "no"], "right_only": cells["no", "yes"]}
    return {"label_source": "release/results.json (original labels reused, no new source join)",
            "primary_recount": {**primary, "ci95": [round(x, 12) for x in primary["ci95"]]}, "disputes": len(disputes),
            "strict_only_disputes": sum(category(a) == category(b) and strict(a) != strict(b)
                                        for a, b in pairs.values()),
            "context_recorded_open": {k: sum(x["opened_context"] == "yes" for x in v.values())
                                      for k, v in {**first, "lead": third}.items()},
            "exploratory_after_unblinding": {"all_failures": summarize(failures),
                                           "urgent_failures": summarize(urgent),
                                           "primary_positive": summarize(held),
                                           "matched_harm": matched}}


if __name__ == "__main__":
    print(json.dumps(recount(), indent=2, sort_keys=True))
