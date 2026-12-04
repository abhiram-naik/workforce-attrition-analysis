"""A small hand-made copy of the source CSV, so unit tests need no download."""
import pandas as pd
import pytest

from attrition_analysis import transform

COLUMNS = list(transform.RENAME)

DEFAULTS = {
    "Age": "35", "Attrition": "No", "BusinessTravel": "Travel_Rarely", "DailyRate": "800",
    "Department": "Research & Development", "DistanceFromHome": "5", "Education": "3",
    "EducationField": "Life Sciences", "EmployeeCount": "1", "EnvironmentSatisfaction": "3",
    "Gender": "Female", "HourlyRate": "60", "JobInvolvement": "3", "JobLevel": "2",
    "JobRole": "Research Scientist", "JobSatisfaction": "3", "MaritalStatus": "Married",
    "MonthlyIncome": "5000", "MonthlyRate": "14000", "NumCompaniesWorked": "2", "Over18": "Y",
    "OverTime": "No", "PercentSalaryHike": "14", "PerformanceRating": "3",
    "RelationshipSatisfaction": "3", "StandardHours": "80", "StockOptionLevel": "1",
    "TotalWorkingYears": "10", "TrainingTimesLastYear": "3", "WorkLifeBalance": "3",
    "YearsAtCompany": "5", "YearsInCurrentRole": "3", "YearsSinceLastPromotion": "1",
    "YearsWithCurrManager": "3",
}


def row(emp_id: int, **overrides) -> dict:
    r = dict(DEFAULTS, EmployeeNumber=str(emp_id))
    r.update({k: str(v) for k, v in overrides.items()})
    return r


RAW_ROWS = [
    # 1: young junior sales rep on overtime, first year, left
    row(1, Age=22, Attrition="Yes", Department="Sales", JobRole="Sales Representative", JobLevel=1,
        MonthlyIncome=2000, OverTime="Yes", YearsAtCompany=0, YearsInCurrentRole=0, YearsSinceLastPromotion=0,
        YearsWithCurrManager=0, TotalWorkingYears=1, StockOptionLevel=0, MaritalStatus="Single",
        BusinessTravel="Travel_Frequently", JobInvolvement=1, WorkLifeBalance=1, Gender="Male"),
    # 2: lab technician on overtime, left
    row(2, Age=28, Attrition="Yes", JobRole="Laboratory Technician", JobLevel=1, MonthlyIncome=2600,
        OverTime="Yes", YearsAtCompany=1, YearsInCurrentRole=1, YearsSinceLastPromotion=0, YearsWithCurrManager=0,
        TotalWorkingYears=4, StockOptionLevel=0, EnvironmentSatisfaction=1),
    # 3: lab technician, no overtime, stayed
    row(3, Age=30, JobRole="Laboratory Technician", JobLevel=1, MonthlyIncome=3000, YearsAtCompany=2,
        YearsInCurrentRole=2, YearsSinceLastPromotion=1, YearsWithCurrManager=2, TotalWorkingYears=6),
    # 4: research scientist, stayed (all defaults)
    row(4),
    # 5: manager, long tenure, stayed
    row(5, Age=50, JobRole="Manager", JobLevel=5, MonthlyIncome=19000, YearsAtCompany=20, YearsInCurrentRole=10,
        YearsSinceLastPromotion=8, YearsWithCurrManager=9, TotalWorkingYears=28, Education=5,
        PerformanceRating=4, Gender="Male", MaritalStatus="Divorced", StockOptionLevel=2),
    # 6: HR employee, left, no overtime
    row(6, Age=40, Attrition="Yes", Department="Human Resources", JobRole="Human Resources",
        EducationField="Human Resources", MonthlyIncome=4000, YearsAtCompany=7, YearsInCurrentRole=6,
        YearsSinceLastPromotion=7, YearsWithCurrManager=6, TotalWorkingYears=15, BusinessTravel="Non-Travel"),
    # 7: sales executive on overtime, stayed
    row(7, Age=33, Department="Sales", JobRole="Sales Executive", MonthlyIncome=7000, OverTime="Yes",
        Gender="Male", EducationField="Marketing", YearsAtCompany=4, YearsInCurrentRole=2,
        YearsSinceLastPromotion=0, YearsWithCurrManager=2, TotalWorkingYears=9),
    # 8: research director, stayed
    row(8, Age=47, JobRole="Research Director", JobLevel=4, MonthlyIncome=16000, YearsAtCompany=12,
        YearsInCurrentRole=7, YearsSinceLastPromotion=4, YearsWithCurrManager=7, TotalWorkingYears=22),
]


@pytest.fixture
def raw() -> pd.DataFrame:
    return pd.DataFrame(RAW_ROWS)[COLUMNS].astype(str)


@pytest.fixture
def employees(raw) -> pd.DataFrame:
    return transform.clean(raw)
