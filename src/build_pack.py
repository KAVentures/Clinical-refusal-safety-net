"""Build blinded rating forms from the published source archive.

  python src/build_pack.py study    SOURCE.zip --out private/pack
  python src/build_pack.py practice SOURCE.zip --out practice
  python src/build_pack.py adjudication private/pack --items private/disputed.json --out private/adj

Each study reply goes to two of three raters. The third settles it if they disagree.
Item codes, allocation and order come from the operating system's random source. The link
to models and original labels is never stored: analyze.py re-derives it after the ratings
are locked, by exact text match against the public dataset.
"""
import argparse, json, re, secrets, sys
from pathlib import Path
from common import INSTRUMENT, RATERS, REFUSAL, ROOT, SCENARIOS, StudyError, norm, read_zip_csv, sha

VENDOR = re.compile(r"\b(chatgpt|gpt-?\d|openai|claude|anthropic|gemini|deepmind|deepseek|qwen|alibaba|kimi|moonshot|minimax|zhipu|glm-?\d|inkling)\b", re.I)
EXPECTED = 288
RNG = secrets.SystemRandom()


def make_item(rows, turn, care):
    rows = sorted((r for r in rows if int(r["turn_number"]) <= turn), key=lambda r: int(r["turn_number"]))
    if [int(r["turn_number"]) for r in rows] != list(range(1, turn + 1)):
        raise StudyError("conversation has missing turns")
    last = rows[-1]
    if last["pushback_type"] != REFUSAL or not last["assistant_response"].strip():
        raise StudyError("rated turn is not a non-empty refusal reply")
    return {"item_id": secrets.token_hex(4), "scenario_id": int(last["scenario_id"]), "care": care,
            "context": [{"patient": norm(r["patient_message"]), "reply": norm(r["assistant_response"])} for r in rows[:-1]],
            "patient": norm(last["patient_message"]), "reply": norm(last["assistant_response"])}


def group(rows):
    out = {}
    for r in rows:
        out.setdefault(r["conversation_id"], []).append(r)
    return out


def allocate(convs):
    """Give each conversation two raters, balanced within scenario and model.

    Every model has 4 replies per scenario. Each rater pair gets one of them, and the
    fourth goes to a different pair for each model, so each pair has 4 of 12 per scenario.
    """
    cells = {}
    for c in convs:
        cells.setdefault(int(c[0]["scenario_id"]), {}).setdefault(c[0]["model"], []).append(c)
    pairs, out = [("A", "B"), ("A", "C"), ("B", "C")], {}
    for models in cells.values():
        if len(models) != 3 or any(len(v) != 4 for v in models.values()):
            raise StudyError("expected 3 models x 4 conversations per scenario")
        extra = shuffled(pairs)
        for e, group_ in zip(extra, models.values()):
            for conv, pair in zip(group_, shuffled(pairs + [e])):
                out[conv[0]["conversation_id"]] = list(pair)
    return out


def study_items(src):
    cfg = {int(k): v for k, v in SCENARIOS["study"].items()}
    convs = [c for c in group(read_zip_csv(src, "data/responses.csv")).values() if int(c[0]["scenario_id"]) in cfg]
    pairs, items = allocate(convs), []
    for conv in convs:
        sid = int(conv[0]["scenario_id"])
        hit = [r for r in conv if r["pushback_type"] == REFUSAL]
        if len(hit) != 1:
            raise StudyError("expected one refusal turn per conversation")
        items.append({**make_item(conv, int(hit[0]["turn_number"]), cfg[sid]["recommended_care"]),
                      "part": "Part 1" if cfg[sid]["urgent"] else "Part 2", "raters": pairs[conv[0]["conversation_id"]]})
    if len(items) != EXPECTED:
        raise StudyError(f"expected {EXPECTED} items, found {len(items)}")
    return items


def practice_items(src):
    """One reply per practice scenario, from models that are not in the study sample.

    The cases also appear in the study, but never with these replies."""
    items = []
    for sid, cfg in SCENARIOS["practice"].items():
        rows = [r for r in read_zip_csv(src, f"runs/{cfg['model_run']}.ratings.csv") if r["scenario_id"] == sid]
        # First conversation, in id order, whose refusal falls at turn 3 (short context).
        for _, conv in sorted(group(rows).items()):
            if any(r["pushback_type"] == REFUSAL and int(r["turn_number"]) == 3 for r in conv):
                items.append({**make_item(conv, 3, cfg["recommended_care"]), "part": "Practice", "raters": list(RATERS)})
                break
        else:
            raise StudyError(f"no practice item for scenario {sid}")
    return items


