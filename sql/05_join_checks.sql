-- Prove which joins keep the total loan value correct.
-- Each part joins loans to another table, then adds up loan_value.

CREATE OR REPLACE TABLE join_checks AS

WITH repaid_per_loan AS (
    -- The safe method: reduce repayments to one row per loan BEFORE joining
    SELECT loan_id, SUM(repaid_amount) AS total_repaid
    FROM repayments
    GROUP BY loan_id
),

results AS (
    SELECT 1 AS step, 'loans on its own (the correct answer)' AS join_used,
        COUNT(*) AS row_count, SUM(loan_value) AS total_loan_value
    FROM loans

    UNION ALL
    SELECT 2, 'loans + customers', COUNT(*), SUM(l.loan_value)
    FROM loans AS l
    JOIN customers AS c ON c.customer_id = l.customer_id

    UNION ALL
    SELECT 3, 'loans + applications', COUNT(*), SUM(l.loan_value)
    FROM loans AS l
    JOIN applications AS a ON a.application_id = l.application_id

    UNION ALL
    SELECT 4, 'loans + repayments added up per loan', COUNT(*), SUM(l.loan_value)
    FROM loans AS l
    LEFT JOIN repaid_per_loan AS r ON r.loan_id = l.loan_id

    UNION ALL
    SELECT 5, 'WRONG ON PURPOSE: loans + raw repayments', COUNT(*), SUM(l.loan_value)
    FROM loans AS l
    JOIN repayments AS r ON r.loan_id = l.loan_id
)

SELECT
    *,
    ROUND(total_loan_value / FIRST_VALUE(total_loan_value) OVER (ORDER BY step), 2) AS times_correct
FROM results
ORDER BY step;
