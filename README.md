# Moral-Judgment Survey Stats

[![CI](https://github.com/iwang-1/moral-judgment-survey-stats/actions/workflows/ci.yml/badge.svg)](https://github.com/iwang-1/moral-judgment-survey-stats/actions/workflows/ci.yml)

A small, tested Python package for analysing a multi-wave "Am I a jerk?" survey: it harmonises four separately exported CSV waves, then runs chi-squared tests with a Bonferroni correction. It answers questions such as "does swapping the genders in a scenario change how people judge it?" while keeping the multiple-comparison problem visible. Each analysis returns a DataFrame with the raw p-value, the corrected p-value and both significance flags.

## Analyses

| Function | Question |
|---|---|
| `gender_swap(df, QUESTION_PAIRS)` | 10 scenario pairs, identical except for the genders involved: does the Not / Strongly split differ? Reports each wording's share and the gap in points. |
| `compare_waves(a, b)` | The two 2023 waves ask the same questions, but one opens with a "are you a good person?" priming question: does it shift answers? |
| `compare_groups(df, col)` | Every scenario question against religiousness, year in school, or any other column. |
| `time_of_day(df)` | Do answers differ by morning / afternoon / evening / night? |
| `clean_dataframe(df)` | Per-wave cleaning: whitespace, embedded newlines and quote characters in question text, age stored as `int` in some files and `str` in others, a "Famale" typo. Returns a copy. |

Questions where either variable has fewer than two observed values are skipped, and Bonferroni-adjusted p-values are capped at 1.

## Findings

The most notable result is from the gender-swap pairs: **4 of 10 pairs differ at uncorrected p < 0.05**, with a swing of roughly 15% in those scenarios (brother/sister in the wedding party, a conflict with a father/mother, a separated husband/wife, the trust-fund partner). Gender shifts judgments in some scenarios but is not the main driver. Those figures come from the original notebook run, which tested each pair at an uncorrected 0.05; the package reports the Bonferroni-corrected value next to it. Priming, education level and time of day show few or no differences that survive correction, which is the point of the correction: with dozens of tests, some raw p-values dip below 0.05 by chance. See [`WRITEUP.md`](WRITEUP.md) and [`docs/GENDER_SWAP_WRITEUP.md`](docs/GENDER_SWAP_WRITEUP.md).

## Run it

```bash
pip install -r requirements.txt pytest
python -m pytest -q tests        # 11 offline tests on synthetic surveys
python -m survey_stats           # all analyses on data/*.csv (private, not included)
```

The survey data is private, so the numbers above are **not reproducible from this repo**. The tests instead check each function against synthetic surveys with a known answer: a planted 40-point gender gap is found and "Somewhat" answers are ignored, a dependent question is flagged while an independent one is not, correction never makes a result more significant, and cleaning does not mutate its input. Without `data/` the CLI exits with a message rather than a traceback. It expects `survey_2023_a.csv`, `survey_2023_b.csv`, `survey_2024.csv` and `survey_2025.csv`.

## Contents

| Path | Description |
|---|---|
| `survey_stats/clean.py` | Wave loading and cleaning |
| `survey_stats/chi2.py` | The tests and the Bonferroni correction |
| `survey_stats/pairs.py` | The ten gender-swapped scenario pairs |
| `tests/` | Offline unit tests |
| `notebooks/` | The original exploratory notebooks (survey analysis and gender swap), outputs cleared |

MIT — see [`LICENSE`](LICENSE).
