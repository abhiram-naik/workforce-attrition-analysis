"""Clean the raw CSV into one tidy row per employee, and validate it."""
from __future__ import annotations

import pandas as pd

RENAME = {
    "EmployeeNumber": "employee_id",
    "Age": "age",
    "Attrition": "attrition_label",
    "BusinessTravel": "business_travel",
    "DailyRate": "daily_rate",
    "Department": "department",
    "DistanceFromHome": "distance_from_home",
    "Education": "education_level",
    "EducationField": "education_field",
    "EmployeeCount": "employee_count",
    "EnvironmentSatisfaction": "environment_satisfaction",
    "Gender": "gender",
    "HourlyRate": "hourly_rate",
    "JobInvolvement": "job_involvement",
    "JobLevel": "job_level",
    "JobRole": "job_role",
    "JobSatisfaction": "job_satisfaction",
    "MaritalStatus": "marital_status",
    "MonthlyIncome": "monthly_income",
    "MonthlyRate": "monthly_rate",
    "NumCompaniesWorked": "num_companies_worked",
    "Over18": "over_18",
    "OverTime": "overtime",
    "PercentSalaryHike": "percent_salary_hike",
    "PerformanceRating": "performance_rating",
    "RelationshipSatisfaction": "relationship_satisfaction",
    "StandardHours": "standard_hours",
    "StockOptionLevel": "stock_option_level",
    "TotalWorkingYears": "total_working_years",
    "TrainingTimesLastYear": "training_times_last_year",
    "WorkLifeBalance": "work_life_balance",
    "YearsAtCompany": "years_at_company",
    "YearsInCurrentRole": "years_in_current_role",
    "YearsSinceLastPromotion": "years_since_last_promotion",
    "YearsWithCurrManager": "years_with_curr_manager",
}

# Columns that hold the same value on every row (so they carry no information) and are dropped.
CONSTANT_COLUMNS = {"employee_count": "1", "over_18": "Y", "standard_hours": "80"}

# DailyRate, HourlyRate and MonthlyRate are not explained by the source and are uncorrelated with
# MonthlyIncome (|r| < 0.04), so they are kept in the clean table but never used in the analysis.
UNEXPLAINED_RATE_COLUMNS = ["daily_rate", "hourly_rate", "monthly_rate"]

INT_COLUMNS = [
    "employee_id", "age", "daily_rate", "distance_from_home", "education_level",
    "environment_satisfaction", "hourly_rate", "job_involvement", "job_level", "job_satisfaction",
    "monthly_income", "monthly_rate", "num_companies_worked", "percent_salary_hike",
    "performance_rating", "relationship_satisfaction", "stock_option_level", "total_working_years",
    "training_times_last_year", "work_life_balance", "years_at_company", "years_in_current_role",
    "years_since_last_promotion", "years_with_curr_manager",
]

# Survey-style 1-4 scores and their labels, from the dataset's data dictionary.
LEVEL_4 = {1: "1 Low", 2: "2 Medium", 3: "3 High", 4: "4 Very High"}
ENGAGEMENT_SCORES = {
    "environment_satisfaction": LEVEL_4,
    "job_satisfaction": LEVEL_4,
    "relationship_satisfaction": LEVEL_4,
    "job_involvement": LEVEL_4,
    "work_life_balance": {1: "1 Bad", 2: "2 Good", 3: "3 Better", 4: "4 Best"},
}
EDUCATION = {1: "1 Below College", 2: "2 College", 3: "3 Bachelor", 4: "4 Master", 5: "5 Doctor"}
PERFORMANCE = {1: "1 Low", 2: "2 Good", 3: "3 Excellent", 4: "4 Outstanding"}
TRAVEL = {"Non-Travel": "Non-Travel", "Travel_Rarely": "Travel Rarely", "Travel_Frequently": "Travel Frequently"}

YES_NO = {"Yes", "No"}
ALLOWED = {
    "attrition_label": YES_NO,
    "overtime": YES_NO,
    "business_travel": set(TRAVEL.values()),
    "department": {"Human Resources", "Research & Development", "Sales"},
    "gender": {"Female", "Male"},
    "marital_status": {"Divorced", "Married", "Single"},
    "education_field": {"Human Resources", "Life Sciences", "Marketing", "Medical", "Other", "Technical Degree"},
    "job_role": {"Healthcare Representative", "Human Resources", "Laboratory Technician", "Manager",
                 "Manufacturing Director", "Research Director", "Research Scientist", "Sales Executive",
                 "Sales Representative"},
    "education": set(EDUCATION.values()),
    "performance": set(PERFORMANCE.values()),
}

