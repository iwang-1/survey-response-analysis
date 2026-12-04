# How Gender Affects Perception

This project examines whether the gender of the people in a moral-judgment scenario changes how respondents judge the person telling the story. It uses a survey dataset I had access to (collected in several waves across 2023–2025; not redistributed here) in which respondents read short "Am I a jerk?"-style scenarios and rated the storyteller on a scale of Not / Somewhat / Strongly a jerk.

## Data and cleaning

Four survey CSV files were merged with `pd.concat`. Cleaning steps:

- fixed a "Famale" → "Female" typo in the gender column (115 female respondents total after the fix)
- normalized question text — embedded newlines and inconsistent quote characters made identical questions look different across files
- fixed ages stored as `int` in some files and `str` in others

## Method

The 20 scenario questions pair up into 10 gender-swapped pairs: each pair describes the same scenario, with only the genders of the people involved swapped (e.g. brother vs. sister, husband vs. wife). "Somewhat a jerk" responses were excluded so each pair reduces to a clean Not / Strongly contingency table, and a chi-squared test (`scipy.stats.chi2_contingency`) was run per pair.

**Null hypothesis:** the gender of the people in the scenario does not affect how respondents judge the storyteller.

## Results

4 of the 10 scenario pairs were statistically significant at p < 0.05:

1. a brother/sister asked to be in the wedding party as groomsman/bridesmaid
2. a conflict involving a father/mother
3. a husband/wife who is separated
4. the trust-fund kid splitting expenses 50/50 with a less well-off partner

In the significant scenarios, the response distribution swung by roughly 15% depending on which gender version a respondent saw.

## Conclusion

Gender influences perception in some scenarios — a meaningful minority of the pairs showed a real, measurable swing — but it is not the primary factor: in most scenarios, judgments were statistically indistinguishable regardless of the genders involved.

## Tools

pandas, scipy.stats (`chi2_contingency`), matplotlib. The analysis code is in [`notebooks/gender_swap.ipynb`](../notebooks/gender_swap.ipynb).
