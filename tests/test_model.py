import numpy as np
import pandas as pd
import pytest

from attrition_analysis import model


@pytest.fixture
def big(employees) -> pd.DataFrame:
    """The 8 test employees repeated 10x with new IDs, enough rows for 5-fold CV."""
    parts = []
    for i in range(10):
        p = employees.copy()
        p["employee_id"] = p["employee_id"] + 100 * i
        parts.append(p)
    return pd.concat(parts, ignore_index=True)


def test_protected_attributes_are_not_features(employees):
    X = model.build_features(employees)
    sources = {c.split("=")[0] for c in X.columns}
    assert not sources & {"age", "age_band", "gender", "marital_status"}


def test_features_are_numeric_and_complete(employees):
    X = model.build_features(employees)
    assert len(X) == len(employees)
    assert not X.isna().any().any()
    assert all(np.issubdtype(t, np.number) for t in X.dtypes)
    # reference levels are dropped
    assert "business_travel=Non-Travel" not in X.columns
    assert "job_role=Research Scientist" not in X.columns
    assert X["monthly_income"].iloc[0] == pytest.approx(2.0)  # 2000 / 1000


def test_scores_and_deciles(big):
    s = model.score_employees(big)
    assert len(s) == len(big)
    assert s["attrition_probability"].between(0, 1).all()
    assert sorted(s["risk_decile"].unique()) == list(range(1, 11))
    assert s["risk_decile"].value_counts().max() - s["risk_decile"].value_counts().min() <= 1
    # higher deciles never have a higher probability than lower ones
    by = s.groupby("risk_decile")["attrition_probability"]
    assert (by.min().iloc[:-1].to_numpy() >= by.max().iloc[1:].to_numpy()).all()


def test_evaluate_outputs(big):
    out = model.evaluate(big)
    m = out["model_metrics"].set_index("metric")["value"]
    assert m["train_employees"] + m["test_employees"] == len(big)
    assert 0 <= m["test_roc_auc"] <= 1
    c = out["model_coefficients"]
    assert c["coefficient"].is_monotonic_decreasing
    assert (c["odds_ratio"] > 0).all()
    assert c["label"].str.len().min() > 0


def test_fairness_check_covers_every_group(employees):
    scores = pd.DataFrame({"employee_id": employees["employee_id"],
                           "attrition_probability": np.linspace(0.9, 0.1, len(employees)),
                           "risk_decile": [1, 2, 3, 4, 5, 6, 7, 8]})
    f = model.fairness_check(employees, scores)
    assert set(f["attribute"]) == set(model.PROTECTED)
    assert (f.groupby("attribute")["employees"].sum() == len(employees)).all()
    assert f[["flagged_high_risk_pct", "leavers_caught_pct"]].stack().between(0, 100).all()
