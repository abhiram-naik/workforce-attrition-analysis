# Data

## Source
**IBM HR Analytics Employee Attrition & Performance** sample, as published in IBM's
[employee-attrition-aif360](https://github.com/IBM/employee-attrition-aif360) repository,
file `data/emp_attrition.csv`, pinned to commit `13287d5f717dc978eda249aef4665e04c7cec8b0`.

- **License:** the source repository states that the data is under the
  [Open Database License (ODbL 1.0)](https://opendatacommons.org/licenses/odbl/1-0/) for the database and the
  [Database Contents License (DbCL 1.0)](https://opendatacommons.org/licenses/dbcl/1-0/) for its contents
  (see its README, section "Dataset License Details"). It is the same data as the popular Kaggle dataset
  "IBM HR Analytics Employee Attrition & Performance".
- **Attribution:** IBM HR Analytics Employee Attrition & Performance, IBM, ODbL 1.0 / DbCL 1.0.
- **Share-alike:** the processed tables in `processed/` are a derived database, so they are also offered under
  ODbL 1.0 (the code in this repo stays MIT).
- **What it is:** a *fictional* data set created by IBM data scientists: 1,470 employees, one row each, with
  their role, pay, tenure, survey-style satisfaction scores and whether they left (`Attrition`). It is
  realistic but not a real company's data, and it has no dates.
- **SHA-256 of the CSV:** `a5c31e38bd7fafc9bc333884eb181b06b41b8e5e488e8f7ccb27199fb3be7659`
  (the pipeline refuses to run if the downloaded file does not match).

## Folders
| Folder | Content | In git? |
|---|---|---|
| `raw/` | The original CSV, downloaded by `python -m attrition_analysis.pipeline` | No |
| `processed/` | Clean tables as CSV (input for SQL and Power BI) | Yes |
| `warehouse.duckdb` | DuckDB database rebuilt on every run | No |

## Processed tables
| Table | Rows | Grain |
|---|---|---|
| `employees` | 1,470 | one employee |
| `employee_scores` | 1,470 | one employee: out-of-fold attrition probability and risk decile (1 = riskiest 10%) |

## Cleaning applied (`attrition_analysis/transform.py`)
| Raw issue | What the code does |
|---|---|
| The file starts with a UTF-8 byte-order mark, which would corrupt the first header (`Age`) | Read with `utf-8-sig` |
| `EmployeeCount` (always 1), `Over18` (always Y), `StandardHours` (always 80) carry no information | Checked to be constant, then dropped |
| `DailyRate`, `HourlyRate`, `MonthlyRate` are unexplained and uncorrelated with `MonthlyIncome` (\|r\| < 0.04) | Kept in the table, never used in analysis |
| Satisfaction, involvement, work-life balance, education and performance are numeric codes | Labels added from the data dictionary (`1 Low` ... `4 Very High`, `1 Bad` ... `4 Best`, `1 Below College` ... `5 Doctor`) |
| `BusinessTravel` values like `Travel_Rarely` | Made readable (`Travel Rarely`) |
| Column names in CamelCase | Renamed to snake_case (`MonthlyIncome` to `monthly_income`) |
| No grouping columns | Added `attrited` (1/0), `annual_income`, `tenure_band`, `age_band`, `income_band`, `promotion_band`, `has_stock_options`, `min_engagement_score` |

`validate()` then checks: unique employee IDs, no missing values, every category in its allowed set, value
ranges (age 18-60, scores 1-4, job level 1-5), and time-line consistency (time in role, with the manager and
since the last promotion can't exceed time at the company, which can't exceed total working years).

Currency: the source does not state one, so income is shown as a plain number.
