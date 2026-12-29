"""Helpers for tests that use a small, made-up loan book."""

import duckdb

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
    con.execute("CREATE TABLE snapshot_dates (as_of_date DATE, period VARCHAR)")
    con.execute("""
        CREATE TABLE loans (
            loan_id VARCHAR, loan_value DOUBLE, issued_at TIMESTAMP, due_at TIMESTAMP,
            product_category VARCHAR DEFAULT 'airtime', customer_id VARCHAR DEFAULT 'C1'
        )
    """)
    con.execute("""
        CREATE TABLE repayments (
            loan_id VARCHAR, paid_at TIMESTAMP, repaid_amount DOUBLE, is_final_payment BOOLEAN
        )
    """)
    for date in dates:
        con.execute("INSERT INTO snapshot_dates VALUES (?, 'lending')", [date])
    for loan in loans:
        con.execute("INSERT INTO loans (loan_id, loan_value, issued_at, due_at) VALUES (?, ?, ?, ?)", loan)
    for repayment in repayments:
        con.execute("INSERT INTO repayments VALUES (?, ?, ?, ?)", repayment)
    run_sql_file(con, "08_loan_snapshots.sql")
    return con