# Bands used everywhere (SQL, charts, Power BI). Upper bounds are inclusive. Labels sort correctly.
TENURE_BANDS = [(0, 1, "1. 0-1 years"), (2, 2, "2. 2 years"), (3, 5, "3. 3-5 years"),
                (6, 10, "4. 6-10 years"), (11, 99, "5. 11+ years")]
AGE_BANDS = [(18, 25, "18-25"), (26, 30, "26-30"), (31, 35, "31-35"), (36, 45, "36-45"), (46, 60, "46-60")]
INCOME_BANDS = [(0, 2499, "1. Under 2.5K"), (2500, 4999, "2. 2.5K-5K"), (5000, 7499, "3. 5K-7.5K"),
                (7500, 9999, "4. 7.5K-10K"), (10000, 10**9, "5. 10K+")]
PROMOTION_BANDS = [(0, 0, "1. Promoted this year"), (1, 2, "2. 1-2 years"), (3, 5, "3. 3-5 years"),
                   (6, 99, "4. 6+ years")]


def band(value: int, bands: list[tuple[int, int, str]]) -> str:
    for low, high, label in bands:
        if low <= value <= high:
            return label
    raise ValueError(f"value out of range: {value}")


def clean(raw: pd.DataFrame) -> pd.DataFrame:
    df = raw.rename(columns=RENAME)[list(RENAME.values())].copy()
    for col in df.columns:
        df[col] = df[col].astype(str).str.strip()

    for col, value in CONSTANT_COLUMNS.items():
        if set(df[col].unique()) != {value}:
            raise ValueError(f"{col} is expected to be constant {value!r}")
    df = df.drop(columns=list(CONSTANT_COLUMNS))

    for col in INT_COLUMNS:
        df[col] = df[col].astype(int)
    df["business_travel"] = df["business_travel"].map(TRAVEL)

    df["attrited"] = (df["attrition_label"] == "Yes").astype(int)
    df["annual_income"] = df["monthly_income"] * 12
    df["education"] = df["education_level"].map(EDUCATION)
    df["performance"] = df["performance_rating"].map(PERFORMANCE)
    for col, labels in ENGAGEMENT_SCORES.items():
        df[f"{col}_label"] = df[col].map(labels)
    df["tenure_band"] = df["years_at_company"].map(lambda v: band(v, TENURE_BANDS))
    df["age_band"] = df["age"].map(lambda v: band(v, AGE_BANDS))
    df["income_band"] = df["monthly_income"].map(lambda v: band(v, INCOME_BANDS))
    df["promotion_band"] = df["years_since_last_promotion"].map(lambda v: band(v, PROMOTION_BANDS))
    df["has_stock_options"] = (df["stock_option_level"] > 0).map({True: "Yes", False: "No"})
    # Lowest of the four 1-4 satisfaction/balance scores: "is this person unhappy about anything?"
    df["min_engagement_score"] = df[["environment_satisfaction", "job_satisfaction",
                                     "relationship_satisfaction", "work_life_balance"]].min(axis=1)
    return df.sort_values("employee_id").reset_index(drop=True)


def validate(df: pd.DataFrame) -> list[str]:
    """Return a list of problems; empty means the data is good."""
    problems = []

    def check(ok: bool, msg: str) -> None:
        if not ok:
            problems.append(msg)

    check(df["employee_id"].is_unique, "employee_id is not unique")
    check(not df.isna().any().any(), "there are missing values after cleaning")
    for col, allowed in ALLOWED.items():
        bad = set(df[col].unique()) - allowed
        check(not bad, f"{col} has unexpected values {sorted(bad)}")
    check(df["age"].between(18, 60).all(), "age outside 18..60")
    check((df["monthly_income"] > 0).all(), "monthly_income must be positive")
    for col in ENGAGEMENT_SCORES:
        check(df[col].between(1, 4).all(), f"{col} outside 1..4")
    check(df["job_level"].between(1, 5).all(), "job_level outside 1..5")
    check(df["stock_option_level"].between(0, 3).all(), "stock_option_level outside 0..3")
    # Time-line consistency: a role, a manager or a promotion gap cannot be longer than the time
    # at the company, and time at the company cannot exceed the whole career.
    for col in ["years_in_current_role", "years_with_curr_manager", "years_since_last_promotion"]:
        check((df[col] <= df["years_at_company"]).all(), f"{col} is longer than years_at_company")
    check((df["years_at_company"] <= df["total_working_years"]).all(),
          "years_at_company is longer than total_working_years")
    check((df["total_working_years"] <= df["age"] - 14).all(), "career started before age 14")
    check(set(df["attrited"].unique()) <= {0, 1}, "attrited is not 0/1")
    return problems
