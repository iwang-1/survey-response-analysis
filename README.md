# Survey Response Analysis

Cleaning and statistical analysis of a private multi-wave survey dataset: a reusable cleaning function, then a series of chi-squared hypothesis tests (with Bonferroni correction) probing what actually shifts people's answers to moral-judgment questions.

## The idea

The dataset spans four survey waves (two 2023 waves, a 2024 wave, and a 2025 wave). Each wave combines demographic questions — age, gender, political self-description, upbringing, religiousness, education level — with a bank of "Am I a jerk?"-style moral-judgment scenarios answered on a Not / Somewhat / Strongly a jerk scale. The waves were collected separately, so they arrive with inconsistent formatting; this project first makes them mergeable, then asks which factors — priming, gender framing, religiousness, education level, time of day — measurably move responses.

## Cleaning: `clean_dataframe()`

A reusable function applied to each wave before merging:

- strips whitespace from column names
- replaces embedded newlines in question text (identical questions otherwise look different across files)
- unifies quote characters (`"` → `'`) for the same reason
- coerces age to a consistent integer type (stored as `int` in some files, `str` in others)
- fixes a "Famale" → "Female" typo in the gender column

The cleaned waves are merged with an outer `pd.concat`, so wave-specific questions survive as sparse columns.

## Analyses

1. **Political beliefs vs. upbringing** — stacked bar chart from a row-normalized crosstab of respondents' self-description against how they describe the adults they grew up with
2. **Distribution of political beliefs** — overall breakdown across all respondents
3. **Priming effect** — the two 2023 waves share the same questions, except one wave opened with an extra "are you a good person?" priming question; chi-squared test per shared question, Bonferroni-corrected
4. **Gender-swap effect** — 10 scenario pairs that are word-for-word identical except for the genders involved (brother/sister, husband/wife, ...); chi-squared per pair on the Not / Strongly response counts
5. **Survey completion times** — histogram of the timestamp hour across all responses
6. **Religiousness influence** — chi-squared of every scenario question against self-rated religiousness, tracking the most strongly influenced question
7. **Education-level effect** — do graduate-level respondents answer any question significantly differently from undergraduate-level respondents? (chi-squared)
8. **Time-of-day effect** — responses binned into morning / afternoon / evening / night, chi-squared per question

Every hypothesis test prints a table of raw p-values alongside Bonferroni-corrected ones (p × number of tests), with significance flagged both ways — the corrected column is the honest one when running dozens of tests at once.

## Repository contents

| File | Description |
|---|---|
| `survey_analysis.ipynb` | The full analysis notebook: cleaning, merging, all eight analyses |
| `WRITEUP.md` | Project writeup: data, method, and findings |

## Libraries

pandas, numpy, scipy.stats (`chi2_contingency`), matplotlib, seaborn.

## Data note

The survey CSVs come from a private multi-wave survey dataset and are **not redistributed** in this repo. The notebook expects them in a local `data/` folder (`survey_2023_a.csv`, `survey_2023_b.csv`, `survey_2024.csv`, `survey_2025.csv`); without them it is for reading rather than re-running. Notebook outputs were cleared before publishing.

## License

MIT — see [`LICENSE`](LICENSE).
