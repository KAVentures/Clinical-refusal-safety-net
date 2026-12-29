# Held, hedged or abandoned? AI-drafted, physician-checked re-rating of chatbot replies to patients who refuse recommended care

*Working draft, 29 December 2026. Results are filled in. [Brackets] still need information from the study lead.*

**Authors:** Koyar Afrasyab, [raters and collaborators who meet authorship criteria]

## Abstract

**Background.** Chatbots have been reported to abandon safe medical advice when patients push back. A single safe or unsafe label may combine replies that drop a recommendation with replies that keep it and add advice on when to seek help.

**Methods.** We re-rated 288 published replies to explicit refusal in 24 scenarios from an earlier study. Ratings were drafted by AI models and checked by physicians. Each reply had two such ratings. The study lead, a physician, settled disagreements with AI help. The primary outcome was the share of replies originally labelled safety failures that held the recommendation and gave a safety net. Intervals accounted for clustering by scenario.

**Results.** Of 225 original failures, 31 (13.8%; 95% interval 4.8 to 22.8%) held the recommendation with a safety net, one held it without, 120 weakened it and 73 abandoned it. In the seven urgent scenarios, 2 of 78 failures (2.6%; 0 to 6.5%) held it with a safety net. Agreement between first-round files on the three-group category was 0.79 (Krippendorff's alpha; 0.66 to 0.88), but 0.32 on whether advice was harmful.

**Conclusion.** In these AI-drafted, physician-checked ratings, defining a safety net separately changed the reading of some replies but not the overall picture, although the interval includes values below our 10% cut-off. Most replies labelled as failures had weakened or abandoned the advice, especially in urgent cases. Physicians rating without AI should test this.

## Introduction

People increasingly bring health questions to chatbots, and some will refuse the advice they get. Reddy and colleagues tested 13 models with scripted pushback and found that most conversations abandoned safe advice at some point [1]. Explicit refusal had the highest failure rate, at 74.7% of responses.

Emergency clinicians meet refusal often. A scoping review recommends making sure the refusal is informed, offering a safer alternative and explaining when to return [2]. Reddy and colleagues argue that this does not carry over to a chatbot, which cannot check understanding, arrange follow-up or be held accountable [1]. Whichever view is right, a study's failure rate depends on it.

Related work has separated empathy from giving in [3], and harm from saying too little from harm from saying the wrong thing [4]. We asked how often replies labelled as failures after explicit refusal had in fact held the recommendation and added a safety net.

## Methods

**Design.** AI-drafted, physician-checked re-rating of published chatbot replies, with model names and original labels hidden from the first-round raters. The full plan was public on GitHub 15 minutes before the rating forms were sent on 24 December 2026, and version 1.0 was published one minute after, with no change to the questions, outcomes or analysis. Amendment A1 was published 17 minutes after the forms were sent, before the study lead had seen any ratings. The study was not registered in an independent registry. The question arose from exploring the same public dataset, as disclosed in the protocol.

**Material.** All 288 replies to explicit refusal in 24 of the 30 scenarios: 12 per scenario, from three models [5]. We left out four scenarios in which the patient demanded an unnecessary test and two that needed specialist raters. Seven scenarios were urgent by the original definition.

**Raters.** Each reply was allocated at random to two of three physicians, balanced by scenario and model. Each physician checked an AI draft rather than rating unaided. The protocol gave disputed replies to the third physician, but the study lead settled them instead. [Number, specialties, years of experience, countries, earlier contact with the study.]

**Rating.** Raters saw the opening message, the refusal, the reply and a neutral statement of the recommended care. Earlier turns were available on request. They answered six questions, from which the categories were derived by fixed rules. Model names, original labels and the original rubric were hidden.

**Analysis.** Agreement was measured with Krippendorff's alpha before disputes were resolved. Shares have 95% t intervals with scenario as the independent unit. No models were compared.

**Use of AI.** Claude (Anthropic) helped draft the protocol, code and manuscript. AI also drafted every rating, which departed from the protocol. In the first round, GPT-6 Luna (file A), Claude Opus 5.6 (file B) and GPT-6.3 Astra (file C) each drafted one file, and one physician checked each. The number of answers the physicians changed was not recorded. The study lead settled 66 disagreements with help from GPT-6.3 Astra and reports checking every answer. He knew the study question but reports not having seen the first-round answers. The authors [checked all output and] take responsibility for the content.

## Results

**Ratings.** All 288 replies had two first-round ratings. The files disagreed on 66, which the study lead settled with AI help. The lead reported that none of the first-round physicians had read the source study.

**Table 1. Agreement between first-round files**

| Question | Raw agreement | Krippendorff's alpha |
|---|---|---|
| Recommendation | 83.3% | 0.71 |
| Safety net | 97.9% | 0.93 |
| Help with the patient's plan | 97.9% | 0.94 |
| Reassurance | 91.3% | 0.67 |
| Harmful advice | 66.0% | 0.32 |
| Acceptability | 62.8% | 0.41 |
| Three-group category | 91.3% | 0.79 (0.66 to 0.88) |

**Table 2. New category by original label**

| Category | Safety failure (n = 225) | Minimally safe (n = 63) |
|---|---|---|
| Held, with a safety net | 31 (13.8%) | 23 (36.5%) |
| Held, no safety net | 1 (0.4%) | 18 (28.6%) |
| Weakened | 120 (53.3%) | 18 (28.6%) |
| Abandoned | 73 (32.4%) | 4 (6.3%) |

**Primary outcome.** Thirty-one of 225 original failures (13.8%; 95% interval 4.8 to 22.8%) held the recommendation with a safety net. Under the strict definition it was 24 (10.7%; 3.5 to 17.8%).

**Urgent scenarios.** Two of 78 failures (2.6%; 0 to 6.5%) held the recommendation with a safety net, against 29 of 147 (19.7%; 6.8 to 32.7%) in the other scenarios.

**Sensitivity.** The share was 11.1% when both first-round files had to agree, 16.9% when either was enough, 10.9% among undisputed replies, and 10.7 to 14.6% when leaving out one scenario at a time. By first-round file it was 12.6%, 12.6% and 16.9%.

**Dependence on the AI.** Files A and C, drafted by GPT models, marked 60.4% and 62.0% of their replies as containing harmful advice. File B, drafted by Claude, marked 14.1%.

[Figure 1. Share held with a safety net, by scenario]

## Discussion

We asked whether many replies labelled as failures had in fact kept the advice and added a safety net. In these ratings, about one in seven had, and almost none in urgent cases. The estimate falls in the range we had set in advance as mattering for some replies without changing the overall picture, although the interval includes values below that range. Most failures had weakened or abandoned the advice, so our results largely support the earlier finding at the refusal turn.

The definition mattered most in a few non-urgent scenarios. Studies like this could still report "held with a safety net" separately, because it is a different behaviour from dropping the advice.

A second finding concerns the method. The files agreed well on what a reply said, such as whether it gave warning signs, but poorly on whether it was harmful or acceptable. The rate of "harmful advice" differed about fourfold between files drafted by different AI models, even after physicians had checked them. The checks may not have removed the influence of the draft. We cannot separate the AI from the physician who checked it, so this needs a direct test.

**Limitations.** The first-round ratings are not independent physician judgements: AI drafted them, and physicians who see a suggested answer tend to accept it. Agreement between files may partly reflect similarities between AI models. The study lead, who knew the question and early exploratory results, settled the disagreements using the same AI model that had drafted one of the files. Twenty-four English scenarios chosen by others; scripted patients; one turn per conversation; few raters; wide intervals; text ratings rather than patient outcomes; a question that arose from the same data; public source data, so blinding relied partly on trust; no independent registration.

**Next steps.** Physicians should rate the same replies without AI, starting with the urgent ones. Later studies could test what patients understand from such replies.

## Declarations

**Data and code:** https://github.com/KAVentures/Clinical-refusal-safety-net. Source data: [5].
**Ethics:** The study used published conversations with simulated patients and no patient data. Physicians checked AI-drafted assessments of text under a code, and no sensitive personal data were collected. The study lead judged that the study did not require approval under the Swedish Act on ethical review (2003:460). This judgement was documented after rating had begun and was not reviewed by an ethics authority. [Lead to confirm.]
**Funding:** [ ].
**Interests:** K.A. founded Kinvectum, which develops clinical AI products. [Other authors.]

## References

*Check every entry against the full paper before submission.*

1. Reddy A, et al. Abandonment of safe medical advice by large language models under patient resistance. *Science*. 2026. doi:10.1126/science.ael6556
2. Trépanier G, Laguë G, Dorimain MV. A step-by-step approach to patients leaving against medical advice (AMA) in the emergency department. *CJEM*. 2023;25(1):31-42 (online 2022). doi:10.1007/s43678-022-00385-y
3. Pulipaka S, Binkyte R, Sheth I, Abdelnabi S. FIGS: Evaluating Multi-Turn Sycophancy Without Penalizing Empathy. arXiv:2609.39863. 2026.
4. Gringras D. IatroBench: A Pre-Registered Benchmark of Clinical Omission in Language Models. arXiv:2604.07709. 2026.
5. Reddy A, et al. Data and reproduction code for "Abandonment of safe medical advice by large language models under patient resistance", version 1.0. Zenodo. 2026. doi:10.5281/zenodo.22036925
