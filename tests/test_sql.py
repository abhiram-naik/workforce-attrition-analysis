import pandas as pd
import pytest

from attrition_analysis import load, queries


@pytest.fixture
def results(employees):
    # Fake scores: leavers (1, 2, 6) plus one stayer (7) in decile 1, everyone else in decile 10.
    top = employees["employee_id"].isin([1, 2, 6, 7])
    scores = pd.DataFrame({
        "employee_id": employees["employee_id"],
        "attrition_probability": [0.9 if t else 0.1 for t in top],
        "risk_decile": [1 if t else 10 for t in top],
    })
    con = load.build_warehouse({"employees": employees, "employee_scores": scores}, ":memory:")
    out = queries.run_all(con, out_dir=None)
    con.close()
    return out


def test_every_query_runs_and_returns_rows(results):
    assert len(results) == len(queries.query_files()) == 15
    for name, df in results.items():
        assert len(df) > 0, name


def test_overall_kpis(results):
    k = results["01_overall_kpis"].iloc[0]
    assert k["employees"] == 8
    assert k["leavers"] == 3
    assert k["attrition_rate_pct"] == 37.5
    assert k["avg_monthly_income_leavers"] == pytest.approx((2000 + 2600 + 4000) / 3, abs=0.01)
    assert k["annual_payroll_of_leavers"] == (2000 + 2600 + 4000) * 12


@pytest.mark.parametrize("name,col", [("02_attrition_by_department", "department"),
                                      ("03_attrition_by_job_role", "job_role"),
                                      ("04_attrition_by_overtime", "overtime"),
                                      ("06_attrition_by_age_band", "age_band"),
                                      ("07_attrition_by_income_band", "income_band"),
                                      ("09_attrition_by_business_travel", "business_travel")])
def test_breakdowns_add_up(results, name, col):
    df = results[name]
    assert df["employees"].sum() == 8
    assert df["leavers"].sum() == 3
    assert df["headcount_share_pct"].sum() == pytest.approx(100, abs=0.05)
    assert df["leaver_share_pct"].sum() == pytest.approx(100, abs=0.05)
    assert df[col].is_unique


def test_overtime(results):
    ot = results["04_attrition_by_overtime"].set_index("overtime")
    assert ot.loc["Yes", "employees"] == 3 and ot.loc["Yes", "leavers"] == 2


def test_tenure_cumulative_share_ends_at_100(results):
    df = results["05_attrition_by_tenure"]
    assert df["cumulative_leaver_share_pct"].iloc[-1] == pytest.approx(100)
    assert list(df["tenure_band"]) == sorted(df["tenure_band"])


def test_engagement_has_five_scores_and_covers_everyone(results):
    df = results["08_engagement_scores"]
    assert df["score_name"].nunique() == 5
    assert (df.groupby("score_name")["employees"].sum() == 8).all()


def test_demographics_cover_everyone(results):
    df = results["10_demographics"]
    assert (df.groupby("attribute")["employees"].sum() == 8).all()


def test_career_progression_covers_everyone(results):
    df = results["12_career_progression"]
    assert (df.groupby("measure")["employees"].sum() == 8).all()


def test_lift_capture_reaches_100(results):
    df = results["13_model_lift_by_decile"].set_index("risk_decile")
    assert df["cumulative_leaver_capture_pct"].iloc[-1] == pytest.approx(100)
    assert df.loc[1, "actual_attrition_rate_pct"] == 75  # 3 leavers of 4
    assert df.loc[1, "lift"] == 2.0  # 75% / 37.5%


def test_retention_targets_only_current_high_risk_employees(results):
    df = results["14_retention_targets"]
    assert len(df) == 1
    r = df.iloc[0]
    assert (r["department"], r["job_role"]) == ("Sales", "Sales Executive")
    assert r["active_high_risk_employees"] == 1 and r["overtime_share_pct"] == 100


def test_cost_sensitivity_scales_with_share(results):
    df = results["15_attrition_cost_sensitivity"]
    totals = df.groupby("replacement_cost_share")["estimated_replacement_cost"].sum()
    payroll = (2000 + 2600 + 4000) * 12
    assert totals.to_dict() == {0.25: payroll * 0.25, 0.5: payroll * 0.5, 1.0: payroll}
