-- The dates to look at the loan book from: every month end, plus the last day with data.
--
-- lending: new loans were still being added to the data
-- run-off: no new loans after March 2019, so the book only shrinks

CREATE OR REPLACE TABLE snapshot_dates AS

WITH limits AS (
    SELECT
        (SELECT MIN(issued_at)::DATE FROM loans)      AS first_issued,
        (SELECT MAX(issued_at)::DATE FROM loans)      AS last_issued,
        (SELECT MAX(paid_at)::DATE FROM repayments)   AS last_repayment
),

month_ends AS (
    SELECT LAST_DAY(month_start::DATE) AS as_of_date
    FROM limits,
         GENERATE_SERIES(DATE_TRUNC('month', first_issued), last_repayment, INTERVAL 1 MONTH) AS s (month_start)
    WHERE LAST_DAY(month_start::DATE) <= last_repayment   -- skip the unfinished last month
),

all_dates AS (
    SELECT as_of_date FROM month_ends
    UNION                                                  -- UNION also removes duplicates
    SELECT last_repayment FROM limits
)

SELECT
    as_of_date,
    CASE WHEN as_of_date <= LAST_DAY(last_issued) THEN 'lending' ELSE 'run-off' END AS period
FROM all_dates, limits
ORDER BY as_of_date;
