-- Q15. What did this attrition cost? The data has no cost figures, so replacement cost is an
-- ASSUMPTION: a share of each leaver's annual pay (hiring, onboarding, lost productivity).
-- The table shows three common planning levels side by side instead of one made-up number.
WITH shares(replacement_cost_share) AS (VALUES (0.25), (0.50), (1.00))
SELECT
    d.department,
    s.replacement_cost_share,
    COUNT(*)                                                   AS leavers,
    SUM(d.annual_income)                                       AS leaver_annual_payroll,
    ROUND(SUM(d.annual_income) * s.replacement_cost_share, 0)  AS estimated_replacement_cost
FROM employees d CROSS JOIN shares s
WHERE d.attrited = 1
GROUP BY d.department, s.replacement_cost_share
ORDER BY s.replacement_cost_share, estimated_replacement_cost DESC;
