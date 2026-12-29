-- The dates to look at the loan book from.
-- For now, only the last day with a recorded repayment. Stage 7 adds month ends.

CREATE OR REPLACE TABLE snapshot_dates AS
SELECT MAX(paid_at)::DATE AS as_of_date
FROM repayments;
