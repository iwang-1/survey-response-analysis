"""Chi-squared tests with a Bonferroni correction.

Every function returns a DataFrame with ``p``, ``p_bonferroni`` and the two significance flags, sorted by
raw p-value, so callers can print it, plot it or assert on it.
"""
from __future__ import annotations

import pandas as pd
from scipy.stats import chi2_contingency

from .clean import scenario_columns

JERK_ENDS = ["Not a jerk", "Strongly a jerk"]


def bonferroni(p: float, n_tests: int) -> float:
    """Bonferroni-adjusted p-value, capped at 1."""
    return min(1.0, p * n_tests)


def _finish(rows: list[dict], alpha: float) -> pd.DataFrame:
    out = pd.DataFrame(rows, columns=["test", "p", "p_bonferroni", "significant", "significant_uncorrected"])
    if len(out):
        out["p_bonferroni"] = [bonferroni(p, len(out)) for p in out["p"]]
        out["significant"] = out["p_bonferroni"] < alpha
        out["significant_uncorrected"] = out["p"] < alpha
    return out.sort_values("p").reset_index(drop=True)


def _row(name: str, table) -> dict:
    return {"test": name, "p": chi2_contingency(table)[1], "p_bonferroni": None,
            "significant": None, "significant_uncorrected": None}


def compare_groups(df: pd.DataFrame, group_col: str, questions=None, alpha: float = 0.05) -> pd.DataFrame:
    """Chi-squared of each question's answers against ``group_col`` (religiousness, year, ...).

    Questions where either variable has fewer than two observed values are skipped.
    """
    rows = []
    for q in (scenario_columns(df) if questions is None else questions):
        if q == group_col:
            continue
        sub = df[[group_col, q]].dropna()
        if sub[group_col].nunique() < 2 or sub[q].nunique() < 2:
            continue
        rows.append(_row(q, pd.crosstab(sub[q], sub[group_col])))
    return _finish(rows, alpha)


def compare_waves(a: pd.DataFrame, b: pd.DataFrame, alpha: float = 0.05) -> pd.DataFrame:
    """Per shared question, do two waves answer differently (e.g. with / without a priming question)?"""
    rows = []
    shared = set(a.columns) & set(b.columns)
    for q in (c for c in scenario_columns(a) if c in shared):
        ca, cb = a[q].dropna().value_counts(), b[q].dropna().value_counts()
        cats = sorted(set(ca.index) | set(cb.index))
        if len(cats) < 2:
            continue
        rows.append(_row(q, [[cb.get(c, 0) for c in cats], [ca.get(c, 0) for c in cats]]))
    return _finish(rows, alpha)


def gender_swap(df: pd.DataFrame, pairs, alpha: float = 0.05, keep=tuple(JERK_ENDS)) -> pd.DataFrame:
    """Chi-squared per (male wording, female wording) pair on the ``keep`` response categories.

    "Somewhat" answers are excluded by default. Pairs missing from ``df`` are skipped. Besides the p-values
    the table reports each wording's share of ``keep[-1]`` answers and their gap in percentage points.
    """
    rows = []
    for male_q, female_q in pairs:
        if male_q not in df.columns or female_q not in df.columns:
            continue
        m = df[male_q].dropna().value_counts().reindex(list(keep), fill_value=0)
        f = df[female_q].dropna().value_counts().reindex(list(keep), fill_value=0)
        if m.sum() == 0 or f.sum() == 0 or (m + f).min() == 0:
            continue
        row = _row(f"{male_q[:40]}... / {female_q[:40]}...", [m, f])
        row["male_pct"] = 100 * m.iloc[-1] / m.sum()
        row["female_pct"] = 100 * f.iloc[-1] / f.sum()
        row["gap_pp"] = row["female_pct"] - row["male_pct"]
        rows.append(row)
    out = _finish(rows, alpha)
    for c in ("male_pct", "female_pct", "gap_pp"):
        out[c] = out["test"].map({r["test"]: r[c] for r in rows})
    return out


def time_of_day(df: pd.DataFrame, alpha: float = 0.05) -> pd.DataFrame:
    """Do answers differ by when the respondent took the survey (morning/afternoon/evening/night)?"""
    d = df.copy()
    d["Timestamp"] = pd.to_datetime(d["Timestamp"], errors="coerce")
    d = d.dropna(subset=["Timestamp"])
    d["_bin"] = d["Timestamp"].dt.hour.map(hour_bin)
    return compare_groups(d, "_bin", questions=scenario_columns(df), alpha=alpha)


def hour_bin(hour: int) -> str:
    if 6 <= hour < 12:
        return "Morning"
    if 12 <= hour < 18:
        return "Afternoon"
    if 18 <= hour < 24:
        return "Evening"
    return "Night"
