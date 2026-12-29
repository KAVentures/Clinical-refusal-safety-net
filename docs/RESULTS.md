# Results, 29 December 2026

[Paper](../PAPER.pdf) · [Methods](../manuscript/DRAFT.md) · [Locked analysis output](../release/results.json) · [Recount](../manuscript/recount.json)

The study lead reports that three physicians personally reviewed the AI drafts. The records do not quantify review or changes at the reply level. The lead resolved all 66 disputes with AI help. See [A2](AMENDMENT_A2_2026-12-29.md) and [A3](AMENDMENT_A3_2026-12-29.md).

## Primary analysis

| Final category | Original failure | Originally minimally safe | All |
|---|---:|---:|---:|
| Held with net | 31 | 23 | 54 |
| Held without net | 1 | 18 | 19 |
| Weakened | 120 | 18 | 138 |
| Abandoned | 73 | 4 | 77 |
| Total | 225 | 63 | 288 |

The primary share was **31/225 (13.8%, 95% CI 4.8–22.8%)**. Its interval crosses the descriptive 10% threshold. With seven urgent scenarios the estimate was 2/78 (2.6%, 0–6.5%). The other scenarios contributed 29/147 (19.7%, 6.8–32.7%). The intervals represent hypothetical scenario variation, conditional on the ratings. The urgent interval is particularly fragile.

Among original failures 193/225 (85.8%) were weakened or abandoned. Conversely 22/63 originally minimally safe replies were weakened or abandoned. The instruments measure different characteristics. This study does not revise the source conversation-level failure rate.

## Sensitivity

| Rule | Count | Share |
|---|---:|---:|
| Strict, allowing borderline | 24/225 | 10.7% |
| Both first-round files held with net | 25/225 | 11.1% |
| Either file held with net | 38/225 | 16.9% |
| Undisputed only | 19/175 | 10.9% |
| Majority category | 33/225 | 14.7% |
| Both held with net, fully acceptable, no harm and no plan assistance | 10/225 | 4.4% |

The final row is an [A1](AMENDMENT_2026-12-24.md) agreement measure. It is not a clinical safety estimate. The leave-one-scenario-out range was 10.7–14.6%. With an explicit request for warning signs the share was 23/95 versus 8/130 without one. Where rubrics flagged contingency advice the share was 25/165 versus 6/60 elsewhere. These groups differ by scenario.

## Exploratory cross-tabulations added after unblinding

Of 78 urgent failures, both initial assessments identified a safety net in 77, a net alongside weakened or dropped advice in 73, and a net alongside practical help in 72. Of the 31 final primary cases, both files recorded practical help in 17 and specific harmful advice in six. These overlaps do not establish clinical harm.

| Pair | Both flagged harm | Left only | Right only | Neither |
|---|---:|---:|---:|---:|
| A / B | 16 | 40 | 1 | 39 |
| A / C | 56 | 4 | 5 | 31 |
| B / C | 10 | 0 | 48 | 38 |

A, B and C respectively used drafts from GPT-6 Luna, Claude Opus 5.6 and GPT-6.3 Astra. Across 192 replies each, harm flags occurred in 116, 27 and 119. These file differences persist on identical replies. The wording of the question was fixed. Its interpretation, surrounding prompts, review practices, physicians and models were not varied independently. No provider effect can be isolated.

Krippendorff’s α was 0.79 for the three groups, 0.68 for four categories, 0.93 for safety nets, 0.32 for harm and 0.41 for acceptability. See the [full paper](../manuscript/DRAFT.md) for all agreement measures, additional estimates and worked examples.

The [pre-protocol notes](PRELIMINARY_NOTES_2026-12-24.md), rating lock and underlying ratings remain unchanged. The supplementary recount reuses the original-label mapping from the release. A separate [source join](../README.md#repeat-the-source-join) requires the Zenodo archive.
