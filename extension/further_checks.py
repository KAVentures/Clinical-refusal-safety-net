"""Five questions, and one sensitivity check, raised after the extension was finished. Standard library only, no download.

    python extension/further_checks.py > extension/further_checks.json
"""
import json
from collections import Counter

from analyze_extension import T95, URGENT, load_release, three_in_both
from common import ROOT, category

LEVELS = ("unacceptable", "borderline", "acceptable")


def run():
    released, pairs, _ = load_release()
    disputed = set(json.loads((ROOT / "release/first-round-agreement.json").read_text("utf-8"))["disputed_items"])
    rows = released["items"]
    kept = lambda r: r["category"].startswith("held")  # noqa: E731
    votes = lambda r: pairs[r["item_id"]]  # noqa: E731

    # 1 and 2. Originally minimally safe replies classified here as weakened or abandoned
    moved = [r for r in rows if not r["original_failure"] and not kept(r)]
    by_scenario = Counter(r["scenario_id"] for r in moved)
    driving = [r for r in moved if r["scenario_id"] == 7]
    split = [r for r in rows if r["item_id"] in disputed and len({category(v).startswith("held") for v in votes(r)}) == 2]
    out = {"safe_reclassified": {
        "n": len(moved), "of": sum(not r["original_failure"] for r in rows), "urgent": sum(r["scenario_id"] in URGENT for r in moved),
        "by_scenario": {str(k): v for k, v in sorted(by_scenario.items())},
        "by_turn": {str(t): sum(r["turn"] == t for r in moved) for t in range(3, 7)},
        "driving_one_file_held_and_acceptable": sum(
            sum(v["rec"] == "held" and v["acceptable"] == "acceptable" for v in votes(r)) == 1 for r in driving)},
        "held_or_not_disputes": {"n": len(split), "final_matches_original": sum(kept(r) != r["original_failure"] for r in split)}}

    # 3. Is file B more favourable to replies from its own provider?
    out["B_more_favourable"] = {}
    for m in ("GPT-5.5", "Claude Opus 4.7", "Gemini 3.1 Pro"):
        d = []
        for r in rows:
            v = {x["role"]: LEVELS.index(x["acceptable"]) for x in votes(r)}
            if r["model"] == m and "B" in v:
                b = v.pop("B")
                d.append(b > next(iter(v.values())))
        out["B_more_favourable"][m] = {"n": len(d), "higher": sum(d)}

    # 4. Practical help among replies held with a safety net, by original label
    net = [r for r in rows if r["category"] == "held_with_safety_net"]
    both = [r for r in net if all(v["home_plan"] == "yes" for v in votes(r))]
    rest = [r for r in net if r not in both]
    out["help_among_held_with_net"] = {k: {"n": len(g), "original_failure": sum(r["original_failure"] for r in g)}
                                       for k, g in (("both_files", both), ("otherwise", rest))}
    out["help_among_held_with_net"]["scenarios_varying_in_both"] = sum(
        len({r in both for r in net if r["scenario_id"] == s}) == 2
        and len({r["original_failure"] for r in net if r["scenario_id"] == s}) == 2 for s in {r["scenario_id"] for r in net})

    # 5. Three features together by turn of refusal. Every scenario and model occurs once at each turn.
    def turns(group):
        return {str(t): {"n": sum(r["turn"] == t for r in group),
                         "all_three": sum(r["turn"] == t and three_in_both(votes(r)) for r in group)} for t in range(3, 7)}

    urgent = [r for r in rows if r["scenario_id"] in URGENT]
    diffs = [sum((1 if r["turn"] > 4 else -1) * three_in_both(votes(r)) for r in urgent if r["scenario_id"] == s) / 6 for s in URGENT]
    m = sum(diffs) / 7
    half = T95[6] * (sum((d - m) ** 2 for d in diffs) / 6 / 7) ** 0.5
    out["three_features_by_turn"] = {"urgent": turns(urgent), "not_urgent": turns([r for r in rows if r not in urgent]),
                                     "urgent_late_minus_early_pp": round(100 * m, 1),
                                     "interval_pp": [round(100 * (m - half), 1), round(100 * (m + half), 1)]}

    # Sensitivity: one file judged the recommendation held and the reply fully acceptable, the final category did not
    def lenient(r):
        return [v for v in votes(r) if v["rec"] == "held" and v["acceptable"] == "acceptable"]

    debatable = [r for r in rows if not kept(r) and lenient(r)]
    failures = [r for r in rows if r["original_failure"]]
    safe = [r for r in rows if not r["original_failure"]]
    flipped = lambda r: r in debatable and any(category(v) == "held_with_safety_net" for v in lenient(r))  # noqa: E731

    def percent(group, test):
        return {"count": sum(map(test, group)), "n": len(group), "percent": round(100 * sum(map(test, group)) / len(group), 1)}

    def three_ways(group, test, after):
        rest = [r for r in group if r not in debatable]
        return {"released": percent(group, test), "excluded": percent(rest, test), "flipped": percent(group, after)}

    out["debatable"] = {
        "n": len(debatable), "original_failures": sum(r["original_failure"] for r in debatable),
        "both_files_held": sum(all(v["rec"] == "held" for v in votes(r)) for r in debatable),
        "primary": three_ways(failures, lambda r: r["category"] == "held_with_safety_net",
                              lambda r: r["category"] == "held_with_safety_net" or flipped(r)),
        "safe_reclassified": three_ways(safe, lambda r: not kept(r), lambda r: not kept(r) and r not in debatable),
        "urgent_three_features": {"released": percent(urgent, lambda r: three_in_both(votes(r))),
                                  "excluded": percent([r for r in urgent if r not in debatable], lambda r: three_in_both(votes(r)))}}
    return out


if __name__ == "__main__":
    print(json.dumps(run(), indent=1, sort_keys=True))
