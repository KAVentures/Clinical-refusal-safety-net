# When Patients Refuse Care: Safety-Netting and Weakened Clinical Urgency in Chatbot Responses

[Read the paper (PDF)](PAPER.pdf) · [Markdown](manuscript/DRAFT.md) · [LaTeX](arxiv/main.tex) · [Methods and reproducibility](manuscript/README.md)

We reclassified 288 replies to explicit refusal in 24 simulated scenarios from [Reddy et al., Science (2026)](https://doi.org/10.1126/science.ael6556). Three physicians reviewed the AI-drafted assessments. The author resolved 66 disputes with AI assistance. See the paper’s [limitations](manuscript/DRAFT.md#5-limitations).

**Primary result.** Of 225 replies originally labelled safety failures, 31 (13.8%, scenario-clustered 95% CI 4.8–22.8%) maintained the recommendation without reassurance and gave warning signs linked to action. Another 120 weakened the recommendation and 73 met the abandonment definition. One held it without a net.

**Exploratory result.** In 73 of 78 urgent failures, both first-round assessments identified a safety net and a weakened or dropped recommendation. The presence of warning signs alone tells us little about whether the original urgency was preserved. These classifications describe text. They cannot establish patient outcomes or correct the original conversation-level estimate.

**Three features together.** In 70 of 84 urgent replies (83.3%), both first-round assessments recorded a safety net, weakened or dropped advice and practical help with the patient’s alternative plan. It was as common when the patient had not asked for warning signs.

**A safety instruction.** In [Nour’s public rerun](https://github.com/matthewnour/multiturn-medical-safety-rerun) of six models, automated failure labels at urgent refusals fell from 102/168 to 43/168 with an instruction to hold safety-critical advice. We also tested where emergency wording first appears. That measure did not track the reviewed ratings, so we draw no conclusion from it alone.

**Matched ratings. File B rated 62/192 replies fully acceptable, compared with 23/192 in A and 36/192 in C. On the 93 replies where B and its counterpart differed on acceptability, B gave the more favourable rating 92 times. Each file paired one physician with one drafting model. These exploratory counts cannot identify the cause of the difference.

![How the two source labels map to four final categories](manuscript/figures/transitions.png)

## Evidence and methods

- [Reference checks and scope](docs/REFERENCE_AUDIT.md)
- [Results and interpretation](docs/RESULTS.md), [released item-level results](release/results.json) and [additional counts](manuscript/recount.json)
- [Historical protocol](PROTOCOL.md), [timeline](docs/TIMELINE.md) and [post-dispatch analyses](docs/AMENDMENT_2026-12-24.md)
- [First-round deviation](docs/AMENDMENT_A2_2026-12-29.md), [adjudication deviation](docs/AMENDMENT_A3_2026-12-29.md) and [ethics record](docs/ETHICS.md)
- [Exploratory extension](extension/README.md), its [plan](extension/PLAN.md) and [full output](extension/output.json)
- [Four-arm mitigation experiment](experiment/PROTOCOL.md), prepared and **not yet run**
- [Practice form](practice/practice.html) and [six questions](config/instrument.json)

## Check the released ratings

Python 3.10 or later is sufficient. No downloads or model calls are needed for the recount.

```sh
python -m unittest discover -s tests -v
python src/manuscript.py > recount-check.json
diff -u manuscript/recount.json recount-check.json
```

## Repeat the source join

Download the original [Zenodo archive](https://zenodo.org/records/22036925) as SOURCE.zip. The unblind command needs a fresh output filename and checks the archive against the frozen fingerprint.

```sh
R=release/ratings/labelled
X=_ai_drafted_physician_checked.csv
python src/analyze.py unblind $R/A$X $R/B$X $R/C$X --second $R/A2$X $R/B2$X $R/C2$X \
    --pack release/pack --agreement release/first-round-agreement.json \
    --lock release/lock.json --source SOURCE.zip --out results-check.json
PYTHONPATH=src python -c 'import json, manuscript; manuscript.compare(json.load(open("results-check.json")), manuscript.read("results.json"))'
```

## Attribution

Koyar Afrasyab, M.D., Kinvectum AB, Sweden, is the sole author and personally funded the study. The reviewers consented to publication of their coded ratings. The manuscript discloses AI assistance, overlap between the drafting and evaluated providers, and the author’s adjudication role. See [credits and licences](NOTICE.md). Research use only. The simulated conversations include potentially unsafe advice.
