"""Offline tests on synthetic surveys; the real data is private."""
import numpy as np
import pandas as pd
import pytest

from survey_stats import bonferroni, clean_dataframe, compare_groups, compare_waves, gender_swap, time_of_day
from survey_stats.__main__ import main
from survey_stats.clean import AGE, GENDER

Q_M, Q_F = "My son asked me. Am I a jerk?", "My daughter asked me. Am I a jerk?"


def answers(n_not, n_strong, n_some=0):
    return ["Not a jerk"] * n_not + ["Strongly a jerk"] * n_strong + ["Somewhat a jerk"] * n_some


def test_clean_normalises_columns_age_and_gender_without_mutating():
    raw = pd.DataFrame({" Q\n1 ": [1], 'say "hi"': [2], AGE: ["21.0"], GENDER: ["Famale"]})
    out = clean_dataframe(raw)
    assert list(out.columns) == ["Q 1", "say 'hi'", AGE, GENDER]
    assert out[AGE].iloc[0] == 21 and out[GENDER].iloc[0] == "Female"
    assert " Q\n1 " in raw.columns and raw[GENDER].iloc[0] == "Famale"


def test_clean_leaves_non_numeric_age_alone():
    assert clean_dataframe(pd.DataFrame({AGE: ["18-24", 30]}))[AGE].tolist() == ["18-24", 30]


def test_bonferroni_scales_and_caps_at_one():
    assert bonferroni(0.01, 5) == pytest.approx(0.05)
    assert bonferroni(0.4, 10) == 1.0


def test_gender_swap_detects_planted_gap_and_ignores_somewhat():
    m = pd.Series(answers(80, 20, n_some=500) + [None] * 3)
    f = pd.Series(answers(40, 60, n_some=1))
    n = max(len(m), len(f))
    df = pd.DataFrame({Q_M: m.reindex(range(n)), Q_F: f.reindex(range(n))})
    out = gender_swap(df, [(Q_M, Q_F)])
    assert len(out) == 1 and out.loc[0, "p"] < 1e-6
    assert out.loc[0, "male_pct"] == pytest.approx(20.0)
    assert out.loc[0, "female_pct"] == pytest.approx(60.0)
    assert out.loc[0, "gap_pp"] == pytest.approx(40.0)


def test_gender_swap_null_and_missing_pairs():
    same = pd.DataFrame({Q_M: answers(50, 50), Q_F: answers(50, 50)})
    assert gender_swap(same, [(Q_M, Q_F)]).loc[0, "p"] > 0.9
    assert gender_swap(same, [("absent", Q_F)]).empty


def test_compare_groups_flags_dependent_question_only():
    rng = np.random.default_rng(1)
    rel = rng.choice(["low", "high"], 400)
    dependent = np.where(rel == "high", rng.choice(["a", "b"], 400, p=[.9, .1]),
                         rng.choice(["a", "b"], 400, p=[.1, .9]))
    df = pd.DataFrame({"How would you rate your religiousness?": rel, "dep": dependent,
                       "indep": rng.choice(["a", "b"], 400)})
    out = compare_groups(df, "How would you rate your religiousness?").set_index("test")
    assert out.loc["dep", "significant"] and not out.loc["indep", "significant"]
    assert out.index[0] == "dep"  # sorted by p


def test_compare_groups_skips_constant_questions():
    df = pd.DataFrame({"g": ["x", "y"] * 10, "const": ["a"] * 20})
    assert compare_groups(df, "g").empty


def test_compare_waves_uses_shared_questions_only():
    a = pd.DataFrame({"q": ["yes"] * 40 + ["no"] * 10, "only_a": ["x"] * 50})
    b = pd.DataFrame({"q": ["yes"] * 10 + ["no"] * 40, "only_b": ["x"] * 50})
    out = compare_waves(a, b)
    assert out["test"].tolist() == ["q"] and out.loc[0, "p"] < 1e-6


def test_correction_can_remove_a_marginal_result():
    rng = np.random.default_rng(7)
    g = np.array(["a", "b"] * 60)
    cols = {f"q{i}": rng.choice(["x", "y"], 120) for i in range(20)}
    out = compare_groups(pd.DataFrame({"g": g, **cols}), "g")
    assert out["significant"].sum() <= out["significant_uncorrected"].sum()
    assert (out["p_bonferroni"] >= out["p"]).all() and (out["p_bonferroni"] <= 1).all()


def test_time_of_day_bins_and_tests():
    ts = pd.to_datetime(["2025-01-01 09:00"] * 60 + ["2025-01-01 23:00"] * 60)
    ans = ["a"] * 55 + ["b"] * 5 + ["a"] * 5 + ["b"] * 55
    out = time_of_day(pd.DataFrame({"Timestamp": ts, "q": ans}))
    assert out["test"].tolist() == ["q"] and out.loc[0, "p"] < 1e-6


def test_cli_reports_missing_private_data(tmp_path, capsys):
    assert main(["--data-dir", str(tmp_path)]) == 1
    assert "private" in capsys.readouterr().out
