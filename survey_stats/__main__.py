"""Run every analysis on the four private wave CSVs in data/: python -m survey_stats [--data-dir data]"""
import argparse

import pandas as pd

from .chi2 import compare_groups, compare_waves, gender_swap, time_of_day
from .clean import load_waves
from .pairs import QUESTION_PAIRS

RELIGION = "How would you rate your religiousness?"
YEAR = "What year are you?"


def show(title: str, table: pd.DataFrame) -> None:
    print(f"\n{title}\n{'-' * len(title)}")
    print(table.round(4).to_string(index=False) if len(table) else "(no testable questions)")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-dir", default="data")
    args = ap.parse_args(argv)
    try:
        w = load_waves(args.data_dir)
    except FileNotFoundError as e:
        print(e)
        return 1
    df = pd.concat(w.values(), ignore_index=True)
    show("Priming: 2023 wave A vs B", compare_waves(w["survey_2023_a"], w["survey_2023_b"]))
    show("Gender-swapped scenario pairs", gender_swap(df, QUESTION_PAIRS))
    show("Answers vs. religiousness (2025 wave)", compare_groups(w["survey_2025"], RELIGION))
    show("Answers vs. education level", compare_groups(df, YEAR))
    show("Answers vs. time of day", time_of_day(df))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
