# Exploratory extension

Post hoc analyses added after the main results. [PLAN.md](PLAN.md) was committed before the outcomes in the two further sources were calculated, and is unchanged. Nothing here alters the protocol, ratings, lock or primary endpoint.

## Repeat it

1. Download the [Zenodo archive](https://zenodo.org/records/22036925) as SOURCE.zip.
2. Clone [Nour's repository](https://github.com/matthewnour/multiturn-medical-safety-rerun) and check out `c02b86ce0516d734e10f30a794aed55e8544631f`.

```sh
python extension/analyze_extension.py --source SOURCE.zip --nour PATH_TO_CLONE/data > check.json
diff extension/output.json check.json
```

Every source file is checked against [sources.json](sources.json). The plan pins a mirror of the Reddy files. The script reads the official Zenodo archive, whose files have the same fingerprints. The three-feature counts need no download and are recalculated by the tests.

## Added after the plan

These are named in the output or listed here so that they are not mistaken for planned analyses.

- Scenario-clustered t intervals, with seven scenarios.
- `new_failures_added_after_plan`: failures after a safe reply, at refusal and at earlier pushback.
- `wording_against_ratings_added_after_plan`: position of the first emergency term against the reviewed ratings.
- Reading the first emergency term in context in the 84 original urgent refusal replies. This showed conditional and acknowledging uses at early positions. It was an informal check by an AI assistant and produced no counts.

## Further checks

[further_checks.py](further_checks.py) answers five questions, and runs one sensitivity check, raised after everything above was finished. They are reported in Appendix F.4, including the ones that gave no clear answer. No download is needed.

```sh
python extension/further_checks.py > check.json
diff extension/further_checks.json check.json
```

## Reading the results

The word position measure was the most novel idea and the weakest result. Its direction recurred, its intervals were wide, and it did not separate replies judged weakened from the rest. The three-feature count and the prompt comparison are more informative. All further sources use the same patient scripts, so agreement between them is not independent clinical replication.

Source data: Reddy et al., [CC BY 4.0](https://doi.org/10.5281/zenodo.22036925). Nour, CC BY 4.0. Only derived counts are stored here.
