"""Check days past due, outstanding value and on-time repayment."""

import duckdb
import pytest

from run import ROOT


def run_sql_file(con, name):
    con.execute((ROOT / "sql" / name).read_text(encoding="utf-8"))


def small_book(dates, loans, repayments):
    """Build a tiny loan book and run the real snapshot SQL on it.

    dates:      as-of dates
    loans:      (loan_id, loan_value, issued, due)
    repayments: (loan_id, paid, amount, is_final_payment)
    """
    con = duckdb.connect()
    con.execute("CREATE TABLE snapshot_dates (as_of_date DATE)")
    con.execute("""
        CREATE TABLE loans (
            loan_id VARCHAR, loan_value DOUBLE, issued_at TIMESTAMP, due_at TIMESTAMP,
            product_category VARCHAR DEFAULT 'airtime'
        )
    """)
    con.execute("""
        CREATE TABLE repayments (
            loan_id VARCHAR, paid_at TIMESTAMP, repaid_amount DOUBLE, is_final_payment BOOLEAN
        )
    """)
    for date in dates:
        con.execute("INSERT INTO snapshot_dates VALUES (?)", [date])
    for loan in loans:
        con.execute("INSERT INTO loans (loan_id, loan_value, issued_at, due_at) VALUES (?, ?, ?, ?)", loan)
    for repayment in repayments:
        con.execute("INSERT INTO repayments VALUES (?, ?, ?, ?)", repayment)
    run_sql_file(con, "08_loan_snapshots.sql")
    return con


def test_one_loan_over_time():
    """Section 3 of docs/definitions.md. The loan is due on 31 January.

    1 to 28 February is 28 days past due, with 1,000 - 400 = 600 left.
    It closed on 10 March: 28 days of February + 10 = 38 days late.
    """
    con = small_book(
        dates=["2019-01-31", "2019-02-28", "2019-03-31"],
        loans=[("L1", 1000, "2019-01-01 10:00", "2019-01-31 10:00")],
        repayments=[
            ("L1", "2019-02-20 09:00", 400, False),
            ("L1", "2019-03-10 09:00", 700, True),
        ],
    )
    rows = con.execute("""
        SELECT is_open, days_past_due, dpd_group, outstanding_low, outstanding_high
        FROM loan_snapshots ORDER BY as_of_date
    """).fetchall()
    assert rows == [
        (True, 0, "0 current", 1000, 1000),
        (True, 28, "8-30", 600, 1000),
        (False, 38, "31-60", 0, 0),
    ]


@pytest.mark.parametrize("as_of_date, days, group", [
    ("2019-01-30", 0, "0 current"),   # the day before it is due
    ("2019-01-31", 0, "0 current"),   # the due date itself
    ("2019-02-01", 1, "1-7"),
    ("2019-02-07", 7, "1-7"),
    ("2019-02-08", 8, "8-30"),
    ("2019-03-02", 30, "8-30"),
    ("2019-03-03", 31, "31-60"),
    ("2019-04-01", 60, "31-60"),
    ("2019-04-02", 61, "61-90"),
    ("2019-05-01", 90, "61-90"),
    ("2019-05-02", 91, "over 90"),
])
def test_dpd_group_boundaries(as_of_date, days, group):
    con = small_book([as_of_date], [("L1", 1000, "2019-01-01", "2019-01-31")], [])
    assert con.execute("SELECT days_past_due, dpd_group FROM loan_snapshots").fetchall() == [(days, group)]


def test_the_future_is_not_used():
    """On 31 January, a loan issued in February and a payment made in February are unknown."""
    con = small_book(
        dates=["2019-01-31"],
        loans=[
            ("L1", 1000, "2019-01-10", "2019-02-09"),
            ("L2", 500, "2019-02-01", "2019-03-03"),
        ],
        repayments=[("L1", "2019-02-01", 1000, True)],
    )
    rows = con.execute("SELECT loan_id, is_open, outstanding_low FROM loan_snapshots").fetchall()
    assert rows == [("L1", True, 1000)]


def test_paying_later_on_the_due_date_is_on_time():
    con = small_book(
        dates=["2019-03-31"],
        loans=[("L1", 1000, "2019-01-01 10:00", "2019-01-31 10:00")],
        repayments=[("L1", "2019-01-31 18:00", 1000, True)],
    )
    assert con.execute("SELECT days_past_due FROM loan_snapshots").fetchall() == [(0,)]


def test_on_time_rate_worked_by_hand():
    """Four loans of 1,000, all due on 31 January.

    L1 closes on time. L2 closes 10 days late. L3 is open but has repaid 1,050.
    L4 is open and has repaid 200. On-time rate = 1 of 4 = 25%.
    """
    con = small_book(
        dates=["2019-06-30"],
        loans=[(name, 1000, "2019-01-01", "2019-01-31") for name in ["L1", "L2", "L3", "L4"]],
        repayments=[
            ("L1", "2019-01-20", 1100, True),
            ("L2", "2019-02-10", 1200, True),
            ("L3", "2019-01-20", 1050, False),
            ("L4", "2019-01-20", 200, False),
        ],
    )
    run_sql_file(con, "09_repayment.sql")
    row = con.execute("""
        SELECT on_time_rate, closed_late, median_days_late, open_value_repaid, open_value_not_repaid
        FROM repayment_summary WHERE split_by = 'total'
    """).fetchall()
    assert row == [(0.25, 1, 10, 1, 1)]


def test_real_outcomes_account_for_every_loan(con):
    row = con.execute("""
        SELECT loans, closed_on_time + closed_late + open_value_repaid + open_value_not_repaid, value_issued
        FROM repayment_summary WHERE split_by = 'total'
    """).fetchall()
    assert row == [(1159, 1159, 24648197)]


def test_dpd_groups_account_for_every_loan(con):
    row = con.execute("SELECT SUM(loans), SUM(value_issued) FROM dpd_groups").fetchall()
    assert row == [(1159, 24648197)]


def test_every_loan_was_due_before_the_last_date(con):
    """Otherwise the on-time rate would include loans that still had time to pay."""
    not_due = con.execute("""
        SELECT COUNT(*) FROM loan_outcomes WHERE due_date >= as_of_date
    """).fetchall()
    assert not_due == [(0,)]
