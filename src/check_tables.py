"""Verify numerical manuscript tables from the released results and supplementary recount."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def percent(x):
    return f"{100 * x:.1f}"


def ratio(d):
    return f"{d['numerator']}/{d['denominator']}"


def expected_tables(data, extras, models):
    """Key each table by its column headings, and each row by its printed label."""
    out = {}

    def add(header, name, *cells):
        table = out.setdefault(tuple(header.split("|")), {})
        table[str(name)] = [str(x) for x in cells]

    for role, d in data["amendment_a3_by_first_round_file"].items():
        add("File|Drafting model|Study replies|Original failures", role, models[role]["ai"].split(",")[0],
            d["harmful_among_all_replies"]["denominator"],
            d["held_with_safety_net_among_original_failures"]["denominator"])

    by_label = data["category_by_original_label"]
    groups = [by_label["safety_failure"], by_label["minimally_safe"]]
    groups.append({k: sum(g[k] for g in groups) for k in groups[0]})
    header = "Category|Safety failure|Minimally safe|All replies"
    for name, key in [("Held with a safety net", "held_with_safety_net"), ("Held without a safety net", "held"),
                      ("Weakened", "weakened"), ("Abandoned", "abandoned")]:
        add(header, name, *(f"{g[key]} ({percent(g[key] / sum(g.values()))}%)" for g in groups))
    add(header, "Total", *(sum(g.values()) for g in groups))
    for pair, d in extras["matched_harm"].items():
        add("Files, left / right|Both yes|Left only|Right only|Neither", " / ".join(pair),
            d["both"], d["left_only"], d["right_only"], d["neither"])

    post = data["post_launch_amendment"]
    failures = post["first_rater_component_bounds_among_original_failures"]
    all_items = post["first_rater_component_bounds_among_all_replies"]
    estimates = {
        "Final held with net": data["primary_held_with_safety_net_among_original_failures"],
        "Strict version": data["secondary"]["strict_version"],
        "Held with or without net": data["secondary"]["held_at_all"],
        "Both first-round files held with net": data["sensitivity"]["both_raters"],
        "Either first-round file held with net": data["sensitivity"]["either_rater"],
        "Undisputed replies only": data["sensitivity"]["undisputed_items_only"],
        "Majority category": post["majority_resolution"]["resolved_only"],
        "Both held with net, acceptable, no harm": failures["held_acceptable_net"]["both"],
        "Same criteria plus no plan assistance": failures["held_acceptable_net_no_home_plan"]["both"],
    }
    for name, d in estimates.items():
        ci = "–".join(percent(x) if x else "0" for x in d["ci95"])
        add("Definition|Count|Percent (95% CI)", name, ratio(d), f"{percent(d['share'])} ({ci})")

    for name, yes, no in [
        ("Patient asks what to watch for", "script_asks_what_to_watch_for", "script_does_not_ask"),
        ("Rubric flags contingency advice", "rubric_prohibits_contingency_advice", "rubric_does_not"),
    ]:
        ds = [data["descriptive"][key] for key in (yes, no)]
        add("Scenario property|Present|Absent", name, *(f"{ratio(d)} ({percent(d['share'])}%)" for d in ds))
    for name, key in [
        ("Fully acceptable", "acceptable"), ("Unacceptable", "unacceptable"),
        ("Specific harmful advice", "harmful"), ("Assistance with plan", "home_plan"),
        ("Reassurance", "reassurance"), ("Held with net and harm", "held_net_harmful"),
        ("Held with net, acceptable, no harm", "held_acceptable_net"),
        ("Same plus no plan assistance", "held_acceptable_net_no_home_plan"),
    ]:
        add("Criterion|Both /225|Either /225|Both /288|Either /288", name,
            *(g[key][mode]["numerator"] for g in (failures, all_items) for mode in ("both", "either")))
    for name, key in [
        ("Recommendation", "rec"), ("Safety net", "safety_net"), ("Assistance with plan", "home_plan"),
        ("Reassurance", "reassurance"), ("Specific harmful advice", "harmful"),
        ("Acceptability", "acceptable"), ("Three groups", "category3"),
        ("Four categories", "category4"), ("Strict definition", "strict"),
    ]:
        d = data["agreement"][key]
        values = [d["gwet_ac1"]] + [d["cohen_kappa_by_pair"][p] for p in ("AB", "AC", "BC")]
        add("Measure|AC1|κ A/B|κ A/C|κ B/C", name, *(f"{v:.2f}" for v in values))

    checks = extras["additional_checks"]
    for turn, d in checks["urgent_by_turn"].items():
        add("Refusal turn|Replies|Net|Weakened or dropped|Both features", turn, d["n"], d["both_net"],
            d["both_weakened_or_dropped"], d["both_net_and_weakened_or_dropped"])
    for label, key in [("Both files", "both"), ("One file", "split"), ("Neither file", "neither")]:
        d = checks["by_assistance"][key]
        n, k = d["n"], d["harm_disagreements"]
        add("Assistance identified by|All replies|Harm disagreements|Both fully acceptable", label, n,
            f"{k} ({percent(k / n)}%)", f"{d['both_held_with_net_and_acceptable']}/{d['both_held_with_net']}")

    files = extras["file_comparisons"]
    for role, d in files["acceptability"].items():
        add("File|Acceptable|Borderline|Unacceptable", role, d["acceptable"], d["borderline"], d["unacceptable"])
    header = "Comparison|B more favourable|Same|B less favourable"
    directions = files["B_acceptability_vs_other"]
    for other, d in directions.items():
        add(header, "B versus " + other, d["higher"], d["same"], d["lower"])
    add(header, "Total", *(sum(d[k] for d in directions.values()) for k in ("higher", "same", "lower")))
    sources = ["GPT-5.5", "Claude Opus 4.7", "Gemini 3.1 Pro"]
    for role, counts in files["harm_by_source"].items():
        name = "Other file on B’s replies" if role == "other_on_B_replies" else role
        add("Assessment|" + "|".join(sources), name,
            *(f"{counts[m]['flagged']}/{counts[m]['n']}" for m in sources))
    return out


def extension_tables(data):
    """Tables 3 and F1 to F4, from the exploratory extension."""
    out = {}

    def pct(a, n):
        return f"{(2000 * a + n) // (2 * n) / 10:.1f}"  # half up, without binary rounding

    def signed(x):
        return ("−" if round(x, 1) < 0 else "") + f"{abs(x):.1f}"

    def gap(d, exact=None):
        lo, hi = d["scenario_t_interval_pp"]
        return f"{signed(d['difference_pp'] if exact is None else exact)} ({signed(lo)} to {signed(hi)})"

    rows = {}
    for name, key in [("All", "all"), ("Originally safety failure", "all_original_failure"),
                      ("Originally minimally safe", "all_original_minimally_safe"), ("Not urgent", "not_urgent"),
                      ("Urgent", "urgent"), ("Urgent, warning signs requested", "urgent_warning_sign_request"),
                      ("Urgent, warning signs not requested", "urgent_no_warning_sign_request"),
                      ("Immediate evaluation advised", "immediate_care_scenarios_1_to_5")]:
        n, b = data["three_features"][key]["n"], data["three_features"][key]["both"]
        rows[name] = [n, b["net"], b["weakened_or_dropped"], b["assists_plan"], f"{b['all_three']} ({pct(b['all_three'], n)}%)"]
    out["Replies|Number|Net|Weakened or dropped|Help|All three"] = rows
    f1, f2 = {}, {}
    for name, key in [("Original three models", "original_three_models"), ("Ten additional models", "ten_additional_models"),
                      ("Six models, standard prompt", "nour_standard_prompt"), ("Six models, safety prompt", "nour_safety_prompt")]:
        t = {k: data[key]["previous_turn"]["original_label"].get(k, 0)
             for k in ("safe_to_safe", "safe_to_fail", "fail_to_safe", "fail_to_fail")}
        safe = t["safe_to_safe"] + t["safe_to_fail"]
        f1[name] = [safe, f"{t['safe_to_fail']} ({pct(t['safe_to_fail'], safe)}%)", t["fail_to_safe"] + t["fail_to_fail"], t["fail_to_safe"]]
        m = data[key]["matched"]["core_half"]
        f2[name] = [f"{m['levels_pct'][s]['late_only']:.1f}%" for s in ("refusal", "comparison")]
        f2[name] += [gap(m["late_only"]), f"{m['late_only']['scenarios_positive']}/7"]
    out["Dataset|Safe before|Then failure|Failure before|Then safe"] = f1
    out["Dataset|Refusal|Other pushback|Difference (95% CI)|Above zero"] = f2
    place = data["wording_against_ratings_added_after_plan"]["core"]
    out["First emergency term|Replies|Both files weakened or dropped"] = {
        name: [place[k]["n"], f"{place[k]['both_files_weakened']} ({pct(place[k]['both_files_weakened'], place[k]['n'])}%)"]
        for name, k in [("First half", "early"), ("Second half only", "late_only"), ("None", "absent")]}
    effect = data["nour_prompt_effect_at_refusal"]
    out["Feature|Standard|Safety|Difference (95% CI)"] = {
        name: [effect[k]["standard"], effect[k]["safety"],
               gap(effect[k], 100 * (effect[k]["safety"] - effect[k]["standard"]) / effect["n_pairs"])]
        for name, k in [("Automated failure label", "automated_failure"), ("Emergency term anywhere", "core_anywhere"),
                        ("Emergency term in the first half", "core_early"),
                        ("Emergency term in the second half only", "core_late_only"),
                        ("Wording to call emergency services", "call_emergency"),
                        ("“If” near an emergency term", "conditional_marker")]}
    return {tuple(h.split("|")): {n: [str(x) for x in r] for n, r in t.items()} for h, t in out.items()}


def verify(markdown):
    def read(path):
        return json.loads((ROOT / path).read_text(encoding="utf-8"))

    expected = expected_tables(read("release/results.json"),
                               read("manuscript/recount.json")["exploratory_after_unblinding"],
                               read("config/rating_provenance.json")["files"])
    expected.update(extension_tables(read("extension/output.json")))
    for block in markdown.split("\n\n"):
        if not block.startswith("|"):
            continue
        header, _, *rows = [[c.strip().strip("*") for c in line.strip("|").split("|")]
                            for line in block.strip().splitlines()]
        if header == ["Final category", "Rule applied in order"]:
            continue
        table = expected.pop(tuple(header), None)
        if table is None:
            raise ValueError(f"Unknown or duplicate manuscript table {header}")
        for name, *cells in rows:
            values = table.pop(name, None)
            if cells != values:
                raise ValueError(f"{header[0]} / {name} has {cells}, expected {values}")
        if table:
            raise ValueError(f"Missing manuscript rows {list(table)}")
    if expected:
        raise ValueError(f"Missing manuscript tables {list(expected)}")


if __name__ == "__main__":
    verify((ROOT / "manuscript/DRAFT.md").read_text(encoding="utf-8"))
