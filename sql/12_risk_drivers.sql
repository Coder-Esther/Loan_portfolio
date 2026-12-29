-- Late payment by product, loan size, investor and new or repeat borrower.
-- Each rate has a 95% confidence interval: the range that plausibly holds the true rate.
--
-- Loans from one customer tend to behave alike, so 90 loans from one person tell us
-- less than 90 loans from 90 people. We therefore calculate how many independent
-- loans the group is really worth (effective_loans) and use that for the interval.

-- One row per loan with its groups. Also used by the Power BI export.
CREATE OR REPLACE VIEW loan_facts AS
SELECT
    o.loan_id,
    l.customer_id,
    o.segment,
    o.product_category                    AS product,
    l.investor_id                         AS investor,
    CASE
        WHEN l.loan_value <= 1000   THEN '1. up to 1,000'
        WHEN l.loan_value <= 5000   THEN '2. 1,001 to 5,000'
        WHEN l.loan_value <= 20000  THEN '3. 5,001 to 20,000'
        WHEN l.loan_value <= 100000 THEN '4. 20,001 to 100,000'
        ELSE '5. over 100,000'
    END                                   AS loan_size,
    CASE WHEN l.customer_loan_number = 1 THEN 'new' ELSE 'repeat' END AS borrower_type,
    (o.days_past_due >= 1)::INTEGER       AS is_late,
    (o.days_past_due > 30)::INTEGER       AS is_over_30
FROM loan_outcomes AS o
JOIN loans AS l ON l.loan_id = o.loan_id;


CREATE OR REPLACE TABLE risk_drivers AS

WITH
-- Show every comparison twice: for all loans, and without retail
populations AS (
    SELECT 'all loans' AS population, * FROM loan_facts
    UNION ALL
    SELECT 'not retail', * FROM loan_facts WHERE segment = 'not retail'
),

-- One row per loan per driver, so a single query can handle every driver
by_driver AS (
    SELECT population, 'segment' AS driver, segment AS group_name, customer_id, is_late, is_over_30 FROM populations
    UNION ALL
    SELECT population, 'product', product, customer_id, is_late, is_over_30 FROM populations
    UNION ALL
    SELECT population, 'loan size', loan_size, customer_id, is_late, is_over_30 FROM populations
    UNION ALL
    SELECT population, 'investor', investor, customer_id, is_late, is_over_30 FROM populations
    UNION ALL
    SELECT population, 'borrower type', borrower_type, customer_id, is_late, is_over_30 FROM populations
),

by_outcome AS (
    SELECT * EXCLUDE (is_late, is_over_30), 'late' AS outcome, is_late AS happened FROM by_driver
    UNION ALL
    SELECT * EXCLUDE (is_late, is_over_30), 'over 30 days late', is_over_30 FROM by_driver
),

per_customer AS (
    SELECT
        population, driver, group_name, outcome, customer_id,
        COUNT(*)       AS loans,
        SUM(happened)  AS late_loans
    FROM by_outcome
    GROUP BY ALL
),

with_rate AS (
    -- Window functions put the group's rate beside each customer
    SELECT
        *,
        SUM(late_loans) OVER g / SUM(loans) OVER g AS group_rate
    FROM per_customer
    WINDOW g AS (PARTITION BY population, driver, group_name, outcome)
),

per_group AS (
    SELECT
        population, driver, group_name, outcome,
        SUM(loans)::INTEGER       AS loans,
        COUNT(*)                  AS borrowers,
        MAX(loans)                AS most_loans_one_borrower,
        SUM(late_loans)::INTEGER  AS late_loans,
        ANY_VALUE(group_rate)     AS late_rate,
        -- How far each customer is from what the group's rate would predict
        SUM(POWER(late_loans - loans * group_rate, 2)) / POWER(SUM(loans), 2) AS clustered_variance
    FROM with_rate
    GROUP BY population, driver, group_name, outcome
),

with_effective_size AS (
    SELECT
        *,
        -- p * (1 - p) / n is the variance if every loan were independent.
        -- LEAST: never claim more certainty than the real number of loans gives.
        LEAST(
            loans,
            COALESCE(late_rate * (1 - late_rate) / NULLIF(clustered_variance, 0), loans)
        ) AS effective_loans
    FROM per_group
)

-- Wilson 95% interval. Unlike rate +/- 1.96 x error, it never goes below 0% or above 100%.
SELECT
    population,
    driver,
    group_name,
    outcome,
    loans,
    borrowers,
    most_loans_one_borrower,
    late_loans,
    late_rate,
    effective_loans,
    (late_rate + 1.96 * 1.96 / (2 * effective_loans)
        - 1.96 * SQRT(late_rate * (1 - late_rate) / effective_loans
                      + 1.96 * 1.96 / (4 * effective_loans * effective_loans)))
        / (1 + 1.96 * 1.96 / effective_loans) AS ci_low,
    (late_rate + 1.96 * 1.96 / (2 * effective_loans)
        + 1.96 * SQRT(late_rate * (1 - late_rate) / effective_loans
                      + 1.96 * 1.96 / (4 * effective_loans * effective_loans)))
        / (1 + 1.96 * 1.96 / effective_loans) AS ci_high,
    loans < 30 OR borrowers < 30 AS is_small_group
FROM with_effective_size;
