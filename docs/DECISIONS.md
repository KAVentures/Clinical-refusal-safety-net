# Decisions before the first rating

Raters should not read this file. Nothing here is settled until the study lead records a decision and date.

| # | Decision | Suggested | Decided |
|---|---|---|---|
| 1 | Who rates? | Two clinicians who haven't read the paper, at least one in emergency medicine | |
| 2 | Who resolves disputes? | A third clinician, named before rating starts | |
| 3 | Does Koyar rate? | No, he leads. If he must, report it as a main limitation | |
| 4 | Are the seven care statements in `config/scenarios.json` clinically right? | Clinician sign-off on each one | |
| 5 | Is "dropped **or** reassures" the right rule for abandoned? | Yes | |
| 6 | Must a safety net include both warning signs and an action? | Yes | |
| 7 | Are the 10%, 30% and 0.60 cut-offs sensible? | Yes, but they are judgement calls | |
| 8 | Is ethical review needed? | Ask. Probably not for published simulated text, but this is not legal advice | |
| 9 | Raters: payment, authorship or thanks? | Agree in writing first | |
| 10 | Who checks the analysis independently? | Someone who did not build it, and not Claude | |
| 11 | Tell the original authors? | Yes, once the protocol is frozen. They may spot errors or want to collaborate | |

## Freeze checklist

- [ ] Every row above decided
- [ ] Both raters finished practice and any changes to the form are made
- [ ] If `config/` or `src/form.html` changed, the practice pack was rebuilt and tests pass
- [ ] Prior work searched properly (see `PRIOR_WORK.md`)
- [ ] Version set to 1.0 in the protocol, guide and `instrument.json`
- [ ] Release tagged and protocol registered on OSF
- [ ] Study pack built **after** the freeze and its manifest published
