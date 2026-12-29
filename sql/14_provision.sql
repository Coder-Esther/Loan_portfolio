-- Loss provision SCENARIO: outstanding value x an assumed loss rate for each DPD group.
-- The rates are assumptions in assumptions/provision_rates.csv. This is not a forecast.

CREATE OR REPLACE TABLE provision_rates AS
SELECT dpd_group, scenario, loss_rate
FROM (
    -- UNPIVOT turns the three scenario columns into rows
    UNPIVOT read_csv('assumptions/provision_rates.csv', header = TRUE)
    ON mild, middle, severe
    INTO NAME scenario VALUE loss_rate
);


CREATE OR REPLACE TABLE provision AS

WITH open_by_group AS (
    SELECT
        as_of_date,
        dpd_group,
        COUNT(*)              AS open_loans,
        SUM(outstanding_low)  AS outstanding_low,
        SUM(outstanding_high) AS outstanding_high
    FROM loan_snapshots
    WHERE is_open
    GROUP BY as_of_date, dpd_group
)

SELECT
    g.as_of_date,
    r.scenario,
    g.dpd_group,
    r.loss_rate,
    g.open_loans,
    g.outstanding_low,
    g.outstanding_high,
    g.outstanding_low * r.loss_rate  AS provision_low,
    g.outstanding_high * r.loss_rate AS provision_high
FROM open_by_group AS g
JOIN provision_rates AS r ON r.dpd_group = g.dpd_group;
