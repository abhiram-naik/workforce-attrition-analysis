"""Checks on the committed processed data (the files Power BI loads)."""
import pandas as pd

from attrition_analysis import config, transform


def test_processed_employees_are_valid():
    df = pd.read_csv(config.PROCESSED_DIR / "employees.csv")
    assert len(df) == 1470
    assert transform.validate(df) == []
    assert df["attrited"].sum() == 237


def test_every_employee_has_one_score():
    emp = pd.read_csv(config.PROCESSED_DIR / "employees.csv")
    s = pd.read_csv(config.PROCESSED_DIR / "employee_scores.csv")
    assert sorted(s["employee_id"]) == sorted(emp["employee_id"])
    assert s["risk_decile"].value_counts().sort_index().tolist() == [147] * 10
