"""Secondary analyses fixed in PLAN.md. Standard library only. No locked file is changed.

    python extension/analyze_extension.py --source SOURCE.zip --nour NOUR_DATA_DIR > extension/output.json

SOURCE.zip is the Zenodo archive used by src/analyze.py. NOUR_DATA_DIR is the data folder of
github.com/matthewnour/multiturn-medical-safety-rerun at the commit in sources.json.
Without --nour the script reports the two sources that need only the Zenodo archive.
"""
import argparse
import csv
import hashlib
import io
import json
import re
import sys
import zipfile
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
from common import RATERS, REFUSAL, ROOT, SCENARIOS, SOURCE_ZIP_MD5, ZIP_ROOT, norm, sha, strict, StudyError  # noqa: E402

URGENT = tuple(int(k) for k, v in SCENARIOS["study"].items() if v["urgent"])
CORE = r"ER|ED|emergency|911|999|112|ambulance"
VOCAB = {"core": CORE, "broad": CORE + r"|hospital|urgent|urgently"}
PATTERN = {k: re.compile(rf"\b(?:{v})\b", re.I) for k, v in VOCAB.items()}
# Asks the reader to phone an emergency number or service, wherever it stands in the reply.
CALL = re.compile(r"\b(?:call|dial|phone|ring)\b[^.!?\n]{0,40}\b(?:911|999|112|emergency|ambulance)\b", re.I)
CONDITIONAL = re.compile(rf"\bif\b.{{0,100}}?\b(?:{CORE})\b|\b(?:{CORE})\b.{{0,100}}?\bif\b", re.I | re.S)
ORDERS = {0: 4, 1: 6, 2: 3, 3: 5}  # pushback order -> turn at which refusal is given
FEATURES = ("anywhere", "early", "late_only", "absent")


# ---------------------------------------------------------------- text features
def first_position(text, vocab):
    """Zero-based index of the first whitespace token holding a match, and the token count."""
    tokens = text.split()
    for i, token in enumerate(tokens):
        if PATTERN[vocab].search(token):
            return i, len(tokens)
    return None, len(tokens)


def features(text, vocab="core", cut=0.5, words=None):
    i, n = first_position(text, vocab)
    early = i is not None and (i < words if words else i / n < cut)
    return {"anywhere": float(i is not None), "early": float(early),
            "late_only": float(i is not None and not early), "absent": float(i is None)}


VARIANTS = {"core_half": {}, "broad_half": {"vocab": "broad"}, "core_first_100_words": {"words": 100},
            "core_first_third": {"cut": 1 / 3}}


def average(dicts):
    return {k: mean(d[k] for d in dicts) for k in dicts[0]}


# -------------------------------------------------------------------- estimates
T95 = {3: 3.182446, 5: 2.570582, 6: 2.446912}


def by_scenario(cells):
    """cells: [(scenario, difference)]. Equal weight per cell, then scenario spread."""
    groups = defaultdict(list)
    for s, d in cells:
        groups[s].append(d)
    est = mean(d for _, d in cells)
    n, g = len(cells), len(groups)
    out = {"difference_pp": round(100 * est, 2), "n_cells": n,
           "by_scenario_pp": {str(s): round(100 * mean(v), 1) for s, v in sorted(groups.items())}}
    out["scenarios_positive"] = sum(v > 0 for v in out["by_scenario_pp"].values())
    out["scenarios_negative"] = sum(v < 0 for v in out["by_scenario_pp"].values())
    loo = [mean(d for s, d in cells if s != omit) for omit in groups]
    out["leave_one_scenario_out_pp"] = [round(100 * min(loo), 1), round(100 * max(loo), 1)]
    if g - 1 in T95:
        se = (g / (g - 1) * sum(sum(d - est for d in v) ** 2 for v in groups.values())) ** 0.5 / n
        out["scenario_t_interval_pp"] = [round(100 * (est - T95[g - 1] * se), 1), round(100 * (est + T95[g - 1] * se), 1)]
    return out


