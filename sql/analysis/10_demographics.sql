-- Q10. Attrition by demographic and background attributes, in one long table
-- (attribute, value). Descriptive only: gender and marital status are NOT model inputs.
WITH long AS (
    SELECT 'gender' AS attribute, gender AS value, attrited FROM employees
    UNION ALL SELECT 'marital_status', marital_status, attrited FROM employees
    UNION ALL SELECT 'education', education, attrited FROM employees
    UNION ALL SELECT 'education_field', education_field, attrited FROM employees
    UNION ALL SELECT 'stock_options', has_stock_options, attrited FROM employees
    UNION ALL SELECT 'performance', performance, attrited FROM employees
)
SELECT
    attribute,
    value,
    COUNT(*)                         AS employees,
    SUM(attrited)::INTEGER           AS leavers,
    ROUND(AVG(attrited) * 100, 2)    AS attrition_rate_pct
FROM long
GROUP BY attribute, value
ORDER BY attribute, value;
