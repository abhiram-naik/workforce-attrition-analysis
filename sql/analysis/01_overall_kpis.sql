-- Q01. Headline numbers: headcount, leavers, attrition rate, and how leavers differ from stayers.
SELECT
    COUNT(*)                                                         AS employees,
    SUM(attrited)::INTEGER                                           AS leavers,
    ROUND(AVG(attrited) * 100, 2)                                    AS attrition_rate_pct,
    ROUND(AVG(monthly_income), 2)                                    AS avg_monthly_income,
    ROUND(AVG(monthly_income) FILTER (WHERE attrited = 1), 2)        AS avg_monthly_income_leavers,
    ROUND(AVG(monthly_income) FILTER (WHERE attrited = 0), 2)        AS avg_monthly_income_stayers,
    MEDIAN(years_at_company) FILTER (WHERE attrited = 1)             AS median_tenure_leavers,
    MEDIAN(years_at_company) FILTER (WHERE attrited = 0)             AS median_tenure_stayers,
    MEDIAN(age) FILTER (WHERE attrited = 1)                          AS median_age_leavers,
    MEDIAN(age) FILTER (WHERE attrited = 0)                          AS median_age_stayers,
    ROUND(AVG(CASE WHEN overtime = 'Yes' THEN 1 ELSE 0 END) * 100, 2) AS overtime_share_pct,
    SUM(annual_income) FILTER (WHERE attrited = 1)                   AS annual_payroll_of_leavers
FROM employees;
