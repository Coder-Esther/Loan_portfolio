"""Check that cleaning removes only what we intended."""

import duckdb
import pytest

from run import ROOT, build


@pytest.fixture(scope="module")
def con():
    """The full database, built in memory from the real data."""
    connection = duckdb.connect()
    build(connection)
    return connection


def one_value(con, sql):
    return con.execute(sql).fetchall()[0][0]


def test_only_three_rows_are_removed(con):
    assert one_value(con, "SELECT COUNT(*) FROM raw_rows") == 2100
    assert one_value(con, "SELECT COUNT(*) FROM clean_rows") == 2097


def test_no_rejected_application_is_lost(con):
    assert one_value(con, "SELECT COUNT(*) FROM clean_rows WHERE NOT is_accepted") == 612


def test_each_repayment_appears_once(con):
    copies = one_value(con, """
        SELECT COUNT(*) - COUNT(DISTINCT repayment_id) FROM clean_rows WHERE is_accepted
    """)
    assert copies == 0


def test_loan_count_and_value_match_the_raw_data(con):
    raw = con.execute("""
        SELECT COUNT(*), SUM(Value)
        FROM (SELECT DISTINCT LoanId, Value FROM raw_rows WHERE TransactionStatus = 1)
    """).fetchall()
    clean = con.execute("""
        SELECT COUNT(*), SUM(requested_value)
        FROM (SELECT DISTINCT loan_id, requested_value FROM clean_rows WHERE is_accepted)
    """).fetchall()
    assert raw == clean == [(1159, 24648197)]


def test_every_loan_has_a_due_date(con):
    assert one_value(con, "SELECT COUNT(*) FROM clean_rows WHERE is_accepted AND due_at IS NULL") == 0


def test_small_example_worked_by_hand():
    """Four made-up rows, cleaned with the real SQL.

    Rows 1 and 2 are the same repayment (P1) linked to two transactions.
    The loan was issued at 10:00:00, so T1 (1 second away) beats T2 (9 seconds).
    Row 3 has no due date: 1 January + 30 days = 31 January.
    Row 4 is a rejected application and must be kept.
    """
    con = duckdb.connect()
    con.execute(f"SET file_search_path = '{ROOT.as_posix()}'")
    con.execute((ROOT / "sql" / "01_load.sql").read_text(encoding="utf-8"))
    con.execute("DELETE FROM raw_rows")  # keep the columns, drop the real data
    con.execute("""
        INSERT INTO raw_rows BY NAME
        SELECT * FROM (VALUES
            (1, 1, 'T2', TIMESTAMP '2019-01-01 10:00:09', 'L1', TIMESTAMP '2019-01-01 10:00:00', TIMESTAMP '2019-01-31 10:00:00', 'P1'),
            (2, 1, 'T1', TIMESTAMP '2019-01-01 10:00:01', 'L1', TIMESTAMP '2019-01-01 10:00:00', TIMESTAMP '2019-01-31 10:00:00', 'P1'),
            (3, 1, 'T3', TIMESTAMP '2019-01-01 12:00:00', 'L2', TIMESTAMP '2019-01-01 12:00:00', NULL, 'P2'),
            (4, 0, 'T4', TIMESTAMP '2019-01-02 09:00:00', NULL, NULL, NULL, NULL)
        ) AS t (row_id, TransactionStatus, TransactionId, TransactionStartTime,
                LoanId, IssuedDateLoan, DueDate, PayBackId)
    """)
    con.execute((ROOT / "sql" / "03_clean.sql").read_text(encoding="utf-8"))

    rows = con.execute("""
        SELECT transaction_id, STRFTIME(due_at, '%Y-%m-%d'), due_date_was_filled
        FROM clean_rows ORDER BY row_id
    """).fetchall()

    assert rows == [
        ("T1", "2019-01-31", False),
        ("T3", "2019-01-31", True),
        ("T4", None, False),
    ]
