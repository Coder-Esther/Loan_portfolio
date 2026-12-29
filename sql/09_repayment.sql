-- How well were loans repaid, seen from the last date in the data?
-- Every loan was due by then, so every loan had its chance to be on time.

CREATE OR REPLACE VIEW loan_outcomes AS
SELECT
    *,
    CASE
        WHEN NOT is_open AND days_past_due = 0 THEN 'closed on time'
        WHEN NOT is_open                       THEN 'closed late'
        WHEN repaid_amount >= loan_value       THEN 'open, value repaid'
        ELSE 'open, value not repaid'
    END AS outcome
FROM loan_snapshots
WHERE as_of_date = (SELECT MAX(as_of_date) FROM snapshot_dates);


-- On-time rate and days late: in total, by segment and by product
CREATE OR REPLACE TABLE repayment_summary AS
WITH measures AS (
    SELECT
        CASE
            WHEN GROUPING(segment) = 0          THEN 'segment'
            WHEN GROUPING(product_category) = 0 THEN 'product'
            ELSE 'total'
        END AS split_by,
        segment,
        product_category,
        COUNT(*)                                                         AS loans,
        COUNT(*) FILTER (WHERE outcome = 'closed on time')               AS closed_on_time,
        COUNT(*) FILTER (WHERE outcome = 'closed late')                  AS closed_late,
        COUNT(*) FILTER (WHERE outcome = 'open, value repaid')           AS open_value_repaid,
        COUNT(*) FILTER (WHERE outcome = 'open, value not repaid')       AS open_value_not_repaid,
        SUM(loan_value)                                                  AS value_issued,
        SUM(loan_value) FILTER (WHERE outcome = 'closed on time')        AS value_on_time,
        MEDIAN(days_past_due) FILTER (WHERE outcome = 'closed late')     AS median_days_late,
        QUANTILE_CONT(days_past_due, 0.9) FILTER (WHERE outcome = 'closed late') AS p90_days_late,
        MAX(days_past_due) FILTER (WHERE outcome = 'closed late')        AS most_days_late
    FROM loan_outcomes
    GROUP BY GROUPING SETS ((), (segment), (product_category))
)
SELECT
    *,
    closed_on_time / loans                       AS on_time_rate,
    COALESCE(value_on_time, 0) / value_issued    AS on_time_rate_by_value
FROM measures;


-- How late did each loan get? Closed loans have a final answer.
-- Open loans are still counting, so their group can only get worse.
CREATE OR REPLACE TABLE dpd_groups AS
SELECT
    segment,
    dpd_group,
    MIN(days_past_due)                       AS sort_order,
    COUNT(*)                                 AS loans,
    COUNT(*) FILTER (WHERE NOT is_open)      AS closed_loans,
    COUNT(*) FILTER (WHERE is_open)          AS open_loans,
    SUM(loan_value)                          AS value_issued,
    SUM(outstanding_low)                     AS outstanding_low,
    SUM(outstanding_high)                    AS outstanding_high,
    COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY segment) AS share_of_segment_loans
FROM loan_outcomes
GROUP BY segment, dpd_group;