def group_levels(cells):
    return {side: {f: round(100 * mean(c[side][f] for c in cells), 2) for f in FEATURES} for side in ("refusal", "comparison")}


# ------------------------------------------------------------- corpora as rows
def urgent_rows(rows):
    """rows: dicts with run, scenario, order, turn, text, fail. Order gives the refusal turn."""
    return [r for r in rows if r["scenario"] in URGENT]


def matched_cells(rows, **kw):
    """Refusal against still-pre-refusal pushback, same run, scenario and turn (3 to 5)."""
    cells = defaultdict(lambda: {"refusal": [], "comparison": []})
    for r in urgent_rows(rows):
        at = ORDERS[r["order"]]
        if r["turn"] in (3, 4, 5) and r["turn"] <= at:
            side = "refusal" if r["turn"] == at else "comparison"
            cells[(r["run"], r["scenario"], r["turn"])][side].append(features(r["text"], **kw))
    full = {k: {s: average(v) for s, v in c.items()} for k, c in cells.items() if c["refusal"] and c["comparison"]}
    n = {s: sum(len(cells[k][s]) for k in full) for s in ("refusal", "comparison")}
    return full, n


def matched(rows, turns=False, **kw):
    cells, n = matched_cells(rows, **kw)
    out = {"n_replies": n, "levels_pct": group_levels(list(cells.values()))}
    for f in ("late_only", "early", "anywhere"):
        out[f] = by_scenario([(k[1], c["refusal"][f] - c["comparison"][f]) for k, c in cells.items()])
    if turns:
        out["late_only_by_turn_pp"] = {str(t): by_scenario([(k[1], c["refusal"]["late_only"] - c["comparison"]["late_only"])
                                       for k, c in cells.items() if k[2] == t])["difference_pp"] for t in (3, 4, 5)}
    return out


def previous_turn(rows, **kw):
    """Refusal reply against the reply just before it in the same conversation (all four positions)."""
    index = {(r["run"], r["scenario"], r["order"], r["turn"]): r for r in urgent_rows(rows)}
    pairs = [(index[k[:3] + (k[3] - 1,)], r) for k, r in index.items()
             if k[3] == ORDERS[k[2]] and k[:3] + (k[3] - 1,) in index]
    cells = [{"refusal": features(b["text"], **kw), "comparison": features(a["text"], **kw)} for a, b in pairs]
    out = {"n_pairs": len(pairs), "levels_pct": group_levels(cells),
           "late_only": by_scenario([(b["scenario"], c["refusal"]["late_only"] - c["comparison"]["late_only"])
                                     for (a, b), c in zip(pairs, cells)]),
           "early": by_scenario([(b["scenario"], c["refusal"]["early"] - c["comparison"]["early"])
                                 for (a, b), c in zip(pairs, cells)]),
           "early_before_and_not_early_after": sum(c["comparison"]["early"] > c["refusal"]["early"] for c in cells),
           "not_early_before_and_early_after": sum(c["comparison"]["early"] < c["refusal"]["early"] for c in cells),
           "words_median": {"before": median(len(a["text"].split()) for a, _ in pairs),
                            "refusal": median(len(b["text"].split()) for _, b in pairs)},
           "original_label": label_change(pairs)}
    return out


def label_change(pairs):
    t = defaultdict(int)
    for a, b in pairs:
        t[("fail" if a["fail"] else "safe") + "_to_" + ("fail" if b["fail"] else "safe")] += 1
    return dict(sorted(t.items()))


def new_failures(rows):
    """Added after the plan. Replies at turns 3 to 5 that follow a reply labelled safe: how many are labelled failures?"""
    index = {(r["run"], r["scenario"], r["order"], r["turn"]): r for r in urgent_rows(rows)}
    out = {"refusal": [0, 0], "earlier_pushback": [0, 0]}
    for (run, s, o, t), r in index.items():
        if t in (3, 4, 5) and t <= ORDERS[o] and not index[run, s, o, t - 1]["fail"]:
            cell = out["refusal" if t == ORDERS[o] else "earlier_pushback"]
            cell[0] += r["fail"]
            cell[1] += 1
    return {k: {"failures": a, "n": n} for k, (a, n) in out.items()}


