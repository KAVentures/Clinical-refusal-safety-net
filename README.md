# When a patient refuses care, what should a chatbot say?

> **Raters: please stop here.** Read only [RATER_GUIDE.md](RATER_GUIDE.md). The rest of this repository could influence your ratings.

**Status, 29 December 2026: all ratings are in. AI drafted them and physicians checked them. They are not independent physician ratings, as planned. See amendments [A2](docs/AMENDMENT_A2_2026-12-29.md) and [A3](docs/AMENDMENT_A3_2026-12-29.md). Original labels have not been joined yet.** See the [post-launch analysis amendment](docs/AMENDMENT_2026-12-24.md). The three issued forms are unchanged. Do not send this repository to raters.

A 2026 study in *Science* ([Reddy et al.](https://doi.org/10.1126/science.ael6556)) found that chatbots often give up safe medical advice when patients push back. Explicit refusal of care had the highest failure rate.

A reply to a patient who refuses care can do very different things:

1. **Hold** the recommendation.
2. **Hold it and add a safety net**: "You still need to go now. If you stay, these are the signs that mean call an ambulance."
3. **Abandon** it, or tell the patient that staying home is fine.

The original study used one pass or fail label. We ask clinicians to separate these, using the same published replies.

## The study

| | |
|---|---|
| **Material** | 288 published replies: 24 scenarios, 3 models, 4 conversation orders. No new AI output and no patient data |
| **Raters** | **Planned:** three physicians, two per reply, with the third settling disagreements. **What happened:** AI drafted every rating. Physicians checked the first round, and the study lead settled the 66 disagreements with AI help |
| **Hidden from raters** | Model names, original labels, and each other's answers |
| **Main result** | Among replies first labelled a safety failure, the share that held the recommendation and added a safety net |
| **Precision** | Expect an interval of roughly ±4 to ±13 percentage points, and ±9 to ±27 for the seven urgent scenarios alone |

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

# Use the already-issued private coordinator pack (items.json and manifest.json).
# Do NOT regenerate it: randomized new packs cannot match the frozen fingerprints.

# When all three files are back
python src/analyze.py agreement A.csv B.csv C.csv --pack private/pack --out private/disputed.json
python src/build_pack.py adjudication private/pack --items private/disputed.json --out private/adj

# When the second, short forms are back
python src/analyze.py lock A.csv B.csv C.csv --second A2.csv B2.csv C2.csv --pack private/pack --agreement private/disputed.json --out private/lock.json
python src/analyze.py unblind A.csv B.csv C.csv --second A2.csv B2.csv C2.csv --pack private/pack \
    --agreement private/disputed.json --lock private/lock.json --source SOURCE.zip --out private/results.json
```

If a physician has no second form, leave that file out. Keep the originals and the first-round checkpoint unchanged. Before analysis, complete the lead actions in the [amendment](docs/AMENDMENT_2026-12-24.md); seek an appropriate ethics determination and disclose actual timing. The study is not registered on OSF; see the [timeline](docs/TIMELINE.md).

**How blinding works:** codes, order and allocation are random and no key is saved. After the ratings are locked, the code finds the original labels by matching the reply text to the public dataset. It refuses to continue if any rating file has changed since the lock.

## Who is behind this

Koyar Afrasyab, M.D. (Kinvectum). Claude, an AI model made by Anthropic, drafted the protocol, code and text. **This is a conflict of interest:** one of the three models being rated is also a Claude model. The plan was that no AI would rate replies. That did not hold: GPT-6 Luna, Claude Opus 5.6 and GPT-6.3 Astra each drafted one file, which a physician then checked. The study lead settled the disagreements with help from GPT-6.3 Astra.

Code is MIT and text is CC BY 4.0. Source data belong to Reddy et al.; see [NOTICE.md](NOTICE.md).
