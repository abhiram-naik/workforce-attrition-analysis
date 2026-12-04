-- Q08. Attrition at each level (1-4) of the five survey-style scores. The gap between level 1
-- and level 4 shows which kind of unhappiness is most associated with leaving.
SELECT
    score_name,
    score,
    COUNT(*)                                     AS employees,
    SUM(attrited)::INTEGER                       AS leavers,
    ROUND(AVG(attrited) * 100, 2)                AS attrition_rate_pct
FROM v_engagement
GROUP BY score_name, score
ORDER BY score_name, score;
