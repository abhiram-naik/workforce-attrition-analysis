-- Q14. Who to talk to first: employees who are STILL HERE but in the top two risk deciles,
-- grouped by department and job role, with the share of them working overtime.
SELECT
    department,
    job_role,
    COUNT(*)                                                           AS active_high_risk_employees,
    ROUND(AVG(attrition_probability) * 100, 1)                         AS avg_predicted_risk_pct,
    ROUND(AVG(CASE WHEN overtime = 'Yes' THEN 1 ELSE 0 END) * 100, 1)  AS overtime_share_pct,
    SUM(annual_income)                                                 AS annual_payroll
FROM v_employee_risk
WHERE attrited = 0 AND risk_decile <= 2
GROUP BY department, job_role
ORDER BY active_high_risk_employees DESC, department, job_role;
