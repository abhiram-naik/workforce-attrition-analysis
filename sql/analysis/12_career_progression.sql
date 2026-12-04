-- Q12. Career progression: attrition by years since the last promotion, and by years with the
-- current manager. Tests the common belief that "people leave when they are not promoted".
WITH long AS (
    SELECT 'years_since_last_promotion' AS measure, promotion_band AS band, attrited FROM employees
    UNION ALL
    SELECT 'years_with_curr_manager',
           CASE WHEN years_with_curr_manager = 0 THEN '1. New manager (0 years)'
                WHEN years_with_curr_manager <= 2 THEN '2. 1-2 years'
                WHEN years_with_curr_manager <= 6 THEN '3. 3-6 years'
                ELSE '4. 7+ years' END,
           attrited
    FROM employees
)
SELECT
    measure,
    band,
    COUNT(*)                         AS employees,
    SUM(attrited)::INTEGER           AS leavers,
    ROUND(AVG(attrited) * 100, 2)    AS attrition_rate_pct
FROM long
GROUP BY measure, band
ORDER BY measure, band;
