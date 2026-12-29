-- Star schema for Power BI. run.py saves each dim_ and fact_ view as a CSV file.
-- Facts hold things to count or add up. Dimensions hold things to filter or group by.
-- Yes/no columns are 1 or 0, so Power BI can add them up.

-- DIMENSIONS

CREATE OR REPLACE VIEW dim_date AS
SELECT
    d::DATE                       AS date,
    DATE_TRUNC('month', d)::DATE  AS month_start
FROM GENERATE_SERIES(DATE '2018-09-01', DATE '2019-07-31', INTERVAL 1 DAY) AS s (d);

CREATE OR REPLACE VIEW dim_snapshot_date AS
SELECT as_of_date, period
FROM snapshot_dates;

CREATE OR REPLACE VIEW dim_customer AS
SELECT
    c.customer_id,
    CASE
        WHEN COUNT(l.loan_id) = 0 THEN 'never approved'
        WHEN COUNT(l.loan_id) = 1 THEN 'one loan'
        ELSE 'repeat borrower'
    END AS customer_type
FROM customers AS c
LEFT JOIN loans AS l ON l.customer_id = c.customer_id
GROUP BY c.customer_id;

CREATE OR REPLACE VIEW dim_product AS
SELECT DISTINCT product_category, segment
FROM application_facts;

CREATE OR REPLACE VIEW dim_loan AS
SELECT loan_id, loan_size, investor, borrower_type
FROM loan_facts;

CREATE OR REPLACE VIEW dim_dpd_group AS
SELECT *
FROM (VALUES
    ('0 current', 1), ('1-7', 2), ('8-30', 3), ('31-60', 4), ('61-90', 5), ('over 90', 6)
) AS t (dpd_group, dpd_sort);


-- FACTS

-- One row per application. Loan columns are empty if it was rejected.
CREATE OR REPLACE VIEW fact_applications AS
SELECT
    a.application_id,
    a.customer_id,
    a.product_category,
    a.applied_at::DATE                               AS applied_date,
    a.loan_id,
    a.is_accepted::INTEGER                           AS is_loan,
    l.loan_value,
    (o.outcome = 'closed on time')::INTEGER          AS is_on_time,
    o.outcome,
    o.days_past_due                                  AS final_days_late
FROM applications AS a
LEFT JOIN loans AS l         ON l.loan_id = a.loan_id
LEFT JOIN loan_outcomes AS o ON o.loan_id = a.loan_id;

-- One row per OPEN loan per snapshot date. Used for PAR, collections and provisions.
CREATE OR REPLACE VIEW fact_loan_snapshots AS
SELECT
    s.as_of_date,
    s.loan_id,
    l.customer_id,
    s.product_category,
    s.dpd_group,
    s.days_past_due,
    s.loan_value,
    s.repaid_amount,
    s.outstanding_low,
    s.outstanding_high,
    c.last_paid_date,
    COALESCE(c.suggested_action, 'Not overdue') AS suggested_action,
    c.priority
FROM loan_snapshots AS s
JOIN loans AS l ON l.loan_id = s.loan_id
LEFT JOIN collections AS c
    ON c.loan_id = s.loan_id
   AND c.as_of_date = s.as_of_date
WHERE s.is_open;

-- One row per loan per age. Used for cohorts.
CREATE OR REPLACE VIEW fact_loan_ages AS
SELECT
    g.loan_id,
    g.cohort_month,
    g.age_days,
    l.product_category,
    g.loan_value,
    (NOT g.is_closed)::INTEGER                                                       AS is_open,
    CASE WHEN g.is_closed THEN 0 ELSE GREATEST(0, g.loan_value - g.repaid_amount) END AS unpaid_low,
    CASE WHEN g.is_closed THEN 0 ELSE g.loan_value END                               AS unpaid_high,
    c.is_old_enough::INTEGER                                                         AS is_old_enough
FROM loan_state_at_age AS g
JOIN loans AS l ON l.loan_id = g.loan_id
JOIN cohorts AS c
    ON c.cohort_month = g.cohort_month
   AND c.age_days = g.age_days
   AND c.segment = 'all loans';
