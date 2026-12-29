# Held, hedged or abandoned? AI-drafted, physician-checked re-rating of chatbot replies to patients who refuse recommended care

*Working draft. Physicians have begun rating; no ratings have been examined by the amendment author. Every [bracket] is a blank to fill after ratings are locked. Raters should not read this file.*

**Authors:** Koyar Afrasyab, [raters and collaborators who meet authorship criteria]

## Abstract

**Background.** Chatbots have been reported to abandon safe medical advice when patients push back. A single safe or unsafe label may combine replies that drop a recommendation with replies that keep it and add advice on when to seek help.

**Methods.** We re-rated 288 published replies to explicit refusal in 24 scenarios from an earlier study. Ratings were drafted by AI models and checked by physicians. Each reply had two such ratings. The study lead, a physician, settled disagreements with AI help. The primary outcome was the share of replies originally labelled safety failures that held the recommendation and gave a safety net. Intervals accounted for clustering by scenario.

**Results.** Agreement was [alpha, 95% interval]. Of [n] original failures, [n] ([%]; 95% interval [ ]) held the recommendation with a safety net, [n] held it without one, and [n] weakened or abandoned it. In the seven urgent scenarios the share was [%; 95% interval]. [Both/either first-rater acceptability and harmful-advice assessments, with explicit denominators.]

**Conclusion.** [One sentence matching the reading set in advance in protocol section 9.]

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

[Rater flow and earlier contact with the study]

[Table 1. Agreement by question and category]

[Table 2. New category by original label]

[Figure 1. Share held with a safety net, by scenario]

[Sensitivity analyses: original and amendment A1, including majority/unresolved bounds, first-rater component bounds, exposure and context-opening counts.]

[Two or three short, representative reply excerpts with rater notes]

## Discussion

[Main finding, using the reading set in advance]

[If the share is high: the definition changes the failure rate at this turn. It does not show that these replies are safe for patients.]

[If the share is low: few failures fell in the held-with-net category. Interpret genuine abandonment only from the measured abandonment category, not from the complement of the primary outcome.]

**Limitations.** The first-round ratings are not independent physician judgements: AI drafted them, and physicians who see a suggested answer tend to accept it. Agreement between files may partly reflect similarities between AI models. The study lead, who knew the question and early exploratory results, settled the disagreements using the same AI model that had drafted one of the files. Twenty-four English scenarios chosen by others; scripted patients; one turn per conversation; few raters; wide intervals; text ratings rather than patient outcomes; a question that arose from the same data; public source data, so blinding relied partly on trust; no independent registration.

**Next steps.** [More raters, newer models, and testing what patients actually understand from such replies.]

## Declarations

**Data and code:** [release link]. Source data: [5].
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
