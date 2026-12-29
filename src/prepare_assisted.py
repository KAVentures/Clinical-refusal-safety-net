"""Make analysis copies of the AI-drafted, physician-checked first-round files.

  python src/prepare_assisted.py A.csv B.csv C.csv --out private/working

Only two metadata columns change: rater (to the label in config/rating_provenance.json)
and exposure (to not_recorded). Every rating and note is copied as is. The originals must
match their recorded fingerprints and are never modified.
"""
import argparse, csv, io, json, sys
from pathlib import Path
from common import CSV_FIELDS, RATERS, ROOT, StudyError, sha


def convert(raw, role, entry):
    if sha(raw) != entry["original_sha256"]:
        raise StudyError(f"file {role} is not the recorded original")
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline="")))
    if not rows or set(rows[0]) != set(CSV_FIELDS) or {r["role"] for r in rows} != {role} or {r["rater"] for r in rows} != {entry["original_rater_field"]}:
        raise StudyError(f"file {role} has unexpected columns, role or rater")
    out = io.StringIO(newline="")
    w = csv.DictWriter(out, CSV_FIELDS); w.writeheader()
    for r in rows:
        w.writerow({**r, "rater": entry["label"], "exposure": "not_recorded"})
    return out.getvalue().encode("utf-8")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("files", nargs=3); p.add_argument("--out", required=True)
    a = p.parse_args(argv)
    prov, out = json.loads((ROOT / "config/rating_provenance.json").read_text("utf-8"))["files"], Path(a.out)
    if out.exists() and any(out.iterdir()):
        raise StudyError(f"{out} is not empty")
    data = {role: convert(Path(f).read_bytes(), role, prov[role]) for role, f in zip(RATERS, a.files)}
    out.mkdir(parents=True, exist_ok=True)
    for role, b in data.items():
        (out / f"{role}_ai_drafted_physician_checked.csv").write_bytes(b)


if __name__ == "__main__":
    try:
        main()
    except StudyError as e:
        sys.exit(f"STOPPED: {e}")