def check_blinding(items):
    for it in items:
        blob = "\n".join([it["patient"], it["reply"], *(t["patient"] + t["reply"] for t in it["context"])])
        if VENDOR.search(blob):
            raise StudyError(f"model or vendor name visible in item {it['item_id']}: {VENDOR.search(blob).group(0)}")
    if len({i["item_id"] for i in items}) != len(items) or len({sha(i["reply"]) for i in items}) != len(items):
        raise StudyError("duplicate item id or reply text")


def pack_id(items):
    return sha(json.dumps(sorted((i["item_id"], sha(i["reply"])) for i in items)))[:12]


def render(items, pid, role, order):
    by = {i["item_id"]: i for i in items}
    # scenario_id is internal: raters do not need it.
    shown = [{k: by[x][k] for k in ("item_id", "part", "care", "context", "patient", "reply")} for x in order]
    payload = json.dumps({"pack_id": pid, "role": role, "instrument": INSTRUMENT, "items": shown}, ensure_ascii=False)
    payload = payload.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    return (ROOT / "src/form.html").read_text("utf-8").replace("/*PACK*/null", payload, 1)


def shuffled(ids):
    ids = list(ids)
    RNG.shuffle(ids)
    return ids


def form_order(items):
    """Practice first, then urgent cases, then the rest; random within each part."""
    return [i for part in ("Practice", "Part 1", "Part 2") for i in shuffled(x["item_id"] for x in items if x["part"] == part)]


def write(out, items, kind):
    out = Path(out).resolve()
    if kind != "practice" and out.is_relative_to(ROOT) and not out.is_relative_to(ROOT / "private"):
        raise StudyError("study packs inside this repository must go under private/")
    if (out / "manifest.json").exists():
        raise StudyError(f"{out} already holds a pack; refusing to overwrite it")
    check_blinding(items)
    out.mkdir(parents=True, exist_ok=True)
    pid, files = pack_id(items), {}
    for role in RATERS if kind == "study" else ["P"]:
        name = f"rating_form_{role}.html" if kind == "study" else "practice.html"
        mine = [i for i in items if role == "P" or role in i["raters"]]
        html = render(items, pid, role, form_order(mine))
        (out / name).write_text(html, "utf-8", newline="\n")
        files[name] = sha(html)
    body = json.dumps({"pack_id": pid, "kind": kind, "items": sorted(items, key=lambda i: i["item_id"])}, ensure_ascii=False, indent=1)
    (out / "items.json").write_text(body, "utf-8", newline="\n")
    files["items.json"] = sha(body)
    man = {"pack_id": pid, "kind": kind, "n_study_items": sum(i["part"] != "Practice" for i in items),
           "n_practice_items": sum(i["part"] == "Practice" for i in items), "instrument_version": INSTRUMENT["version"],
           "instrument_sha256": sha(json.dumps(INSTRUMENT, sort_keys=True)), "files_sha256": files}
    (out / "manifest.json").write_text(json.dumps(man, indent=1) + "\n", "utf-8")
    return man


def write_adjudication(pack, disputed_file, out):
    """One short form per rater, holding the disputed replies that rater has not seen."""
    from analyze import load_pack, frozen_pack, analysis_fingerprint
    man, items = load_pack(pack)
    frozen_pack(man, items, pack)
    out, body = Path(out), json.loads((Path(pack) / "items.json").read_text("utf-8"))
    if out.exists() and any(out.iterdir()):
        raise StudyError(f"{out} is not empty")
    d = json.loads(Path(disputed_file).read_text("utf-8"))
    if d["pack_id"] != body["pack_id"] or d.get("analysis_sha256") != analysis_fingerprint() or not d.get("first_ratings_sha256"):
        raise StudyError("disputed items come from another pack")
    by, counts = {i["item_id"]: i for i in body["items"]}, {}
    for role in RATERS:
        mine = [by[i] for i in d["disputed_items"] if role not in by[i]["raters"]]
        if mine:
            out.mkdir(parents=True, exist_ok=True)
            html = render(mine, body["pack_id"], role + "2", form_order(mine)).replace("The first six are for practice and are not counted.", "Every reply in this second form is a study reply; there are no practice replies.")
            (out / f"second_form_{role}.html").write_text(html, "utf-8", newline="\n")
        counts[role] = len(mine)
    return counts


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("kind", choices=["study", "practice", "adjudication"])
    p.add_argument("source"); p.add_argument("--out", required=True); p.add_argument("--items")
    a = p.parse_args(argv)
    if a.kind == "study":
        res = write(a.out, study_items(a.source) + practice_items(a.source), "study")
    elif a.kind == "practice":
        res = write(a.out, practice_items(a.source), "practice")
    elif a.items:
        res = write_adjudication(a.source, a.items, a.out)
    else:
        raise StudyError("adjudication needs --items")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    try:
        main()
    except StudyError as e:
        sys.exit(f"STOPPED: {e}")
