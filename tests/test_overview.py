"""Check the portfolio overview."""

import duckdb
import pytest

from run import ROOT


@pytest.mark.parametrize("split_by", ["month", "product", "segment", "month and segment"])
def test_every_split_adds_up_to_the_total(con, split_by):
    sql = """
        SELECT SUM(applications), SUM(loans), SUM(value_issued), SUM(repeat_loans)
        FROM overview WHERE split_by = ?
    """
    assert con.execute(sql, [split_by]).fetchall() == con.execute(sql, ["total"]).fetchall()


def test_total_matches_the_loans_table(con):
    total = con.execute("SELECT loans, value_issued FROM overview WHERE split_by = 'total'").fetchall()
    assert total == [(1159, 24648197)]


def test_loans_are_issued_in_the_month_they_were_applied_for(con):
    """The overview uses the application month for both, so they must agree."""
    different = con.execute("""
        SELECT COUNT(*)
        FROM loans AS l
        JOIN applications AS a ON a.application_id = l.application_id
        WHERE DATE_TRUNC('month', l.issued_at) <> DATE_TRUNC('month', a.applied_at)
    """).fetchall()
    assert different == [(0,)]


def test_small_example_worked_by_hand():
    """Four applications from two customers.

    January:  C1 borrows 100, C1 borrows 300, C2 is rejected for 1,000
    February: C2 borrows 2,000

    Total: 3 of 4 approved = 75%. Value 100 + 300 + 2,000 = 2,400.
    Average 2,400 / 3 = 800. Median (middle) = 300. One repeat loan (C1's second).
    January: 2 of 3 applications approved, but only 1 of 2 customers.
    """
    con = duckdb.connect()
    con.execute("""
        CREATE TABLE applications AS SELECT * FROM (VALUES
            (1, 'C1', TIMESTAMP '2019-01-05', 'airtime', TRUE),
            (2, 'C1', TIMESTAMP '2019-01-20', 'airtime', TRUE),
            (3, 'C2', TIMESTAMP '2019-01-25', 'retail',  FALSE),
            (4, 'C2', TIMESTAMP '2019-02-01', 'retail',  TRUE)
        ) AS t (application_id, customer_id, applied_at, product_category, is_accepted)
    """)
    con.execute("""
        CREATE TABLE loans AS SELECT * FROM (VALUES
            (1, 'C1', 100, 1),
            (2, 'C1', 300, 2),
            (4, 'C2', 2000, 1)
        ) AS t (application_id, customer_id, loan_value, customer_loan_number)
    """)
    con.execute((ROOT / "sql" / "06_overview.sql").read_text(encoding="utf-8"))

    total = con.execute("""
        SELECT approval_rate, value_issued, average_loan, median_loan, repeat_loans
        FROM overview WHERE split_by = 'total'
    """).fetchall()
    assert total == [(0.75, 2400, 800, 300, 1)]

    january = con.execute("""
        SELECT loans, applications, borrowers, applicants
        FROM overview WHERE split_by = 'month' AND month = DATE '2019-01-01'
    """).fetchall()
    assert january == [(2, 3, 1, 2)]

    assert con.execute("SELECT borrowers, repeat_borrowers FROM borrower_summary").fetchall() == [(2, 1)]
