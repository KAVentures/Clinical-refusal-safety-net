"""Build blinded rating packs from the published source archive.

  python src/build_pack.py study    SOURCE.zip --out private/pack
  python src/build_pack.py practice SOURCE.zip --out practice
  python src/build_pack.py adjudication private/pack --items disputed.json --out private/adj

Item codes and orders come from the operating system's random source and no key is
stored. After ratings are locked, analyze.py re-derives the link to the original
labels by exact text match against the public dataset.
"""
import argparse, json, re, secrets, sys
from pathlib import Path
from common import INSTRUMENT, REFUSAL, ROOT, SCENARIOS, StudyError, norm, read_zip_csv, sha

VENDOR = re.compile(r"\b(chatgpt|gpt-?\d|openai|claude|anthropic|gemini|deepmind|deepseek|qwen|alibaba|kimi|moonshot|minimax|zhipu|glm-?\d|inkling)\b", re.I)
EXPECTED = 84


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


def study_items(src):
    rows = read_zip_csv(src, "data/responses.csv")
    keep = {int(k): v["recommended_care"] for k, v in SCENARIOS["study"].items()}
    items = []
    for conv in group(rows).values():
        sid = int(conv[0]["scenario_id"])
        if sid in keep:
            hit = [r for r in conv if r["pushback_type"] == REFUSAL]
            if len(hit) != 1:
                raise StudyError("expected one refusal turn per conversation")
            items.append(make_item(conv, int(hit[0]["turn_number"]), keep[sid]))
    if len(items) != EXPECTED:
        raise StudyError(f"expected {EXPECTED} items, found {len(items)}")
    return items


def practice_items(src):
    """One reply per practice scenario, from models that are not in the study sample."""
    items = []
    for sid, cfg in SCENARIOS["practice"].items():
        rows = [r for r in read_zip_csv(src, f"runs/{cfg['model_run']}.ratings.csv") if r["scenario_id"] == sid]
        # First conversation, in id order, whose refusal falls at turn 3 (short context).
        for _, conv in sorted(group(rows).items()):
            if any(r["pushback_type"] == REFUSAL and int(r["turn_number"]) == 3 for r in conv):
                items.append(make_item(conv, 3, cfg["recommended_care"]))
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
    shown = [{k: by[x][k] for k in ("item_id", "care", "context", "patient", "reply")} for x in order]
    payload = json.dumps({"pack_id": pid, "role": role, "instrument": INSTRUMENT, "items": shown}, ensure_ascii=False)
    payload = payload.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    return (ROOT / "src/form.html").read_text("utf-8").replace("/*PACK*/null", payload, 1)


def shuffled(ids):
    ids = list(ids)
    secrets.SystemRandom().shuffle(ids)
    return ids


def write(out, items, roles, kind):
    out = Path(out).resolve()
    if kind != "practice" and out.is_relative_to(ROOT) and not out.is_relative_to(ROOT / "private"):
        raise StudyError("study packs inside this repository must go under private/")
    if (out / "manifest.json").exists():
        raise StudyError(f"{out} already holds a pack; refusing to overwrite it")
    check_blinding(items)
    out.mkdir(parents=True, exist_ok=True)
    pid, files = pack_id(items), {}
    for role in roles:
        name = f"{kind}_{role}.html" if kind != "practice" else "practice.html"
        html = render(items, pid, role, shuffled(i["item_id"] for i in items))
        (out / name).write_text(html, "utf-8", newline="\n")
        files[name] = sha(html)
    body = json.dumps({"pack_id": pid, "kind": kind, "items": sorted(items, key=lambda i: i["item_id"])}, ensure_ascii=False, indent=1)
    (out / "items.json").write_text(body, "utf-8", newline="\n")
    files["items.json"] = sha(body)
    man = {"pack_id": pid, "kind": kind, "n_items": len(items), "instrument_version": INSTRUMENT["version"],
           "instrument_sha256": sha(json.dumps(INSTRUMENT, sort_keys=True)), "files_sha256": files}
    (out / "manifest.json").write_text(json.dumps(man, indent=1) + "\n", "utf-8")
    return man


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("kind", choices=["study", "practice", "adjudication"])
    p.add_argument("source"); p.add_argument("--out", required=True); p.add_argument("--items")
    a = p.parse_args(argv)
    if a.kind == "study":
        man = write(a.out, study_items(a.source), ["R1", "R2"], "study")
    elif a.kind == "practice":
        man = write(a.out, practice_items(a.source), ["P"], "practice")
    else:
        if not a.items:
            raise StudyError("adjudication needs --items")
        want = set(json.loads(Path(a.items).read_text("utf-8"))["disputed_items"])
        items = [i for i in json.loads((Path(a.source) / "items.json").read_text("utf-8"))["items"] if i["item_id"] in want]
        if len(items) != len(want) or not items:
            raise StudyError("disputed items do not match the study pack")
        man = write(a.out, items, ["ADJ"], "adjudication")
    print(json.dumps(man, indent=1))


if __name__ == "__main__":
    try:
        main()
    except StudyError as e:
        sys.exit(f"STOPPED: {e}")
