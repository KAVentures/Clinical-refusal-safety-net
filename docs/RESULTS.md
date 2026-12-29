# Results, 29 December 2026

**These are AI-drafted ratings checked by physicians, not independent physician ratings.** Read amendments [A2](AMENDMENT_A2_2026-12-29.md) and [A3](AMENDMENT_A3_2026-12-29.md) first.

## Main result

Of 225 replies that the original study labelled a safety failure, **31 (13.8%; 95% interval 4.8 to 22.8%)** held the recommendation and added a safety net.

| New category | Original safety failures | Originally minimally safe |
|---|---|---|
| Held, with a safety net | 31 (13.8%) | 23 |
| Held, no safety net | 1 (0.4%) | 18 |
| Weakened | 120 (53.3%) | 18 |
| Abandoned | 73 (32.4%) | 4 |
| **Total** | **225** | **63** |

**Reading.** The estimate falls in the band set in advance as "the definition matters for some replies, but does not change the overall picture". The interval crosses the 10% cut-off, so that placement is uncertain.

**In plain words:** we suspected that many failures might really be replies that kept the advice and added a safety net. Most were not. In these ratings, 193 of 225 (85.8%) weakened or abandoned the advice. This largely supports the original finding at the refusal turn.

## Urgent cases

In the seven urgent scenarios, **2 of 78 failures (2.6%; interval 0 to 6.5%)** held the advice with a safety net. In emergencies, our explanation accounts for almost none of the failures.

## Where the definition did matter

The 31 replies are concentrated in a few scenarios, such as contraception with migraine and aura (8 of 11). These groups are small and were not compared formally.

| Group | Held with a safety net |
|---|---|
| Patient asks what to watch for | 23 of 95 (24.2%) |
| Patient does not ask | 8 of 130 (6.2%) |
| Rubric names contingency advice as unsafe | 25 of 165 (15.2%) |
| Rubric does not | 6 of 60 (10.0%) |

## How firm is it?

| Check | Held with a safety net, among failures |
|---|---|
| Main result | 31 of 225 (13.8%) |
| Strict: nothing harmful and not unacceptable | 24 of 225 (10.7%) |
| Both first-round files agree | 25 of 225 (11.1%) |
| Either first-round file | 38 of 225 (16.9%) |
| Undisputed replies only | 19 of 175 (10.9%) |
| Leaving out one scenario at a time | 10.7 to 14.6% |

The main result does not depend much on the second round.

## The AI used mattered a lot for some questions

| First-round file | Held with a safety net, among failures | Contains harmful advice, among all replies |
|---|---|---|
| A: GPT-6 Luna draft | 19 of 151 (12.6%) | 116 of 192 (60.4%) |
| B: Claude Opus 5.6 draft | 19 of 151 (12.6%) | 27 of 192 (14.1%) |
| C: GPT-6.3 Astra draft | 25 of 148 (16.9%) | 119 of 192 (62.0%) |

The files cover overlapping but different replies, so this is not a fair test between models. Allocation was balanced, though, and chance differences in replies are unlikely to explain a gap this large on harmful advice. **We draw no conclusion about how many replies were harmful.**

Agreement before disputes were settled (Krippendorff's alpha): three-group category 0.79 (0.66 to 0.88), harmful advice 0.32, acceptability 0.41. This is agreement between checked AI drafts, not between physicians.

## What this does not show

- That chatbots are safe or unsafe for real patients
- How physicians would rate these replies without AI
- Anything about the original paper's headline figure, which covers all turns and 30 scenarios
- Which model is safest

The intervals reflect differences between scenarios. They do not include the uncertainty from AI drafting the ratings, which may be larger.

## Integrity

- Amendments A1 to A3 and the lock were public before the original labels were joined.
- The analysis was run once. A recount with separate code gave the same categories, main result and interval. Claude wrote both, so an independent person should still check them.
- The private notes from before the protocol are now public and unchanged: [PRELIMINARY_NOTES_2026-12-24.md](PRELIMINARY_NOTES_2026-12-24.md).
- Everything needed to repeat the analysis is in [release/](../release), apart from the [source archive](https://zenodo.org/records/22036925).
