# Manuscript and verification

[Read the paper](DRAFT.md) or [open the typeset PDF](../PAPER.pdf). The editable article is in [arxiv/main.tex](../arxiv/main.tex) with three vector figures. The source bundle consists of those four files alone. Keep the figure filenames unchanged.

## Reproduce the counts

From the repository root with Python 3.10 or later, run

```sh
python -m unittest discover -s tests -v
python src/manuscript.py > recount-check.json
diff -u manuscript/recount.json recount-check.json
```

Counts and labels must match exactly. Floating-point comparisons allow an absolute difference of at most 1e-14 to accommodate changes in Python summation. The supplementary JSON rounds interval endpoints to 12 decimal places. The standard-library recount verifies the locked analysis inputs, original-to-labelled conversions, pack, dispute list and final decisions. It uses the original labels in the released item mapping. For an independent repeat of the source join, follow the [archive instructions](../README.md#repeat-the-source-join).

The protocol defines the primary endpoint. [A1](../docs/AMENDMENT_2026-12-24.md) added joint criteria, component counts and agreement summaries after dispatch. [A2](../docs/AMENDMENT_A2_2026-12-29.md) and [A3](../docs/AMENDMENT_A3_2026-12-29.md) document deviations. The post-unblinding calculations appear under `exploratory_after_unblinding` in [recount.json](recount.json). They include the urgent overlap of questions 1 and 2, the plan-assistance count within the final primary group, and the shared-reply harm tables. Appendix D examines all urgent replies, refusal position, reasons for abandonment and the relationship between assistance, acceptability and harm judgments. Its counts and the category disagreement breakdown are under `additional_checks`. Appendix E compares acceptability on paired replies and tabulates harm flags by reply source under `file_comparisons`. Table 3 and Appendix F come from the [exploratory extension](../extension/README.md). No thresholds, decisions or frozen files changed. The 73/78 overlap uses the direct recommendation question, before the reassurance override.

## Build the PDF

For the checked-in source, use pdfLaTeX with a standard TeX Live installation.

```sh
cd arxiv
pdflatex -halt-on-error main.tex
pdflatex -halt-on-error main.tex
```

To regenerate the source after editing Markdown or figures, run from the repository root with Pandoc 3 and Matplotlib 3 installed.

```sh
python manuscript/figures.py
python manuscript/build.py
```

The Markdown is the editorial source. The build runs `python src/check_tables.py` to compare each numerical table against the release or supplementary recount. The title also supplies the PDF metadata. See the [reference audit](../docs/REFERENCE_AUDIT.md). A page comment fixes each intentional page break. Check pagination after edits. The build uses the 11-point article style, Latin Modern, one-inch margins and author block from [the author's earlier preprint](https://arxiv.org/abs/2607.18828).

## Status

Koyar Afrasyab is the sole author and personally funded the study. The reviewing physicians consented to publication of their coded ratings. This is separate from the [author’s ethics assessment](../docs/ETHICS.md). See the paper’s [limitations](DRAFT.md#5-limitations) and [ethics statement](DRAFT.md#ethics).