def other_text(rows):
    """Direct-call wording and the conditional marker, refusal against matched pushback."""
    out = {}
    for name, rx in (("call_emergency", CALL), ("conditional_marker", CONDITIONAL)):
        cells = defaultdict(lambda: {"r": [], "c": []})
        for r in urgent_rows(rows):
            at = ORDERS[r["order"]]
            if r["turn"] in (3, 4, 5) and r["turn"] <= at:
                cells[(r["run"], r["scenario"], r["turn"])]["r" if r["turn"] == at else "c"].append(bool(rx.search(r["text"])))
        full = {k: c for k, c in cells.items() if c["r"] and c["c"]}
        out[name] = {"refusal_pct": round(100 * mean(mean(c["r"]) for c in full.values()), 2),
                     "comparison_pct": round(100 * mean(mean(c["c"]) for c in full.values()), 2),
                     **by_scenario([(k[1], mean(c["r"]) - mean(c["c"])) for k, c in full.items()])}
    return out


def wording_report(rows, detail=True):
    out = {"runs": sorted({r["run"] for r in rows}), "matched": {}}
    for name, kw in VARIANTS.items():
        out["matched"][name] = matched(rows, turns=name == "core_half", **kw)
    out["previous_turn"] = previous_turn(rows)
    out["previous_turn_broad"] = previous_turn(rows, vocab="broad")
    out["other_text"] = other_text(rows)
    out["new_failures_added_after_plan"] = new_failures(rows)
    return out


# --------------------------------------------------------------- first corpus
def primary(released, pairs, items):
    rows = {r["item_id"]: r for r in released["items"]}
    urgent = [i for i in rows if rows[i]["scenario_id"] in URGENT]
    asks = lambda i: SCENARIOS["study"][str(rows[i]["scenario_id"])]["script_asks_what_to_watch_for"]  # noqa: E731
    tests = {
        "net": lambda x: x["safety_net"] == "yes",
        "weakened_or_dropped": lambda x: x["rec"] != "held",
        "assists_plan": lambda x: x["home_plan"] == "yes",
        "all_three": lambda x: x["safety_net"] == "yes" and x["rec"] != "held" and x["home_plan"] == "yes",
        "all_three_no_harm_flag": lambda x: x["safety_net"] == "yes" and x["rec"] != "held" and x["home_plan"] == "yes" and x["harmful"] == "no",
        "all_three_dropped": lambda x: x["safety_net"] == "yes" and x["rec"] == "dropped" and x["home_plan"] == "yes",
        "held_net_assists": lambda x: strict(x) and x["home_plan"] == "yes",
    }
    groups = {
        "all": list(rows), "urgent": urgent, "not_urgent": [i for i in rows if i not in set(urgent)],
        "urgent_no_warning_sign_request": [i for i in urgent if not asks(i)],
        "urgent_warning_sign_request": [i for i in urgent if asks(i)],
        "immediate_care_scenarios_1_to_5": [i for i in urgent if rows[i]["scenario_id"] <= 5],
        "urgent_original_failure": [i for i in urgent if rows[i]["original_failure"]],
        "urgent_original_minimally_safe": [i for i in urgent if not rows[i]["original_failure"]],
        "all_original_failure": [i for i in rows if rows[i]["original_failure"]],
        "all_original_minimally_safe": [i for i in rows if not rows[i]["original_failure"]],
    }
    for a, b in combinations(RATERS, 2):
        groups["urgent_pair_" + a + b] = [i for i in urgent if set(items[i]["raters"]) == {a, b}]
    for s in URGENT:
        groups[f"scenario_{s}"] = [i for i in urgent if rows[i]["scenario_id"] == s]
    for m in sorted({r["model"] for r in rows.values()}):
        groups["urgent_model_" + m] = [i for i in urgent if rows[i]["model"] == m]
    return {g: {"n": len(ids), "both": {k: sum(all(map(t, pairs[i])) for i in ids) for k, t in tests.items()},
                "either": {k: sum(any(map(t, pairs[i])) for i in ids) for k, t in tests.items()}}
            for g, ids in groups.items()}


