-- Portfolio overview: applications, approvals, loans issued, size and repeat borrowing.

-- One row per application, with its loan details if it became a loan.
-- Each application has at most one loan, so this join cannot multiply rows.
CREATE OR REPLACE VIEW application_facts AS
SELECT
    a.application_id,
    a.customer_id,
    DATE_TRUNC('month', a.applied_at)::DATE AS month,
    a.product_category,
    CASE WHEN a.product_category = 'retail' THEN 'retail' ELSE 'not retail' END AS segment,
    a.is_accepted,
    l.loan_value,             -- empty if rejected
    l.customer_loan_number    -- empty if rejected
FROM applications AS a
LEFT JOIN loans AS l ON l.application_id = a.application_id;


-- GROUPING SETS runs the same measures for several groupings in one query.
-- () means everything together. GROUPING(x) = 0 means "this row is split by x".
CREATE OR REPLACE TABLE overview AS
WITH measures AS (
    SELECT
        CASE
            WHEN GROUPING(month) = 0 AND GROUPING(segment) = 0 THEN 'month and segment'
            WHEN GROUPING(month) = 0            THEN 'month'
            WHEN GROUPING(product_category) = 0 THEN 'product'
            WHEN GROUPING(segment) = 0          THEN 'segment'
            ELSE 'total'
        END AS split_by,
        month,
        product_category,
        segment,

        COUNT(*)                                                   AS applications,
        COUNT(loan_value)                                          AS loans,
        COUNT(DISTINCT customer_id)                                AS applicants,
        COUNT(DISTINCT customer_id) FILTER (WHERE is_accepted)     AS borrowers,
        SUM(loan_value)                                            AS value_issued,
        AVG(loan_value)                                            AS average_loan,
        MEDIAN(loan_value)                                         AS median_loan,
        MAX(loan_value)                                            AS largest_loan,
        COUNT(*) FILTER (WHERE customer_loan_number > 1)           AS repeat_loans
    FROM application_facts
    GROUP BY GROUPING SETS (
        (),
        (month),
        (product_category),
        (segment),
        (month, segment)
    )
)
SELECT
    *,
    loans / applications              AS approval_rate,
    borrowers / applicants            AS applicant_approval_rate,
    repeat_loans / NULLIF(loans, 0)   AS repeat_loan_share
FROM measures;


-- How many loans did each borrower take?
CREATE OR REPLACE TABLE borrower_summary AS
WITH per_borrower AS (
    SELECT customer_id, COUNT(*) AS loans, SUM(loan_value) AS value_issued
    FROM loans
    GROUP BY customer_id
)
SELECT
    COUNT(*)                            AS borrowers,
    COUNT(*) FILTER (WHERE loans > 1)   AS repeat_borrowers,
    MEDIAN(loans)                       AS median_loans,
    MAX(loans)                          AS most_loans
FROM per_borrower;
