# Power BI dashboard: spec

`WorkforceAttrition.pbix` is built in Power BI Desktop from files that the pipeline writes. This file is
the blueprint: data model, pages, and a check table so the dashboard numbers match the Python results.

## 1. Data model

| Table | Source | Grain |
|---|---|---|
| `Employees` | `data/processed/employees.csv` left-joined in Power Query to `data/processed/employee_scores.csv` on `employee_id` | one employee (1,470 rows) |
| `Factors` | `reports/tables/factor_significance.csv` | one factor (chi-square test, Cramer's V) |
| `Lift` | `reports/tables/13_model_lift_by_decile.csv` | one risk decile |
| `Fairness` | `reports/tables/model_fairness_check.csv` | one protected group |
| `Cost` | `reports/tables/15_attrition_cost_sensitivity.csv` | department x replacement-cost assumption |
| `Metrics` | `reports/tables/model_metrics.csv` | one model metric |

No relationships are needed: the summary tables are already aggregated by the pipeline, and only
`Employees` is sliced. Power Query adds readable columns to `Employees`: `Tenure`, `Income Band` and
`Since Promotion` (band labels without the `1.` prefix, sorted by the prefixed column), `Job Level`
(`Level 1` ... `Level 5`) and `Risk Group` (High = risk deciles 1-2, Medium = 3-5, Low = 6-10).

Locale: every CSV is read with `en-US` culture, so decimals load correctly on any PC.

Measures: [`measures.dax`](measures.dax). Cards use `FORMAT()` text measures so numbers are shown in full.

The file paths in the report point to `C:\Users\nenav\Downloads\workforce-attrition-analysis\`. To refresh
on another PC: **Transform data > Data source settings > Change source** for each file.

## 2. Pages (1920 x 1080)

### Page 1: Overview (`screenshots/01_overview.png`)
| Visual | Fields |
|---|---|
| 3 dropdown slicers | `department`, `Job Level`, `gender` (they filter every visual on the page) |
| 5 cards | Employees, Left the company, Attrition rate, Attrition overtime vs no overtime, Avg monthly income leavers vs stayers |
| Bar chart | `job_role` x `[Attrition Rate]`, sorted descending |
| Clustered column | `Job Level` x `[Attrition Rate]`, legend `overtime` (blue = No, red = Yes) |
| Column chart | `Tenure` x `[Attrition Rate]` |
| Column chart | `Income Band` x `[Attrition Rate]` |

### Page 2: Drivers (`screenshots/02_drivers.png`)
| Visual | Fields |
|---|---|
| Bar chart | `Factors[label]` x `cramers_v`, legend `Significant` (blue = p < 0.01, grey = not) |
| 6 column charts | `[Attrition Rate]` by job involvement, work-life balance, environment satisfaction, business travel, stock options, years since last promotion |

### Page 3: Risk and retention (`screenshots/03_risk_and_retention.png`)
| Visual | Fields |
|---|---|
| 4 cards | Test ROC AUC, leavers found in the riskiest 20%, current employees at high risk, attrition cost at 50% of pay |
| Column chart | `Lift[Decile]` x `actual_attrition_rate_pct` |
| Line chart | `Lift[Decile]` x `cumulative_leaver_capture_pct` |
| Matrix | `job_role` with `[Headcount]`, `[Avg Predicted Risk]`, `[Overtime Share]`; visual filters `attrited = 0` and `Risk Group = High (top 20%)` |
| Matrix | `Fairness[value]` with actual attrition %, flagged high risk %, leavers caught % |
| Matrix | `Cost[department]` x `Cost[Scenario]`, values `estimated_replacement_cost` |

## 3. Check table (dashboard vs Python)

Checked against `reports/FINDINGS.md` and `reports/tables/` after building:

| Number | Dashboard | Python |
|---|---|---|
| Employees / leavers | 1,470 / 237 | `01_overall_kpis`: 1,470 / 237 |
| Attrition rate | 16.1% | 16.12% |
| Overtime vs no overtime | 30.5% vs 10.4% | `04_attrition_by_overtime`: 30.53 / 10.44 |
| Avg monthly income, leavers vs stayers | 4,787 vs 6,833 | 4,787.09 / 6,832.74 |
| Sales Representative attrition | 39.8% | `03_attrition_by_job_role`: 39.76 |
| Level 1 on overtime | 52.6% | `11_overtime_by_job_level`: 52.56 |
| Test ROC AUC | 0.821 | `model_metrics`: 0.8207 |
| Leavers in riskiest 20% | 64% | `13_model_lift_by_decile` D2: 63.71 |
| Current employees at high risk | 143 | `14_retention_targets`: 143 |
| Cost at 50% of pay | 6.81M | `15_attrition_cost_sensitivity`: 6,807,246 |