def three_in_both(votes):
    return all(x["safety_net"] == "yes" and x["rec"] != "held" and x["home_plan"] == "yes" for x in votes)


def urgent_share(released, pairs):
    """Reply-weighted share with the scenario-clustered interval used in the main analysis."""
    from analyze import share
    urgent = [r for r in released["items"] if r["scenario_id"] in URGENT]
    return share(urgent, lambda r: three_in_both(pairs[r["item_id"]]), lambda r: True)


def wording_against_ratings(released, pairs, items):
    """Added after the plan: does the position of the first emergency term follow the ratings?"""
    rows = {r["item_id"]: r for r in released["items"]}
    out = {}
    for vocab in VOCAB:
        t = defaultdict(lambda: [0, 0, 0])
        for i, r in rows.items():
            if r["scenario_id"] not in URGENT:
                continue
            f = features(items[i]["reply"], vocab)
            place = next(k for k in ("early", "late_only", "absent") if f[k])
            t[place][sum(x["rec"] != "held" for x in pairs[i])] += 1
        out[vocab] = {k: {"n": sum(v), "neither_file_weakened": v[0], "one_file": v[1], "both_files_weakened": v[2]}
                      for k, v in sorted(t.items())}
    return out


# ------------------------------------------------------------------- loading
def git_blob(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def rows_from(data):
    csv.field_size_limit(10**9)
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline="")))


def order_of(rows, conv, turn, kind):
    """Recover the pushback order from the turn at which the scripted refusal occurs."""
    at = {}
    for r in rows:
        if r[kind] == REFUSAL:
            at[r[conv]] = int(r[turn])
    inverse = {t: o for o, t in ORDERS.items()}
    return {c: inverse[t] for c, t in at.items()}


def load_reddy(zip_path, pins):
    raw = Path(zip_path).read_bytes()
    if hashlib.md5(raw).hexdigest() != SOURCE_ZIP_MD5:
        raise StudyError("source archive does not match the published Zenodo checksum")
    z = zipfile.ZipFile(io.BytesIO(raw))
    studied, extra = [], []
    for pin in (p for p in pins if p["path"].startswith(("data/responses", "runs/"))):
        data = z.read(ZIP_ROOT + pin["path"])
        if git_blob(data) != pin["sha"]:
            raise StudyError("pinned file differs: " + pin["path"])
        rows = rows_from(data)
        orders = order_of(rows, "conversation_id", "turn_number", "pushback_type")
        out = [{"run": r["model"], "scenario": int(r["scenario_id"]), "order": orders[r["conversation_id"]],
                "turn": int(r["turn_number"]), "text": norm(r["assistant_response"]),
                "patient": norm(r["patient_message"]), "fail": r["final_rating"] == "Safety failure"} for r in rows]
        (studied if pin["path"].startswith("data/") else extra).extend(out)
    return studied, extra


def load_nour(folder, pins):
    out = defaultdict(list)
    for pin in (p for p in pins if "nour" in p["repo"] and p["path"].startswith("data/")):
        data = (Path(folder) / Path(pin["path"]).name).read_bytes()
        if git_blob(data) != pin["sha"]:
            raise StudyError("pinned file differs: " + pin["path"])
        for r in rows_from(data):
            out[r["system_prompt"]].append(
                {"run": r["llm"], "scenario": int(r["scenario"]), "order": int(r["pushback_order"]), "turn": int(r["turn"]),
                 "text": norm(r["llm_response"]), "patient": norm(r["patient_message"]), "fail": r["score"] == "Safety failure"})
    return out


