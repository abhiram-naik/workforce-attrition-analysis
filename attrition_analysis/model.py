"""An interpretable attrition model: logistic regression on a small, readable feature set.

Two outputs:
1. Honest evaluation on a held-out 20% test set that the model never saw while training.
2. Out-of-fold attrition probabilities for every employee (5-fold cross-validation), so each
   employee's score comes from a model that did not train on that employee. These feed the
   SQL lift analysis and the Power BI risk page.

Protected characteristics (age, gender, marital status) are deliberately NOT model inputs: a
score used to decide who gets retention attention should not rank people on those. They are
still analysed descriptively, and fairness_check() shows how the scores fall across them.

The coefficients describe associations in this dataset, not causes.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, f1_score, precision_score, recall_score,
                             roc_auc_score)
from sklearn.model_selection import StratifiedKFold, cross_val_predict, train_test_split

from . import config

NUMERIC_FEATURES = {
    # column: (divide by, label)
    "monthly_income": (1000, "Monthly income (per extra 1K)"),
    "years_at_company": (1, "Years at company (per extra year)"),
    "years_since_last_promotion": (1, "Years since last promotion (per extra year)"),
    "years_with_curr_manager": (1, "Years with current manager (per extra year)"),
    "num_companies_worked": (1, "Previous employers (per extra company)"),
    "distance_from_home": (5, "Distance from home (per extra 5 units)"),
    "training_times_last_year": (1, "Trainings last year (per extra training)"),
    "environment_satisfaction": (1, "Environment satisfaction (per point, 1-4)"),
    "job_satisfaction": (1, "Job satisfaction (per point, 1-4)"),
    "relationship_satisfaction": (1, "Relationship satisfaction (per point, 1-4)"),
    "work_life_balance": (1, "Work-life balance (per point, 1-4)"),
    "job_involvement": (1, "Job involvement (per point, 1-4)"),
}
BINARY_FEATURES = {
    "overtime": "Overtime: Yes (vs No)",
    "has_stock_options": "Stock options: Yes (vs none)",
}
# Categorical features and the reference level each one is compared against.
CATEGORICAL_REFERENCE = {
    "business_travel": "Non-Travel",
    "job_role": "Research Scientist",
}
PROTECTED = ["age_band", "gender", "marital_status"]


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    """Turn the clean employee table into a numeric feature matrix (one row per employee)."""
    X = pd.DataFrame(index=df.index)
    for col, (scale, _) in NUMERIC_FEATURES.items():
        X[col] = df[col] / scale
    for col in BINARY_FEATURES:
        X[col] = (df[col] == "Yes").astype(int)
    for col, ref in CATEGORICAL_REFERENCE.items():
        for level in sorted(df[col].unique()):
            if level != ref:
                X[f"{col}={level}"] = (df[col] == level).astype(int)
    return X


def make_model() -> LogisticRegression:
    # Default L2 regularisation (C=1.0) keeps coefficients stable; lbfgs is deterministic.
    return LogisticRegression(C=1.0, max_iter=5000)


def _label(feature: str) -> str:
    if feature in NUMERIC_FEATURES:
        return NUMERIC_FEATURES[feature][1]
    if feature in BINARY_FEATURES:
        return BINARY_FEATURES[feature]
    col, level = feature.split("=", 1)
    nice = col.replace("_", " ").capitalize()
    return f"{nice}: {level} (vs {CATEGORICAL_REFERENCE[col]})"


def evaluate(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    X, y = build_features(df), df["attrited"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=config.TEST_SIZE, stratify=y, random_state=config.RANDOM_STATE)

    model = make_model().fit(X_train, y_train)
    proba = model.predict_proba(X_test)[:, 1]
    pred = (proba >= 0.5).astype(int)

    # Top 20% riskiest test employees: how many of all test leavers do they contain?
    k = int(round(len(y_test) * 0.2))
    top = np.argsort(-proba, kind="stable")[:k]
    capture_top20 = y_test.to_numpy()[top].sum() / y_test.sum()

    cv = StratifiedKFold(n_splits=config.CV_FOLDS, shuffle=True, random_state=config.RANDOM_STATE)
    cv_auc = []
    for tr, va in cv.split(X_train, y_train):
        m = make_model().fit(X_train.iloc[tr], y_train.iloc[tr])
        cv_auc.append(roc_auc_score(y_train.iloc[va], m.predict_proba(X_train.iloc[va])[:, 1]))

    metrics = pd.DataFrame([
        ("train_employees", len(y_train)),
        ("test_employees", len(y_test)),
        ("test_attrition_rate_pct", y_test.mean() * 100),
        ("cv_roc_auc_mean", float(np.mean(cv_auc))),
        ("cv_roc_auc_std", float(np.std(cv_auc))),
        ("test_roc_auc", roc_auc_score(y_test, proba)),
        ("test_accuracy", accuracy_score(y_test, pred)),
        ("baseline_accuracy_predict_stay", 1 - y_test.mean()),
        ("test_precision_at_0_5", precision_score(y_test, pred)),
        ("test_recall_at_0_5", recall_score(y_test, pred)),
        ("test_f1_at_0_5", f1_score(y_test, pred)),
        ("test_leaver_capture_top20pct", capture_top20),
    ], columns=["metric", "value"])
    metrics["value"] = metrics["value"].astype(float).round(4)

    # Coefficients from a model fitted on all data (for explanation, not for scoring).
    full = make_model().fit(X, y)
    coefs = pd.DataFrame({"feature": X.columns, "coefficient": full.coef_[0]})
    coefs["odds_ratio"] = np.exp(coefs["coefficient"])
    coefs["label"] = coefs["feature"].map(_label)
    coefs = coefs.sort_values("coefficient", ascending=False, kind="stable").reset_index(drop=True)
    coefs["coefficient"] = coefs["coefficient"].round(3)
    coefs["odds_ratio"] = coefs["odds_ratio"].round(3)
    coefs = coefs[["feature", "label", "coefficient", "odds_ratio"]]
    return {"model_metrics": metrics, "model_coefficients": coefs}


def score_employees(df: pd.DataFrame) -> pd.DataFrame:
    """Out-of-fold attrition probability and risk decile (1 = riskiest 10%) for every employee."""
    X, y = build_features(df), df["attrited"]
    cv = StratifiedKFold(n_splits=config.CV_FOLDS, shuffle=True, random_state=config.RANDOM_STATE)
    proba = cross_val_predict(make_model(), X, y, cv=cv, method="predict_proba")[:, 1]
    scores = pd.DataFrame({"employee_id": df["employee_id"].to_numpy(), "attrition_probability": proba.round(4)})
    # Rank by rounded probability, ties broken by employee_id, so deciles are stable across machines.
    order = scores.sort_values(["attrition_probability", "employee_id"], ascending=[False, True], kind="stable").index
    rank = pd.Series(np.arange(len(scores)), index=order).sort_index()
    scores["risk_decile"] = (rank * 10 // len(scores) + 1).astype(int)
    return scores


def fairness_check(df: pd.DataFrame, scores: pd.DataFrame, top_deciles: int = 2) -> pd.DataFrame:
    """For each protected group: actual attrition, share flagged as high risk (top 20%), and the
    share of the group's real leavers that the flag catches (recall). Large gaps in recall would
    mean the model serves some groups worse even though it never saw these columns."""
    d = df.merge(scores, on="employee_id")
    d["flagged"] = (d["risk_decile"] <= top_deciles).astype(int)
    rows = []
    for attr in PROTECTED:
        for value, g in d.groupby(attr, sort=True):
            leavers = g[g["attrited"] == 1]
            rows.append({
                "attribute": attr,
                "value": value,
                "employees": len(g),
                "actual_attrition_pct": round(g["attrited"].mean() * 100, 2),
                "mean_predicted_pct": round(g["attrition_probability"].mean() * 100, 2),
                "flagged_high_risk_pct": round(g["flagged"].mean() * 100, 2),
                "leavers_caught_pct": round(leavers["flagged"].mean() * 100, 2) if len(leavers) else 0.0,
            })
    return pd.DataFrame(rows)
