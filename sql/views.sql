-- v_engagement: one row per (employee, engagement score), i.e. the five 1-4 survey-style
-- scores unpivoted to long format, so they can be compared side by side.
CREATE OR REPLACE VIEW v_engagement AS
SELECT employee_id, attrited, score_name, score
FROM (
    UNPIVOT (SELECT employee_id, attrited, environment_satisfaction, job_satisfaction,
                    relationship_satisfaction, work_life_balance, job_involvement FROM employees)
    ON environment_satisfaction, job_satisfaction, relationship_satisfaction, work_life_balance, job_involvement
    INTO NAME score_name VALUE score
);

-- v_employee_risk: employees joined to their out-of-fold attrition score from the model.
CREATE OR REPLACE VIEW v_employee_risk AS
SELECT e.*, s.attrition_probability, s.risk_decile
FROM employees e
JOIN employee_scores s USING (employee_id);
