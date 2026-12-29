-- Cohorts: loans grouped by the month they were issued, compared at the same age.
-- Age = days since issue. Loans are due at age 30, so age 60 is 30 days past due.

-- Each loan at each age. Also used by the Power BI export.
CREATE OR REPLACE VIEW loan_state_at_age AS

WITH ages AS (
    SELECT UNNEST([30, 60, 90, 120, 150]) AS age_days
),

loan_ages AS (
    -- One row per loan per age, with the calendar date it reached that age
    SELECT
        l.loan_id,
        DATE_TRUNC('month', l.issued_at)::DATE AS cohort_month,
        CASE WHEN l.product_category = 'retail' THEN 'retail' ELSE 'not retail' END AS segment,
        l.loan_value,
        a.age_days,
        l.issued_at::DATE + a.age_days AS date_at_age
    FROM loans AS l
    CROSS JOIN ages AS a
)

-- Repayments up to that age. GROUP BY brings it back to one row per loan per age.
SELECT
    g.loan_id,
    g.cohort_month,
    g.segment,
    g.loan_value,
    g.age_days,
    g.date_at_age,
    COALESCE(SUM(r.repaid_amount), 0)          AS repaid_amount,
    COALESCE(BOOL_OR(r.is_final_payment), FALSE) AS is_closed
FROM loan_ages AS g
LEFT JOIN repayments AS r
    ON r.loan_id = g.loan_id
   AND r.paid_at::DATE <= g.date_at_age
GROUP BY ALL;


CREATE OR REPLACE TABLE cohorts AS

WITH last_day AS (
    SELECT MAX(paid_at)::DATE AS last_date FROM repayments
),

cohort_sums AS (
    SELECT
        cohort_month,
        CASE WHEN GROUPING(segment) = 1 THEN 'all loans' ELSE segment END AS segment,
        age_days,
        COUNT(*)                                                 AS loans,
        SUM(loan_value)                                          AS value_issued,
        COUNT(*) FILTER (WHERE NOT is_closed)                    AS open_loans,
        SUM(CASE WHEN is_closed THEN 0 ELSE loan_value END)      AS open_value_high,
        SUM(CASE WHEN is_closed THEN 0
                 ELSE GREATEST(0, loan_value - repaid_amount) END) AS open_value_low,
        -- A cohort can be judged only when its NEWEST loan has reached this age
        MAX(date_at_age) <= (SELECT last_date FROM last_day)     AS is_old_enough
    FROM loan_state_at_age
    GROUP BY GROUPING SETS (
        (cohort_month, age_days),
        (cohort_month, age_days, segment)
    )
)

SELECT
    cohort_month,
    segment,
    age_days,
    loans,
    loans < 30 AS is_small_group,
    value_issued,
    is_old_enough,
    -- Left empty when too recent, so an unfinished figure cannot be quoted by mistake
    CASE WHEN is_old_enough THEN open_loans END                     AS open_loans,
    CASE WHEN is_old_enough THEN open_loans / loans END             AS open_share,
    CASE WHEN is_old_enough THEN open_value_low / value_issued END  AS open_value_share_low,
    CASE WHEN is_old_enough THEN open_value_high / value_issued END AS open_value_share_high
FROM cohort_sums;
