-- Load Train.csv exactly as it is. Nothing is cleaned here.
-- 'NA' means missing. row_id records the original row order.

CREATE OR REPLACE TABLE raw_rows AS
SELECT
    ROW_NUMBER() OVER () AS row_id,
    *
FROM read_csv('data/raw/Train.csv', nullstr = 'NA');
