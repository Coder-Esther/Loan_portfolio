-- Data checks on the raw rows. Each check counts one kind of problem.
-- expected = the count if the data were perfect. found = what we actually have.

CREATE OR REPLACE TABLE data_checks AS

WITH accepted AS (
    SELECT * FROM raw_rows WHERE TransactionStatus = 1
),

rejected AS (
    SELECT * FROM raw_rows WHERE TransactionStatus = 0
),

-- One row per loan, with the facts we need to test
per_loan AS (
    SELECT
        LoanId,
        COUNT(DISTINCT PayBackId)      AS repayments,
        COUNT(DISTINCT TransactionId)  AS transactions,
        COUNT(DISTINCT CustomerId)     AS customers,
        COUNT(DISTINCT Value)          AS loan_values,
        COUNT(DISTINCT IssuedDateLoan) AS issue_dates,
        COUNT(DISTINCT AmountLoan)     AS amount_loan_values,
        MAX(IsFinalPayBack)            AS has_final_payment,
        COUNT(DISTINCT PayBackId) FILTER (WHERE IsFinalPayBack = 1) AS final_payments
    FROM accepted
    GROUP BY LoanId
),

-- One row per loan, compared with the same customer's previous identical loan
loan_gaps AS (
    SELECT
        LoanId,
        IssuedDateLoan,
        LAG(IssuedDateLoan) OVER (
            PARTITION BY CustomerId, ProductId, Value
            ORDER BY IssuedDateLoan
        ) AS previous_issue_date
    FROM (
        SELECT DISTINCT LoanId, CustomerId, ProductId, Value, IssuedDateLoan
        FROM accepted
    )
),

checks AS (
    -- GRAIN: what does one row represent?
    SELECT 1 AS check_no, 'grain' AS area, 'Loans that appear on more than one row' AS check_name, 0 AS expected,
        (SELECT COUNT(*) FROM (SELECT LoanId FROM accepted GROUP BY LoanId HAVING COUNT(*) > 1)) AS found
    UNION ALL
    SELECT 2, 'grain', 'Loans where customer, value or issue date changes between rows', 0,
        (SELECT COUNT(*) FROM per_loan WHERE customers > 1 OR loan_values > 1 OR issue_dates > 1)
    UNION ALL
    SELECT 3, 'grain', 'Loans where AmountLoan changes between rows', 0,
        (SELECT COUNT(*) FROM per_loan WHERE amount_loan_values > 1)

    -- KEYS AND DUPLICATES
    UNION ALL
    SELECT 4, 'keys', 'Fully identical rows', 0,
        (SELECT COUNT(*) FROM (SELECT * EXCLUDE (row_id) FROM raw_rows))
        - (SELECT COUNT(*) FROM (SELECT DISTINCT * EXCLUDE (row_id) FROM raw_rows))
    UNION ALL
    SELECT 5, 'keys', 'Extra copies of a repayment (PayBackId)', 0,
        (SELECT COUNT(*) - COUNT(DISTINCT PayBackId) FROM accepted)
    UNION ALL
    SELECT 6, 'keys', 'Loans linked to more than one transaction', 0,
        (SELECT COUNT(*) FROM per_loan WHERE transactions > 1)
    UNION ALL
    SELECT 7, 'keys', 'Rejected rows that share a TransactionId', 0,
        (SELECT COUNT(*) FROM (
            SELECT COUNT(*) OVER (PARTITION BY TransactionId) AS copies FROM rejected
        ) WHERE copies > 1)
    UNION ALL
    SELECT 8, 'keys', 'Loans issued within 60 seconds of an identical loan', 0,
        (SELECT COUNT(*) FROM loan_gaps
         WHERE DATE_DIFF('second', previous_issue_date, IssuedDateLoan) <= 60)

    -- MISSING VALUES
    UNION ALL
    SELECT 9, 'missing', 'Rejected rows that contain a LoanId', 0,
        (SELECT COUNT(LoanId) FROM rejected)
    UNION ALL
    SELECT 10, 'missing', 'Accepted rows without a payment date', 0,
        (SELECT COUNT(*) FROM accepted WHERE PaidOnDate IS NULL)
    UNION ALL
    SELECT 11, 'missing', 'Accepted rows without a due date', 0,
        (SELECT COUNT(*) FROM accepted WHERE DueDate IS NULL)
    UNION ALL
    SELECT 12, 'missing', 'Accepted rows without a LoanApplicationId', 0,
        (SELECT COUNT(*) FROM accepted WHERE LoanApplicationId IS NULL)
    UNION ALL
    SELECT 13, 'missing', 'Accepted rows without a ThirdPartyId', 0,
        (SELECT COUNT(*) FROM accepted WHERE ThirdPartyId IS NULL)

    -- IMPOSSIBLE OR ODD DATES
    UNION ALL
    SELECT 14, 'dates', 'Repayments dated before the loan was issued', 0,
        (SELECT COUNT(*) FROM accepted WHERE PaidOnDate < IssuedDateLoan)
    UNION ALL
    SELECT 15, 'dates', 'Due dates before the issue date', 0,
        (SELECT COUNT(*) FROM accepted WHERE DueDate < IssuedDateLoan)
    UNION ALL
    SELECT 16, 'dates', 'Rows with a due date where the term is not 30 days', 0,
        (SELECT COUNT(*) FROM accepted
         WHERE DATE_DIFF('day', IssuedDateLoan::DATE, DueDate::DATE) <> 30)
    UNION ALL
    SELECT 17, 'dates', 'Rows issued over 60 seconds away from the transaction', 0,
        (SELECT COUNT(*) FROM accepted
         WHERE ABS(DATE_DIFF('second', TransactionStartTime, IssuedDateLoan)) > 60)

    -- AMOUNTS AND PAYMENT MARKERS
    UNION ALL
    SELECT 18, 'amounts', 'Rows with a zero or negative Value or AmountLoan', 0,
        (SELECT COUNT(*) FROM raw_rows WHERE Value <= 0 OR AmountLoan <= 0)
    UNION ALL
    SELECT 19, 'amounts', 'Accepted rows where Amount is not minus Value', 0,
        (SELECT COUNT(*) FROM accepted WHERE Amount <> -Value)
    UNION ALL
    SELECT 20, 'payments', 'Loans without a final payment', 0,
        (SELECT COUNT(*) FROM per_loan WHERE has_final_payment = 0)
    UNION ALL
    SELECT 21, 'payments', 'Loans with more than one final payment', 0,
        (SELECT COUNT(*) FROM per_loan WHERE final_payments > 1)
    UNION ALL
    SELECT 22, 'payments', 'Repayments not confirmed by the third party', 0,
        (SELECT COUNT(DISTINCT PayBackId) FROM accepted WHERE IsThirdPartyConfirmed = 0)
)

SELECT
    *,
    CASE WHEN found = expected THEN 'ok' ELSE 'review' END AS result
FROM checks
ORDER BY check_no;
