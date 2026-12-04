# Survey Response Analysis — Writeup

## Question

What actually moves people's answers to moral-judgment questions — and what only
*looks* like it does once you correct for running many tests at once? This project
cleans a messy multi-wave survey dataset and runs a battery of chi-squared tests to
find out.

## Data

The dataset spans four survey waves — two collected in 2023, one in 2024, and one in
2025. Each wave pairs demographic questions (age, gender, political self-description,
upbringing, religiousness, education level) with a bank of "Am I a jerk?"-style
moral-judgment scenarios answered on a **Not / Somewhat / Strongly** a jerk scale.

Because the waves were collected separately, they arrive with inconsistent
formatting. The survey CSVs come from a private dataset and are **not redistributed**
here; the notebook expects them in a local `data/` folder
(`survey_2023_a.csv`, `survey_2023_b.csv`, `survey_2024.csv`, `survey_2025.csv`).

## Method

**Cleaning (`clean_dataframe()`).** A reusable function applied to each wave before
merging: strips whitespace from column names, replaces embedded newlines in question
text, unifies quote characters (`"` → `'`), coerces age to a consistent integer type,
and fixes a "Famale" → "Female" typo. Waves are merged with an outer `pd.concat` so
wave-specific questions survive as sparse columns.

**Tests.** Eight analyses, each a chi-squared test of independence
(`scipy.stats.chi2_contingency`) unless noted:

1. Political beliefs vs. upbringing — row-normalized crosstab, stacked bar chart
2. Overall distribution of political beliefs
3. **Priming effect** — the two 2023 waves are identical except one opened with an
   extra "are you a good person?" priming question; test per shared question
4. **Gender-swap effect** — 10 scenario pairs identical except for the genders
   involved; test per pair on the Not / Strongly counts
5. Survey completion times — histogram of response hour
6. **Religiousness** — every scenario question against self-rated religiousness
7. **Education level** — graduate- vs. undergraduate-level respondents
8. **Time of day** — responses binned morning / afternoon / evening / night

**Multiple-comparison correction.** Every test prints raw p-values alongside
**Bonferroni-corrected** ones (p × number of tests). Running dozens of tests at once
inflates the false-positive rate, so the corrected column is the honest one — several
results that look significant on their raw p-value do not survive correction.

## Findings

- The **gender-swap** analysis is the clearest signal: a subset of scenarios show a
  significant difference in judgment when only the subject's gender is changed
  (see [`docs/GENDER_SWAP_WRITEUP.md`](docs/GENDER_SWAP_WRITEUP.md) for that analysis in depth).
- Most other factors (priming, education level, time of day) show few or no
  differences that survive Bonferroni correction — a reminder that with enough
  questions, some raw p-values will dip below 0.05 by chance alone.

## Takeaway

The analytical point of the project is discipline about multiple comparisons: the
raw-vs-corrected p-value tables make explicit how many "findings" evaporate once you
account for the number of tests being run.
