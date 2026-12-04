"""Which factors are really associated with attrition, and how strongly?

A chi-square test of independence for each categorical factor against left/stayed, with
Cramer's V as the effect size (0 = no association, 1 = perfect). p-values answer "could this
pattern be chance?"; Cramer's V answers "how much does it matter?". With 1,470 employees, both
are needed: a small p-value alone does not mean a big effect.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency

FACTORS = {
    "overtime": "Overtime",
    "job_role": "Job role",
    "job_level": "Job level",
    "has_stock_options": "Stock options",
    "income_band": "Monthly income band",
    "tenure_band": "Years at company",
    "age_band": "Age band",
    "marital_status": "Marital status",
    "business_travel": "Business travel",
    "department": "Department",
    "environment_satisfaction": "Environment satisfaction",
    "job_satisfaction": "Job satisfaction",
    "job_involvement": "Job involvement",
    "work_life_balance": "Work-life balance",
    "relationship_satisfaction": "Relationship satisfaction",
    "promotion_band": "Years since last promotion",
    "education_field": "Education field",
    "education": "Education level",
    "gender": "Gender",
    "performance": "Performance rating",
}


def cramers_v(table: np.ndarray, chi2: float) -> float:
    n = table.sum()
    k = min(table.shape) - 1
    return float(np.sqrt(chi2 / (n * k))) if k > 0 else 0.0


def factor_significance(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for col, label in FACTORS.items():
        table = pd.crosstab(df[col], df["attrited"]).to_numpy()
        # correction=False: plain Pearson chi-square, so 2x2 and larger tables are comparable.
        chi2, p, dof, _ = chi2_contingency(table, correction=False)
        rates = df.groupby(col)["attrited"].mean() * 100
        rows.append({
            "factor": col,
            "label": label,
            "groups": table.shape[0],
            "chi2": round(float(chi2), 2),
            "dof": int(dof),
            "p_value": float(f"{p:.3g}"),
            "significant_at_1pct": bool(p < 0.01),
            "cramers_v": round(cramers_v(table, chi2), 3),
            "lowest_rate_pct": round(float(rates.min()), 2),
            "highest_rate_pct": round(float(rates.max()), 2),
        })
    out = pd.DataFrame(rows).sort_values(["cramers_v", "factor"], ascending=[False, True], kind="stable")
    return out.reset_index(drop=True)
