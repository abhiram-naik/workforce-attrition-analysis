# Interview notes: Workforce Attrition Analysis

Use these to explain the project in an interview. Numbers come from `reports/FINDINGS.md`.

## 30-second pitch
"I analysed 1,470 employees of a company where 16% had left. I built a Python pipeline that cleans
and validates the HR data, answered 15 business questions in SQL, tested 20 factors for statistical
significance, and trained a logistic regression to rank current employees by attrition risk, with
age, gender and marital status deliberately left out. The strongest signal is overtime: 30.5% of
people on overtime left against 10.4% without, and 53% of junior staff on overtime. Job role matters
far more than department, and attrition is concentrated in the first two years and the lowest pay
band. Two popular beliefs did not hold up: time since last promotion and performance rating show
no significant link. The model has a test AUC of 0.82 and puts 64% of leavers in the riskiest 20%.
I also checked how its scores fall across protected groups and found recall gaps I would fix before
use. Everything is tested, and CI re-runs the pipeline to prove the numbers are reproducible."

## Why this dataset?
- The best-known public HR attrition dataset, so interviewers often recognise it.
- Clear licence (ODbL 1.0 / DbCL 1.0, stated in IBM's repository), pinned to a commit and
  checksum-verified, so anyone gets the same numbers.
- Rich features: pay, role, tenure, overtime, travel, and five survey-style engagement scores.
- Honest caveats: it is fictional data from IBM, it is a single snapshot with no dates, and it has
  no reason for leaving. Say so if asked.

## Design decisions (and why)
| Decision | Why |
|---|---|
| Chi-square + Cramer's V for every factor | p-value says "is it chance?", Cramer's V says "how big?". With 1,470 rows you need both |
| Logistic regression, not a black box | Each coefficient is an odds ratio a HR manager can read. AUC 0.82 is in the usual range for this data |
| Age, gender, marital status excluded from the model | Protected characteristics should not decide who gets retention attention. They are still analysed descriptively |
| Fairness check on the scores | Leaving a column out does not make a model fair: other features act as proxies. I measured flagged rate and recall per group |
| Judge the model on AUC and lift, not accuracy | 84% stay, so "predict everyone stays" already scores 84% |
| Held-out test set + 5-fold CV | Test set gives an honest number; CV shows it is stable (± 0.03) |
| Out-of-fold scores for Power BI | Every employee's score comes from a model that never saw them, so the lift table is not inflated |
| Replacement cost as a 3-level sensitivity table | The data has no cost figures. One made-up number would look like a fact; three levels show it is an assumption |
| `UNPIVOT` view for engagement scores | One query compares all five scores instead of five copy-pasted queries |
| FINDINGS.md generated from results | The write-up cannot drift from the data; no hand-typed numbers |
| CI re-runs the pipeline and `git diff`s results | Proves reproducibility, catches accidental logic changes |

## Data cleaning I did (good to mention: shows attention to detail)
1. **Byte-order mark.** The CSV starts with an invisible UTF-8 BOM, so a naive read names the first
   column `﻿Age`. Reading with `utf-8-sig` fixes it.
2. **Constant columns.** `EmployeeCount`, `Over18` and `StandardHours` have one value on every row. I
   check they really are constant (so a future file that changes would fail loudly), then drop them.
3. **Columns that look useful but are not.** `DailyRate`, `HourlyRate` and `MonthlyRate` sound like
   pay but correlate with nothing, including `MonthlyIncome` (|r| < 0.04). I did not use them and
   documented why.
4. **Codes to labels.** Satisfaction 1-4, education 1-5 and so on get readable labels from the data
   dictionary, so charts and Power BI say "1 Low" instead of "1".
5. **Time-line checks.** Years in role, with the manager and since promotion must be <= years at the
   company, which must be <= total working years. All 1,470 rows pass.

## Findings to talk about
1. **Overtime**: 30.5% vs 10.4%; 28% of staff but 54% of leavers; 53% for job level 1 on overtime.
2. **Role over department**: Sales Representatives 39.8%, Lab Technicians 23.9%, Research Directors 2.5%.
3. **Early and low-paid**: 35% of people with 0-1 years left; 43% of leavers had 2 years or less;
   34% attrition under 2.5K a month.
4. **Myths**: promotion gap and performance rating are not significant. A *new manager* is a much
   bigger signal (32% in the first year with a manager).
5. **Confounding**: tenure, income, level and age move together. In the model, years at the company
   adds nothing once the others are in (odds ratio 1.00), so the raw tenure pattern is mostly those
   other factors.

## Likely questions
- **"Is overtime causing people to leave?"** I can't say. People on overtime might be in harder roles,
  or already disengaged. A real test: cap overtime for one group and compare attrition.
- **"Why not use age? It is predictive."** It is a protected characteristic. Even without it the model
  flags young people more, through proxies like income and level. That's why I added the fairness check.
- **"What would you do with more data?"** Dates (to compute real annual turnover and time-to-leave),
  exit-interview reasons, voluntary vs involuntary split, manager IDs (manager-level attrition), and
  pay relative to market.
- **"Why only 0.82 AUC?"** Leaving depends on things not in the data (offers from other companies,
  personal life). 0.82 is enough to rank: the top 10% leave at 68%, 4.2x the average.
- **"How would HR use this?"** As a list for stay interviews and manager check-ins, never for
  decisions about individuals (pay, promotion, firing).

## SQL techniques used
`UNPIVOT`, window functions for share of total and running totals (`SUM(SUM(x)) OVER (...)`), CTEs,
`FILTER (WHERE ...)` conditional aggregation, `MEDIAN`, `UNION ALL` to stack attributes, `CROSS JOIN`
with a `VALUES` list for the cost scenarios.
