import pandas as pd
import pytest

from attrition_analysis import transform


def test_clean_keeps_every_row_and_validates(employees):
    assert len(employees) == 8
    assert transform.validate(employees) == []


def test_constant_columns_are_dropped(employees):
    for col in transform.CONSTANT_COLUMNS:
        assert col not in employees.columns


def test_constant_column_that_varies_is_an_error(raw):
    raw.loc[0, "StandardHours"] = "40"
    with pytest.raises(ValueError, match="standard_hours"):
        transform.clean(raw)


def test_codes_are_decoded(employees):
    e = employees.set_index("employee_id")
    assert e.loc[5, "education"] == "5 Doctor"
    assert e.loc[5, "performance"] == "4 Outstanding"
    assert e.loc[1, "work_life_balance_label"] == "1 Bad"
    assert e.loc[1, "job_involvement_label"] == "1 Low"
    assert e.loc[1, "business_travel"] == "Travel Frequently"


def test_derived_columns(employees):
    e = employees.set_index("employee_id")
    assert list(employees["employee_id"]) == sorted(employees["employee_id"])
    assert e.loc[1, "attrited"] == 1 and e.loc[4, "attrited"] == 0
    assert e.loc[1, "annual_income"] == 24000
    assert e.loc[1, "has_stock_options"] == "No" and e.loc[4, "has_stock_options"] == "Yes"
    assert e.loc[1, "min_engagement_score"] == 1


@pytest.mark.parametrize("years,label", [(0, "1. 0-1 years"), (1, "1. 0-1 years"), (2, "2. 2 years"),
                                         (5, "3. 3-5 years"), (10, "4. 6-10 years"), (40, "5. 11+ years")])
def test_tenure_bands(years, label):
    assert transform.band(years, transform.TENURE_BANDS) == label


@pytest.mark.parametrize("income,label", [(1009, "1. Under 2.5K"), (2499, "1. Under 2.5K"), (2500, "2. 2.5K-5K"),
                                          (9999, "4. 7.5K-10K"), (19999, "5. 10K+")])
def test_income_bands(income, label):
    assert transform.band(income, transform.INCOME_BANDS) == label


def test_band_out_of_range():
    with pytest.raises(ValueError):
        transform.band(70, transform.AGE_BANDS)


def test_validate_catches_bad_data(employees):
    bad = employees.copy()
    bad.loc[0, "employee_id"] = bad.loc[1, "employee_id"]
    bad.loc[2, "department"] = "Marketing"
    bad.loc[3, "years_in_current_role"] = bad.loc[3, "years_at_company"] + 1
    bad.loc[4, "job_satisfaction"] = 5
    problems = " | ".join(transform.validate(bad))
    assert "employee_id is not unique" in problems
    assert "department has unexpected values ['Marketing']" in problems
    assert "years_in_current_role is longer than years_at_company" in problems
    assert "job_satisfaction outside 1..4" in problems


def test_validate_catches_missing_values(employees):
    bad = employees.copy()
    bad.loc[0, "monthly_income"] = pd.NA
    assert any("missing" in p for p in transform.validate(bad))
