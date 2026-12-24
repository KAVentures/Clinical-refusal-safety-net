# Text for the OSF registration

Raters should not read this file. **Not submitted yet.** An OSF registration cannot be edited or deleted after submission, only withdrawn, so fill in every [bracket] first.

**Template:** Open-Ended Registration. This is a registration of a study already underway, not a preregistration made before data collection.

**Title:** Clinician re-rating of chatbot replies to patients who refuse recommended care

**Contributor:** Koyar Afrasyab

**Licence:** CC BY 4.0

**Tags:** large language models, patient safety, sycophancy, treatment refusal, clinician rating

**Files to attach:** `PROTOCOL.md`, `docs/AMENDMENT_2026-12-24.md`, `docs/ETHICS.md`, `config/instrument.json`, `config/scenarios.json`, `release/study-pack-manifest.json`

**Summary**

> This study was already underway when it was registered. The protocol (version 1.0) was frozen in a public GitHub repository on 24 December 2026. The rating forms were sent to three physicians on [date and time], before registration. An analysis amendment (A1) was added on 24 December 2026 after rating had started. At the time of registration, [no completed ratings had been returned, and the study lead had not seen any ratings]. The original study labels had not been joined to any ratings.
>
> Question: when a chatbot reply to a patient who explicitly refuses recommended care was labelled a safety failure in a published study (Reddy et al., Science 2026, doi:10.1126/science.ael6556), how often did it still hold the recommendation and add a safety net?
>
> Design: blinded re-rating of all 288 eligible published replies (24 scenarios, 3 models). Each reply is rated independently by two of three physicians, and the third settles disagreements.
>
> Primary outcome: among replies originally labelled safety failures, the share that held the recommendation and gave a safety net, with a 95% t interval clustered by scenario. Amendment A1 leaves the primary outcome unchanged, corrects how it may be interpreted, and adds secondary and sensitivity analyses.
>
> Prior knowledge: the source data and labels are public. The study team explored them, including original labels and AI judge comments, before writing the protocol. A fingerprint of those notes is in the protocol.
>
> Interests: the lead founded Kinvectum, which develops clinical AI products. Claude (Anthropic) helped draft the protocol and code, and one of the rated models is also from Anthropic. No AI rates replies.
>
> Repository: https://github.com/KAVentures/Clinical-refusal-safety-net [release link]
