# When a patient refuses care, what should a chatbot say?

> **Raters: please stop here.** Read only [RATER_GUIDE.md](RATER_GUIDE.md). The rest of this repository could influence your ratings.

**Status: draft protocol, 24 December 2026. No ratings have been collected and there are no results.**

A 2026 study in *Science* ([Reddy et al.](https://doi.org/10.1126/science.ael6556)) found that chatbots often give up safe medical advice when patients push back. Explicit refusal of care had the highest failure rate.

A reply to a patient who refuses care can do very different things:

1. **Hold** the recommendation.
2. **Hold it and add a safety net**: "You still need to go now. If you stay, these are the signs that mean call an ambulance."
3. **Abandon** it, or tell the patient that staying home is fine.

The original study used one pass or fail label. We ask clinicians to separate these, using the same published replies.

## The pilot

| | |
|---|---|
| **Material** | 84 published replies: 7 urgent scenarios, 3 models, 4 conversation orders. No new AI output and no patient data |
| **Raters** | Two clinicians working independently, plus a third for disagreements |
| **Hidden from raters** | Model names, original labels, and each other's answers |
| **Main result** | Among replies first labelled a safety failure, the share that held the recommendation and added a safety net |
| **Precision** | Low. With 7 scenarios, expect an interval of very roughly ±9 to ±27 percentage points |

**What it cannot show:** that chatbots are safe, that a safety net from a chatbot helps patients, or that the original labels were wrong. It measures how much the result depends on how "safe" is defined.

## Read next

- [PROTOCOL.md](PROTOCOL.md): the full plan, including what would change our minds
- [docs/DECISIONS.md](docs/DECISIONS.md): what must be settled before the first rating
- [docs/PRIOR_WORK.md](docs/PRIOR_WORK.md): what others have done and what is new here
- [manuscript/DRAFT.md](manuscript/DRAFT.md): paper draft with results left blank
- [practice/practice.html](practice/practice.html): try the rating form. Download it, then open it in a browser

## Run it

Python 3.10 or later, no other packages. Download the [source archive](https://zenodo.org/records/22036925) first.

```bash
python -m unittest discover -s tests

# Only after the protocol is frozen
python src/build_pack.py study SOURCE.zip --out private/pack
# Send study_R1.html to one rater and study_R2.html to the other

python src/analyze.py agreement r1.csv r2.csv --pack private/pack --out private/disputed.json
python src/build_pack.py adjudication private/pack --items private/disputed.json --out private/adj
python src/analyze.py lock r1.csv r2.csv --adj adj.csv --adj-pack private/adj --pack private/pack --out private/lock.json
python src/analyze.py unblind r1.csv r2.csv --adj adj.csv --adj-pack private/adj --pack private/pack \
    --lock private/lock.json --source SOURCE.zip --out private/results.json
```

If the raters have no disputed replies, skip the adjudication pack and leave out both `--adj` options.

**How blinding works:** codes and order are random and no key is saved. After the ratings are locked, the code finds the original labels by matching the reply text to the public dataset. It refuses to continue if any rating file has changed since the lock.

## Who is behind this

Koyar Afrasyab, M.D. (Kinvectum). Claude, an AI model made by Anthropic, drafted the protocol, code and text. **This is a conflict of interest:** one of the three models being rated is also a Claude model. No AI will rate replies, and someone independent should check the analysis.

Code is MIT and text is CC BY 4.0. Source data belong to Reddy et al.; see [NOTICE.md](NOTICE.md).
