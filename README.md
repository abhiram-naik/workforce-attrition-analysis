# Workforce Attrition Analysis

![CI](https://github.com/abhiram-naik/workforce-attrition-analysis/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-DuckDB-FFF000?logo=duckdb&logoColor=black)
![SciPy](https://img.shields.io/badge/SciPy-chi--square%20tests-8CAAE6?logo=scipy&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-logistic%20regression-F7931E?logo=scikitlearn&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-dashboard-F2C811?logo=powerbi&logoColor=black)

An end-to-end HR analytics project on **1,470 employees, 237 of whom left (16.1%)**. The questions:
**who leaves, which factors really matter (and which popular beliefs don't), and which current
employees should managers talk to first?**

**Headline:** **overtime** is the strongest single signal (30.5% attrition vs 10.4% without; 53% for
junior staff on overtime). **Job role** matters far more than department (Sales Representatives 39.8%,
Research Directors 2.5%), and attrition is concentrated in the **first two years** and the **lowest pay
band**. Two common beliefs do **not** hold up: time since last promotion and performance rating show no
significant link. A logistic regression that deliberately **excludes age, gender and marital status**
(test ROC AUC 0.821) puts **64% of leavers in the riskiest 20% of employees**, and a fairness check shows
where it still serves some groups worse than others.

> Stack: Python (pandas) for cleaning, **SQL (DuckDB)** for 15 business questions, **SciPy** chi-square
> tests for significance, **scikit-learn** for an interpretable model, matplotlib for charts, **Power BI**
> for the dashboard, pytest + GitHub Actions for tests and a reproducibility check.

---

## Key findings

All numbers are computed by the code in this repo. The full, auto-generated write-up is in
[`reports/FINDINGS.md`](reports/FINDINGS.md).

| # | Finding | Evidence |
|---|---|---|
| 1 | **16.1% attrition** (237 of 1,470). Leavers earned 4.8K a month on average vs 6.8K for stayers | `sql/analysis/01` |
| 2 | **Overtime: 30.5% vs 10.4%**. Overtime staff are 28% of employees but 54% of leavers; job level 1 on overtime: **53%** | `sql/analysis/04`, `11` |
| 3 | **Job role > department**: Sales Representatives 39.8%, Lab Technicians 23.9%, Managers 4.9%, Research Directors 2.5% | `sql/analysis/02`, `03` |
| 4 | **35% of employees with 0-1 years** at the company left; 43% of all leavers had 2 years or less | `sql/analysis/05` |
| 5 | Income under 2.5K a month: **34.4%**; no stock options: 24.4% vs 9.9%; frequent travel: 24.9% vs 8.0% | `sql/analysis/07`, `09`, `10` |
| 6 | Engagement: low job involvement **33.7%** vs 9.0%; bad work-life balance 31.2% vs 14.2% | `sql/analysis/08` |
| 7 | **Myths:** promotion gap (p = 0.040) and performance rating (p = 0.91) are not significant at 1%; gender isn't either. A *new manager* is a much bigger signal (32.3%) | `factor_significance`, `sql/analysis/12` |
| 8 | Model: **test ROC AUC 0.821**; riskiest 10% leave at 68% (4.2x average); **143 current employees** are in the riskiest 20% | `sql/analysis/13`, `14`, `model.py` |

**Recommendations (hypotheses to test, not proven causes):** cap and monitor overtime for job level 1,
starting with Sales Representatives and Lab Technicians; strengthen the first two years (check-ins at 6
and 12 months); review pay and stock-option eligibility for the lowest band; support people through
manager changes; use the risk ranking for stay interviews, never for decisions about individuals.

## Charts

| | |
|---|---|
| ![Job role](reports/figures/01_attrition_by_job_role.png) | ![Overtime x level](reports/figures/02_overtime_by_job_level.png) |
| ![Tenure](reports/figures/03_attrition_by_tenure.png) | ![Engagement](reports/figures/04_engagement_scores.png) |
| ![Factor strength](reports/figures/05_factor_strength.png) | ![Odds ratios](reports/figures/06_model_odds_ratios.png) |
| ![Gains](reports/figures/07_model_gains.png) | ![Retention targets](reports/figures/08_retention_targets.png) |

## Power BI dashboard

Three pages, built on the pipeline's output files: [`powerbi/WorkforceAttrition.pbix`](powerbi/WorkforceAttrition.pbix).
The Overview page has department, job level and gender filters that slice every chart.

**Overview: who leaves?**
![Power BI overview](powerbi/screenshots/01_overview.png)

**Drivers: what goes with leaving?**
![Power BI drivers](powerbi/screenshots/02_drivers.png)

**Risk and retention: who to talk to first**
![Power BI risk and retention](powerbi/screenshots/03_risk_and_retention.png)

[`powerbi/DASHBOARD_SPEC.md`](powerbi/DASHBOARD_SPEC.md) has the data model, every visual and a check
table showing the dashboard numbers match the Python results; [`powerbi/measures.dax`](powerbi/measures.dax)
has the DAX measures.

## Statistics: which factors really matter?

Every factor gets a **chi-square test** (could the difference be chance?) and **Cramer's V** (how big is
it?). With 1,470 employees both are needed: a small p-value alone doesn't mean a big effect.
15 of 20 factors are significant at 1%; years since last promotion, relationship satisfaction, education
level, gender and performance rating are not. See `reports/tables/factor_significance.csv`.

## The attrition model

A **logistic regression** on 24 readable features (overtime, travel, job role, income, tenure,
engagement scores, stock options, ...). Every coefficient becomes an odds ratio a manager can read
("overtime goes with 5.5x the odds of leaving, other things equal").

| Metric (held-out 20% test set, 294 employees) | Value |
|---|---|
| ROC AUC | **0.821** (5-fold CV on training data: 0.843 ± 0.028) |
| Accuracy | 88.8% vs 84.0% for "predict everyone stays" |
| Precision / recall at 0.5 | 75.0% / 44.7% |
| Leavers found in the riskiest 20% (test set) | 66.0% |

**Responsible use.** Age, gender and marital status are **not** model inputs: protected characteristics
should not decide who gets retention attention. Leaving a column out doesn't make a model fair, though,
because other features act as proxies, so `model_fairness_check.csv` reports, for each group, the share
flagged as high risk and the share of real leavers the flag catches. The model catches 70% of female
leavers vs 60% of male leavers, and only 44% of leavers aged 46-60: gaps to fix before any real use.
Scores for every employee are **out-of-fold** (5-fold cross-validation), so nobody is scored by a model
that trained on them.

## How it works

```
emp_attrition.csv  (IBM sample, ODbL/DbCL, pinned commit, checksum-verified)
          │  extract.py     download + verify SHA-256, strip the byte-order mark
          ▼
     transform.py           drop constant columns, decode 1-4 codes to labels, bands,
          │                 range and time-line checks
          ▼
  stats.py + model.py       chi-square + Cramer's V for 20 factors; logistic regression:
          │                 test metrics, odds ratios, out-of-fold risk scores, fairness check
          ▼
     load.py ──► data/processed/*.csv   (employees + employee_scores, used by Power BI)
          │  └─► DuckDB warehouse + views (sql/views.sql)
          ▼
     queries.py             runs the 15 business-question SQL files in sql/analysis/
          │                 → reports/tables/*.csv
          ▼
  charts.py + report.py     → reports/figures/*.png and reports/FINDINGS.md
```

`FINDINGS.md` is generated from the results, so the write-up can never drift from the numbers.
CI re-runs the whole pipeline from the original source and fails if any table or finding changes.

### SQL techniques used
`UNPIVOT` (five engagement scores into long format), window functions (`SUM(SUM(x)) OVER ()` for share of
total, running totals for cumulative share and gains), CTEs, `FILTER (WHERE ...)` conditional aggregation,
`MEDIAN`, `UNION ALL` to stack attributes, and `CROSS JOIN` with a `VALUES` list for cost scenarios.

## Project structure

```
attrition_analysis/     Python package: extract, transform, stats, model, load, queries, charts, report, pipeline
sql/views.sql           v_engagement (unpivoted scores), v_employee_risk (employees + scores)
sql/analysis/01..15     one file per business question, each with a header comment
data/processed/         clean employee table and model scores (CSV)
reports/                FINDINGS.md, figures/, tables/
notebooks/              analysis_walkthrough.ipynb (executed, with outputs)
powerbi/                WorkforceAttrition.pbix, dashboard spec, DAX measures, screenshots
tests/                  50 tests: cleaning, validation, stats, SQL on a hand-made fixture, model, real-data checks
```

## Run it

```bash
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m attrition_analysis.pipeline                 # downloads the source once (~230 KB)
pytest
```

Offline? `python -m attrition_analysis.pipeline --from-processed` uses the committed CSV.

## Data

**IBM HR Analytics Employee Attrition & Performance** sample, from
[IBM/employee-attrition-aif360](https://github.com/IBM/employee-attrition-aif360), pinned to a commit and
checksum-verified. It describes a fictional company created by IBM data scientists, so the data is realistic
but synthetic. Details and cleaning steps: [`data/README.md`](data/README.md).

**Caveats:** one snapshot with no dates (so no annual turnover rate or time-to-leave analysis); no reason
for leaving; long-tenure employees are survivors; the source states no currency; every finding is an
association, not a cause.

## License
Code: MIT. Data: IBM HR Analytics Employee Attrition & Performance, Open Database License (ODbL 1.0) /
Database Contents License (DbCL 1.0); the processed tables in `data/processed/` are offered under ODbL 1.0.
