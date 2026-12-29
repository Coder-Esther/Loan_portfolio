-- Collections list: every overdue open loan on each snapshot date, ranked, with a suggested action.
-- The actions and the two limits (50,000 and 30 days) are our suggestions, not the lender's policy.

CREATE OR REPLACE TABLE collections AS

WITH last_payment AS (
    -- The latest repayment known on each date, one row per loan per date
    SELECT s.as_of_date, s.loan_id, MAX(r.paid_at)::DATE AS last_paid_date
    FROM loan_snapshots AS s
    JOIN repayments AS r
        ON r.loan_id = s.loan_id
       AND r.paid_at::DATE <= s.as_of_date
    GROUP BY s.as_of_date, s.loan_id
),

overdue AS (
    SELECT
        s.as_of_date,
        s.loan_id,
        l.customer_id,
        s.product_category,
        s.segment,
        s.loan_value,
        s.repaid_amount,
        s.due_date,
        s.days_past_due,
        s.dpd_group,
        s.outstanding_low,
        s.outstanding_high,
        p.last_paid_date,
        s.as_of_date - p.last_paid_date AS days_since_payment
    FROM loan_snapshots AS s
    JOIN loans AS l ON l.loan_id = s.loan_id
    LEFT JOIN last_payment AS p
        ON p.loan_id = s.loan_id
       AND p.as_of_date = s.as_of_date
    WHERE s.is_open
      AND s.days_past_due >= 1
),

with_action AS (
    -- CASE stops at the first match, so the order of these lines matters
    SELECT
        *,
        CASE
            WHEN outstanding_low = 0       THEN '1. Check records before contact'
            WHEN days_past_due <= 7        THEN '2. Send a reminder'
            WHEN days_past_due <= 30       THEN '3. Call the customer'
            WHEN days_since_payment <= 30  THEN '4. Still paying: agree a plan'
            WHEN outstanding_low >= 50000  THEN '5. Assign to a senior collector'
            WHEN days_past_due <= 90       THEN '6. Call and offer a plan'
            ELSE '7. Final low-cost contact, then review for write-off'
        END AS suggested_action
    FROM overdue
)

SELECT
    *,
    -- Largest amount first. If amounts are equal, the most days late first.
    ROW_NUMBER() OVER (
        PARTITION BY as_of_date
        ORDER BY outstanding_low DESC, days_past_due DESC, loan_id
    ) AS priority,
    COUNT(*) OVER (PARTITION BY as_of_date, customer_id) AS customer_overdue_loans,
    -- Running total: what share of the overdue money do we cover by working down the list?
    SUM(outstanding_low) OVER (
        PARTITION BY as_of_date
        ORDER BY outstanding_low DESC, days_past_due DESC, loan_id
        ROWS UNBOUNDED PRECEDING
    ) / NULLIF(SUM(outstanding_low) OVER (PARTITION BY as_of_date), 0) AS running_share
FROM with_action;
