-- Portfolio at risk (PAR) on each snapshot date.
-- PAR30 = outstanding value of open loans over 30 days past due / all outstanding value.
-- Shown for two balances (low and high) because the exact balance is uncertain.

CREATE OR REPLACE VIEW open_loan_balances AS

-- The loan value as recorded
SELECT
    as_of_date, loan_id, segment, days_past_due,
    'recorded' AS value_basis,
    outstanding_low,
    outstanding_high
FROM loan_snapshots
WHERE is_open

UNION ALL

-- What if the 342,000 retail loans were really worth 192,000? (decision 4)
SELECT
    as_of_date, loan_id, segment, days_past_due,
    '342k as 192k',
    CASE WHEN loan_value = 342000 THEN GREATEST(0, 192000 - repaid_amount) ELSE outstanding_low END,
    CASE WHEN loan_value = 342000 THEN 192000 ELSE outstanding_high END
FROM loan_snapshots
WHERE is_open;


CREATE OR REPLACE TABLE par AS
WITH sums AS (
    SELECT
        value_basis,
        as_of_date,
        CASE WHEN GROUPING(segment) = 1 THEN 'all loans' ELSE segment END AS segment,
        COUNT(*)                                                 AS open_loans,
        COUNT(*) FILTER (WHERE days_past_due > 30)               AS loans_over_30,

        SUM(outstanding_low)                                     AS low_total,
        SUM(outstanding_low)  FILTER (WHERE days_past_due >= 1)  AS low_over_0,
        SUM(outstanding_low)  FILTER (WHERE days_past_due > 30)  AS low_over_30,
        SUM(outstanding_low)  FILTER (WHERE days_past_due > 90)  AS low_over_90,

        SUM(outstanding_high)                                    AS high_total,
        SUM(outstanding_high) FILTER (WHERE days_past_due >= 1)  AS high_over_0,
        SUM(outstanding_high) FILTER (WHERE days_past_due > 30)  AS high_over_30,
        SUM(outstanding_high) FILTER (WHERE days_past_due > 90)  AS high_over_90
    FROM open_loan_balances
    GROUP BY GROUPING SETS (
        (value_basis, as_of_date),
        (value_basis, as_of_date, segment)
    )
)
SELECT
    s.value_basis,
    s.as_of_date,
    d.period,
    s.segment,
    s.open_loans,
    s.loans_over_30,
    s.low_total                                          AS outstanding_low,
    s.high_total                                         AS outstanding_high,
    -- COALESCE: no late loans means 0, not missing. NULLIF: avoid dividing by zero.
    COALESCE(s.low_over_0, 0)   / NULLIF(s.low_total, 0)  AS par1_low,
    COALESCE(s.high_over_0, 0)  / NULLIF(s.high_total, 0) AS par1_high,
    COALESCE(s.low_over_30, 0)  / NULLIF(s.low_total, 0)  AS par30_low,
    COALESCE(s.high_over_30, 0) / NULLIF(s.high_total, 0) AS par30_high,
    COALESCE(s.low_over_90, 0)  / NULLIF(s.low_total, 0)  AS par90_low,
    COALESCE(s.high_over_90, 0) / NULLIF(s.high_total, 0) AS par90_high
FROM sums AS s
JOIN snapshot_dates AS d ON d.as_of_date = s.as_of_date;