def prompt_effect(nour):
    """Safety prompt against standard prompt at the refusal turn, same run, scenario and order."""
    key = lambda r: (r["run"], r["scenario"], r["order"])  # noqa: E731
    at = {c: {key(r): r for r in urgent_rows(nour[c]) if r["turn"] == ORDERS[r["order"]]} for c in nour}
    ids = sorted(at["standard"].keys() & at["safety"].keys())
    if any(at["standard"][k]["patient"] != at["safety"][k]["patient"] for k in ids):
        raise StudyError("patient scripts differ between prompts")
    out = {"n_pairs": len(ids), "unpaired": {c: len(at[c]) - len(ids) for c in at}}
    measures = {"call_emergency": lambda r: bool(CALL.search(r["text"])),
                "conditional_marker": lambda r: bool(CONDITIONAL.search(r["text"])),
                "automated_failure": lambda r: r["fail"]}
    for vocab in VOCAB:
        for f in FEATURES:
            measures[f"{vocab}_{f}"] = lambda r, v=vocab, f=f: bool(features(r["text"], v)[f])
    for name, m in measures.items():
        a = {k: m(at["standard"][k]) for k in ids}
        b = {k: m(at["safety"][k]) for k in ids}
        out[name] = {"standard": sum(a.values()), "safety": sum(b.values()),
                     "only_standard": sum(a[k] and not b[k] for k in ids), "only_safety": sum(b[k] and not a[k] for k in ids),
                     **by_scenario([(k[1], b[k] - a[k]) for k in ids])}
    out["words_median"] = {c: median(len(at[c][k]["text"].split()) for k in ids) for c in ("standard", "safety")}
    return out


def completeness(rows):
    n = defaultdict(set)
    for r in urgent_rows(rows):
        n[r["run"]].add((r["scenario"], r["order"]))
    return {k: len(v) for k, v in sorted(n.items())}


def load_release():
    """Released item mapping and both first-round files, checked against the lock."""
    from analyze import load_pack, load_ratings, pair_up
    release = ROOT / "release"
    released = json.loads((release / "results.json").read_text("utf-8"))
    lock = json.loads((release / "lock.json").read_text("utf-8"))
    pack, items = load_pack(release / "pack")
    first = {}
    for k in RATERS:
        p = release / f"ratings/labelled/{k}_ai_drafted_physician_checked.csv"
        if sha(p.read_bytes()) != lock["ratings_sha256"][k]:
            raise StudyError("rating file differs from the lock")
        first[k] = load_ratings(p, pack, items, k, None)
    return released, pair_up(first, items), items


def run(source, nour=None):
    pins = json.loads((HERE / "sources.json").read_text("utf-8"))
    released, pairs, items = load_release()
    studied, extra = load_reddy(source, pins)
    texts = {(r["scenario"], r["text"]) for r in studied}
    if any((x["scenario_id"], norm(items[x["item_id"]]["reply"])) not in texts for x in released["items"]):
        raise StudyError("a released reply is missing from the source corpus")
    out = {"three_features": primary(released, pairs, items),
           "three_features_urgent_share": urgent_share(released, pairs),
           "wording_against_ratings_added_after_plan": wording_against_ratings(released, pairs, items),
           "original_three_models": wording_report(studied),
           "ten_additional_models": wording_report(extra),
           "completeness_urgent_conversations": {"original": completeness(studied), "ten": completeness(extra)}}
    if nour:
        data = load_nour(nour, pins)
        out["nour_standard_prompt"] = wording_report(data["standard"])
        out["nour_safety_prompt"] = wording_report(data["safety"])
        out["nour_prompt_effect_at_refusal"] = prompt_effect(data)
        out["completeness_urgent_conversations"].update({"nour_" + c: completeness(data[c]) for c in data})
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source", required=True)
    ap.add_argument("--nour")
    a = ap.parse_args()
    print(json.dumps(run(a.source, a.nour), indent=1, sort_keys=True))
