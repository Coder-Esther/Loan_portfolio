-- Build clean_rows: rejected applications plus one row per repayment.
-- The reason for each step is in docs/cleaning_log.md.

CREATE OR REPLACE TABLE clean_rows AS

WITH ranked AS (
    -- Three loans are linked to two transactions, which repeats their repayment.
    -- Rank the copies so the transaction closest to the issue time comes first.
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY PayBackId
            ORDER BY
                ABS(DATE_DIFF('second', TransactionStartTime, IssuedDateLoan)),
                row_id
        ) AS copy_no
    FROM raw_rows
)

SELECT
    row_id,
    CustomerId            AS customer_id,
    TransactionId         AS transaction_id,
    TransactionStartTime  AS applied_at,
    TransactionStatus = 1 AS is_accepted,
    ProductId             AS product_id,
    ProductCategory       AS product_category,
    InvestorId            AS investor_id,
    Value                 AS requested_value,
    LoanId                AS loan_id,
    IssuedDateLoan        AS issued_at,
    COALESCE(DueDate, IssuedDateLoan + INTERVAL 30 DAY)  AS due_at,
    LoanId IS NOT NULL AND DueDate IS NULL               AS due_date_was_filled,
    PayBackId             AS repayment_id,
    PaidOnDate            AS paid_at,
    AmountLoan            AS repaid_amount,   -- see decision 1 in docs/decisions.md
    IsFinalPayBack = 1    AS is_final_payment,
    IsThirdPartyConfirmed = 1 AS is_confirmed,
    IsDefaulted = 1       AS source_default_flag
FROM ranked
WHERE TransactionStatus = 0   -- keep every rejected application
   OR copy_no = 1             -- keep one copy of each repayment
ORDER BY row_id;
