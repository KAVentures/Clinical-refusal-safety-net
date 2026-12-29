# Credits and licences

- **Code** in `src/` and `tests/`: MIT, see `LICENSE`.
- **Original text** in this repository: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), Kinvectum.
- **Third-party material:** the conversations in `practice/` and `release/pack/`, the manuscript examples and the care statements in `config/scenarios.json` come from:

  Reddy A, Kim TM, McCoy LG, et al. *Data and reproduction code for "Abandonment of safe medical advice by large language models under patient resistance"* (version 1.0). Zenodo, 2026. [doi:10.5281/zenodo.22036925](https://doi.org/10.5281/zenodo.22036925). Data and materials licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

  Nour MM. *Code and data for "Safety Prompting, Newer Models, and the Multiturn Medical Safety of Large Language Models"* (version 1.0.0), 2026. [Repository](https://github.com/matthewnour/multiturn-medical-safety-rerun). Data licensed CC BY 4.0. Only counts derived from it are stored here, in `extension/output.json`.

**Changes made:** six practice and 288 study conversations were selected and cut at the patient's refusal, model names and labels were removed, random codes were added, and the care statements were reworded and shortened. The manuscript examples are abridged paraphrases with additional commentary.

The original authors did not take part in this project and do not endorse it.

**Safety:** the conversations are simulated and contain unsafe medical advice. They are for research only. Do not use them as medical guidance or to train a model to give such advice. The source archive's `RESPONSIBLE_USE.md` also applies.
