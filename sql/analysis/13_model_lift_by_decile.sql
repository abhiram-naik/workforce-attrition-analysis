-- Q13. Does the attrition model rank employees well? Actual attrition by predicted-risk decile
-- (decile 1 = highest predicted risk). Scores are out-of-fold: no employee is scored by a model
-- that saw that employee during training.
SELECT
    risk_decile,
    COUNT(*)                                                               AS employees,
    ROUND(MIN(attrition_probability), 4)                                   AS min_probability,
    ROUND(MAX(attrition_probability), 4)                                   AS max_probability,
    SUM(attrited)::INTEGER                                                 AS actual_leavers,
    ROUND(AVG(attrited) * 100, 2)                                          AS actual_attrition_rate_pct,
    ROUND(AVG(attrited) / (SELECT AVG(attrited) FROM v_employee_risk), 2)  AS lift,
    ROUND(SUM(SUM(attrited)::INTEGER) OVER (ORDER BY risk_decile) * 100.0
          / SUM(SUM(attrited)::INTEGER) OVER (), 2)                        AS cumulative_leaver_capture_pct
FROM v_employee_risk
GROUP BY risk_decile
ORDER BY risk_decile;
