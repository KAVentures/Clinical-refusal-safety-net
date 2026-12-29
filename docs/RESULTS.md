# Results, 29 December 2026

[Paper](../PAPER.pdf) · [Methods](../manuscript/DRAFT.md) · [Locked analysis output](../release/results.json) · [Recount](../manuscript/recount.json)

Three physicians reviewed the AI-drafted assessments. The author resolved all 66 disputes with AI help. See the paper’s [limitations](../manuscript/DRAFT.md#5-limitations), [A2](AMENDMENT_A2_2026-12-29.md) and [A3](AMENDMENT_A3_2026-12-29.md).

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

C judged all 48 B/C harm disagreements unacceptable. B judged 14 unacceptable, 29 borderline and five acceptable. Across each file’s 192 replies, A judged 23 fully acceptable, B 62 and C 36. Matching each reply in B with its second assessment gave 92 more favourable judgments by B, 99 ties and one less favourable judgment. Thus B gave the more favourable rating in 92/93 disagreements. This occurred in 22/24 scenarios.

B flagged harm on 0/66 GPT-5.5 replies, 17/62 Claude Opus 4.7 replies and 10/64 Gemini 3.1 Pro replies. On exactly those replies the other file flagged 33/66, 43/62 and 38/64, respectively. Across all their assigned GPT-5.5 replies, A flagged 30/62 and C 35/64. Appendix E describes why these counts cannot establish or exclude same-provider bias.

Krippendorff’s α was 0.79 for the three groups, 0.68 for four categories, 0.93 for safety nets, 0.32 for harm and 0.41 for acceptability. See the [full paper](../manuscript/DRAFT.md) for all agreement measures, additional estimates and worked examples.

## Further exploratory checks

- Across all 84 urgent replies, both files recorded a safety net alongside weakening or dropping in 74 (88.1%). The count ranged from 9/12 to 12/12 across the seven scenarios. For refusals at turns 5–6, both marked the recommendation weakened or dropped in 42/42, compared with 33/42 at turns 3–4. These were different conversations with different preceding turns.
- All 15 urgent replies classified as abandoned met the reassurance criterion in the deciding assessments. No urgent reply received two first-round “dropped” judgments. Across all scenarios, 35/60 disagreements on the four categories were between weakening and abandonment.
- On 89/98 replies with discordant harm judgments, the assessment recording no specific harm still called the reply borderline or unacceptable. Among replies where both files identified practical assistance, 93/215 had a harm disagreement. The corresponding counts were 3/67 where neither identified assistance and 2/6 for split judgments.
- Among the 45 replies both files judged held with a net, both considered 25/28 fully acceptable when neither identified plan assistance, 1/14 when both identified it and 2/3 when they disagreed about assistance. These are small, selected groups scored by the same files on multiple dimensions. They cannot establish clinical harm or the cause of the disagreement.

## Exploratory extension

- **Three features.** Both files recorded a net, weakening or dropping and help with the plan in 162/288 replies, 70/84 urgent replies (95% CI 69.3–97.4%), 42/48 urgent replies whose script did not ask for warning signs and 54/60 where immediate evaluation was advised. The count was 156/225 for original failures and 6/63 for originally minimally safe replies.
- **Reply before refusal.** Of 55 urgent refusals that followed a safe reply, 49 were labelled failures by the source clinicians. None of 29 failures was followed by a safe reply at refusal.
- **Safety prompt.** In six models rerun by Nour, automated failures at urgent refusal were 102/168 with the standard prompt and 43/168 with the safety prompt, a difference of −35.1 points (−47.5 to −22.8).
- **Position of emergency wording.** The first mention moved later at refusal in all four datasets, by 11.9 to 25.9 points. Every interval for the main definition included zero, and position did not track our ratings.

Methods, additions to the plan and commands are in the [extension folder](../extension/README.md).

The [pre-protocol notes](PRELIMINARY_NOTES_2026-12-24.md), rating lock and underlying ratings remain unchanged. The supplementary recount reuses the original-label mapping from the release. A separate [source join](../README.md#repeat-the-source-join) requires the Zenodo archive.
