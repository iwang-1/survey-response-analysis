"""Harmonise survey waves that were exported separately."""
from __future__ import annotations

import os

import pandas as pd

AGE = "How old are you?"
GENDER = "What bests represents your gender?"
WAVE_FILES = ("survey_2024.csv", "survey_2023_a.csv", "survey_2023_b.csv", "survey_2025.csv")

# Demographic / metadata columns: never treated as scenario questions.
NON_SCENARIO = frozenset({
    "Timestamp", AGE, "What year are you?", GENDER,
    "You could describe yourself as...",
    "You could describe the adults you grew up with as...",
    "How would you rate your religiousness?",
    "How would you rate your religiousness / spirituality?",
})


def _age(x):
    if pd.notna(x) and str(x).replace(".", "", 1).isdigit():
        return int(float(x))
    return x


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Return a cleaned copy: one spelling of each question, one type for age, no gender typo."""
    df = df.copy()
    df.columns = (df.columns.str.strip()
                  .str.replace("\n", " ", regex=False)
                  .str.replace('"', "'", regex=False))
    if AGE in df.columns:
        df[AGE] = df[AGE].apply(_age)
    if GENDER in df.columns:
        df[GENDER] = df[GENDER].replace("Famale", "Female")
    return df


def load_waves(data_dir: str = "data") -> dict[str, pd.DataFrame]:
    """Read and clean the four wave CSVs, keyed by file stem (e.g. ``survey_2023_a``)."""
    waves = {}
    for name in WAVE_FILES:
        path = os.path.join(data_dir, name)
        if not os.path.exists(path):
            raise FileNotFoundError(f"{path} not found; the survey data is private and not in this repo")
        waves[name[:-4]] = clean_dataframe(pd.read_csv(path))
    return waves


def scenario_columns(df: pd.DataFrame) -> list[str]:
    return [c for c in df.columns if c not in NON_SCENARIO]
