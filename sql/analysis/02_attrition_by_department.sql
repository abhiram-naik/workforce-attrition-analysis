-- Q02. Attrition by department.
-- leaver_share_pct: of all leavers, the share in this group. Compare with headcount_share_pct:
-- a group whose leaver share is well above its headcount share loses people faster than average.
SELECT
    department,
    COUNT(*)                                                       AS employees,
    SUM(attrited)::INTEGER                                         AS leavers,
    ROUND(AVG(attrited) * 100, 2)                                  AS attrition_rate_pct,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2)             AS headcount_share_pct,
    ROUND(SUM(attrited) * 100.0 / SUM(SUM(attrited)) OVER (), 2)   AS leaver_share_pct,
    ROUND(AVG(monthly_income), 2)                                  AS avg_monthly_income
FROM employees
GROUP BY department
ORDER BY attrition_rate_pct DESC;
