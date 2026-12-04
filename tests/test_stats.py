import numpy as np
import pandas as pd
import pytest

from attrition_analysis import stats


def test_cramers_v_perfect_and_none():
    perfect = np.array([[50, 0], [0, 50]])
    assert stats.cramers_v(perfect, chi2=100.0) == pytest.approx(1.0)
    assert stats.cramers_v(np.array([[25, 25], [25, 25]]), chi2=0.0) == 0.0


def test_factor_significance_covers_every_factor(employees):
    out = stats.factor_significance(employees)
    assert set(out["factor"]) == set(stats.FACTORS)
    assert out["cramers_v"].is_monotonic_decreasing
    assert out["p_value"].between(0, 1).all()
    assert (out["lowest_rate_pct"] <= out["highest_rate_pct"]).all()


def test_strong_factor_is_significant():
    # 200 people: 'Yes' group leaves 50%, 'No' group 5%.
    df = pd.DataFrame({"overtime": ["Yes"] * 100 + ["No"] * 100,
                       "attrited": [1] * 50 + [0] * 50 + [1] * 5 + [0] * 95})
    table = pd.crosstab(df["overtime"], df["attrited"]).to_numpy()
    from scipy.stats import chi2_contingency
    chi2, p, _, _ = chi2_contingency(table, correction=False)
    assert p < 0.01
    assert stats.cramers_v(table, chi2) > 0.4
