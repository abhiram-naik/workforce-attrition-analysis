-- Q05. Attrition by years at the company. Cumulative leaver share shows how front-loaded attrition is.
-- Caveat: this is a snapshot, not a cohort study, so long-tenure groups are survivors by definition.
SELECT
    tenure_band,
    COUNT(*)                                                                  AS employees,
    SUM(attrited)::INTEGER                                                    AS leavers,
    ROUND(AVG(attrited) * 100, 2)                                             AS attrition_rate_pct,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2)                        AS headcount_share_pct,
    ROUND(SUM(attrited) * 100.0 / SUM(SUM(attrited)) OVER (), 2)              AS leaver_share_pct,
    ROUND(SUM(SUM(attrited)) OVER (ORDER BY tenure_band) * 100.0
          / SUM(SUM(attrited)) OVER (), 2)                                    AS cumulative_leaver_share_pct
FROM employees
GROUP BY tenure_band
ORDER BY tenure_band;
