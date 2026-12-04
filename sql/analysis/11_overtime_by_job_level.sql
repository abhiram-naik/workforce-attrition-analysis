-- Q11. Overtime x job level. Is overtime a problem everywhere, or mainly for junior staff?
SELECT
    job_level,
    overtime,
    COUNT(*)                         AS employees,
    SUM(attrited)::INTEGER           AS leavers,
    ROUND(AVG(attrited) * 100, 2)    AS attrition_rate_pct,
    ROUND(AVG(monthly_income), 2)    AS avg_monthly_income
FROM employees
GROUP BY job_level, overtime
ORDER BY job_level, overtime;
