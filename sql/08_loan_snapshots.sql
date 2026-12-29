-- The state of every loan on each snapshot date, using only what was known by then.
-- This is the one place where open, closed, DPD and outstanding are calculated.
-- The rules are in docs/definitions.md.

CREATE OR REPLACE TABLE loan_snapshots AS

WITH loans_issued AS (
    -- One row per loan per date, only if the loan had been issued by that date
    SELECT
        d.as_of_date,
        l.loan_id,
        l.product_category,
        CASE WHEN l.product_category = 'retail' THEN 'retail' ELSE 'not retail' END AS segment,
        l.loan_value,
        l.due_at::DATE AS due_date
    FROM snapshot_dates AS d
    JOIN loans AS l ON l.issued_at::DATE <= d.as_of_date
),

repaid_so_far AS (
    -- Repayments added up to one row per loan per date, so the next join is safe
    SELECT
        d.as_of_date,
        r.loan_id,
        SUM(r.repaid_amount)                                    AS repaid_amount,
        MIN(r.paid_at::DATE) FILTER (WHERE r.is_final_payment)  AS closed_date
    FROM snapshot_dates AS d
    JOIN repayments AS r ON r.paid_at::DATE <= d.as_of_date
    GROUP BY d.as_of_date, r.loan_id
),

days_counted AS (
    SELECT
        i.*,
        COALESCE(p.repaid_amount, 0) AS repaid_amount,
        p.closed_date,
        p.closed_date IS NULL        AS is_open,
        -- Closed loans stop counting on the day they closed. Open loans count to the as-of date.
        GREATEST(0, COALESCE(p.closed_date, i.as_of_date) - i.due_date) AS days_past_due
    FROM loans_issued AS i
    LEFT JOIN repaid_so_far AS p
        ON p.loan_id = i.loan_id
       AND p.as_of_date = i.as_of_date
)

SELECT
    *,
    CASE
        WHEN days_past_due = 0   THEN '0 current'
        WHEN days_past_due <= 7  THEN '1-7'
        WHEN days_past_due <= 30 THEN '8-30'
        WHEN days_past_due <= 60 THEN '31-60'
        WHEN days_past_due <= 90 THEN '61-90'
        ELSE 'over 90'
    END AS dpd_group,
    CASE WHEN is_open THEN loan_value ELSE 0 END                               AS outstanding_high,
    CASE WHEN is_open THEN GREATEST(0, loan_value - repaid_amount) ELSE 0 END  AS outstanding_low
FROM days_counted;
