"""Check the star schema that is loaded into Power BI."""

import pytest

from run import STAR_TABLES

KEYS = [
    ("dim_date", "date"),
    ("dim_snapshot_date", "as_of_date"),
    ("dim_customer", "customer_id"),
    ("dim_product", "product_category"),
    ("dim_loan", "loan_id"),
    ("dim_dpd_group", "dpd_group"),
]

RELATIONSHIPS = [
    ("fact_applications", "applied_date", "dim_date", "date"),
    ("fact_applications", "customer_id", "dim_customer", "customer_id"),
    ("fact_applications", "product_category", "dim_product", "product_category"),
    ("fact_applications", "loan_id", "dim_loan", "loan_id"),
    ("fact_loan_snapshots", "as_of_date", "dim_snapshot_date", "as_of_date"),
    ("fact_loan_snapshots", "customer_id", "dim_customer", "customer_id"),
    ("fact_loan_snapshots", "product_category", "dim_product", "product_category"),
    ("fact_loan_snapshots", "loan_id", "dim_loan", "loan_id"),
    ("fact_loan_snapshots", "dpd_group", "dim_dpd_group", "dpd_group"),
    ("fact_loan_ages", "cohort_month", "dim_date", "date"),
    ("fact_loan_ages", "product_category", "dim_product", "product_category"),
    ("fact_loan_ages", "loan_id", "dim_loan", "loan_id"),
]


@pytest.mark.parametrize("table, key", KEYS)
def test_dimension_keys_are_unique(con, table, key):
    rows = con.execute(f"SELECT COUNT(*) - COUNT(DISTINCT {key}) FROM {table}").fetchall()
    assert rows == [(0,)]


@pytest.mark.parametrize("fact, column, dimension, key", RELATIONSHIPS)
def test_every_fact_row_finds_its_dimension(con, fact, column, dimension, key):
    """Empty values are allowed: a rejected application has no loan."""
    rows = con.execute(f"""
        SELECT COUNT(*) FROM {fact} AS f
        WHERE f.{column} IS NOT NULL
          AND NOT EXISTS (SELECT 1 FROM {dimension} AS d WHERE d.{key} = f.{column})
    """).fetchall()
    assert rows == [(0,)]


def test_applications_match_the_overview(con):
    rows = con.execute("""
        SELECT COUNT(*), SUM(is_loan), SUM(loan_value), SUM(is_on_time) FROM fact_applications
    """).fetchall()
    assert rows == [(1771, 1159, 24648197, 809)]


def test_snapshots_match_par(con):
    differences = con.execute("""
        WITH star AS (
            SELECT
                as_of_date,
                SUM(outstanding_low) AS low,
                SUM(outstanding_high) AS high,
                COALESCE(SUM(outstanding_high) FILTER (WHERE days_past_due > 30), 0) / SUM(outstanding_high) AS par30_high
            FROM fact_loan_snapshots GROUP BY as_of_date
        )
        SELECT COUNT(*)
        FROM par AS p JOIN star AS s ON s.as_of_date = p.as_of_date
        WHERE p.segment = 'all loans' AND p.value_basis = 'recorded'
          AND (s.low <> p.outstanding_low OR s.high <> p.outstanding_high OR ABS(s.par30_high - p.par30_high) > 1e-9)
    """).fetchall()
    assert differences == [(0,)]


def test_ages_match_cohorts(con):
    differences = con.execute("""
        WITH star AS (
            SELECT cohort_month, age_days, SUM(is_open) / COUNT(*) AS open_share, SUM(unpaid_low) / SUM(loan_value) AS low
            FROM fact_loan_ages WHERE is_old_enough = 1 GROUP BY cohort_month, age_days
        )
        SELECT COUNT(*), COUNT(*) FILTER (WHERE ABS(s.open_share - c.open_share) > 1e-9 OR ABS(s.low - c.open_value_share_low) > 1e-9)
        FROM cohorts AS c JOIN star AS s ON s.cohort_month = c.cohort_month AND s.age_days = c.age_days
        WHERE c.segment = 'all loans'
    """).fetchall()
    assert differences == [(27, 0)]   # 6 cohorts x 5 ages, minus 3 that are too recent


def test_every_exported_table_exists(con):
    for table in STAR_TABLES:
        assert con.execute(f"SELECT COUNT(*) FROM {table}").fetchall()[0][0] > 0
