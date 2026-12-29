"""Check portfolio at risk."""

import datetime

import pytest

from helpers import run_sql_file, small_book

AS_OF = "2019-06-30"


def par_for(loans, repayments):
    con = small_book([AS_OF], loans, repayments)
    run_sql_file(con, "10_par.sql")
    return con


def test_three_loans_worked_by_hand():
    """Section 4 of docs/definitions.md.

    Loan  Value  Repaid  DPD   Low    High
    A     1,000       0    0  1,000  1,000
    B     1,000     500   10    500  1,000
    C     2,000   1,500   45    500  2,000
    Total                     2,000  4,000

    PAR1  = B + C: low 1,000 / 2,000 = 50%, high 3,000 / 4,000 = 75%
    PAR30 = C:     low   500 / 2,000 = 25%, high 2,000 / 4,000 = 50%
    """
    con = par_for(
        loans=[
            ("A", 1000, "2019-06-10", "2019-07-10"),
            ("B", 1000, "2019-05-21", "2019-06-20"),
            ("C", 2000, "2019-04-16", "2019-05-16"),
        ],
        repayments=[("B", "2019-06-01", 500, False), ("C", "2019-05-01", 1500, False)],
    )
    row = con.execute("""
        SELECT outstanding_low, outstanding_high, par1_low, par1_high, par30_low, par30_high, par90_high
        FROM par WHERE segment = 'all loans' AND value_basis = 'recorded'
    """).fetchall()
    assert row == [(2000, 4000, 0.50, 0.75, 0.25, 0.50, 0)]


def test_low_balance_can_give_the_higher_par():
    """D is on time and half repaid. E is 45 days late and repaid nothing.

    PAR30: low 1,000 / 1,500 = 67%, high 1,000 / 2,000 = 50%
    """
    con = par_for(
        loans=[("D", 1000, "2019-06-10", "2019-07-10"), ("E", 1000, "2019-04-16", "2019-05-16")],
        repayments=[("D", "2019-06-15", 500, False)],
    )
    low, high = con.execute("""
        SELECT par30_low, par30_high FROM par WHERE segment = 'all loans' AND value_basis = 'recorded'
    """).fetchall()[0]
    assert low == pytest.approx(1000 / 1500)
    assert high == 0.5


def test_closed_loans_leave_par():
    """The closed loan was 45 days late, but nothing is outstanding on it."""
    con = par_for(
        loans=[("A", 1000, "2019-06-10", "2019-07-10"), ("X", 9000, "2019-04-01", "2019-05-01")],
        repayments=[("X", "2019-06-15", 9000, True)],
    )
    row = con.execute("""
        SELECT open_loans, outstanding_high, par1_high
        FROM par WHERE segment = 'all loans' AND value_basis = 'recorded'
    """).fetchall()
    assert row == [(1, 1000, 0)]


def test_par_limits():
    """Exactly 30 days is not in PAR30. 31 days is. The same applies to 90 and 91."""
    due_dates = {"30 days": "2019-05-31", "31 days": "2019-05-30", "90 days": "2019-04-01", "91 days": "2019-03-31"}
    con = par_for([(name, 100, "2019-01-01", due) for name, due in due_dates.items()], [])
    row = con.execute("""
        SELECT par1_high, par30_high, par90_high
        FROM par WHERE segment = 'all loans' AND value_basis = 'recorded'
    """).fetchall()
    assert row == [(1.0, 0.75, 0.25)]


def test_what_if_342k_loans_were_worth_192k():
    """192,000 - 100,000 repaid = 92,000 low, 192,000 high."""
    con = par_for([("R", 342000, "2019-06-10", "2019-07-10")], [("R", "2019-06-15", 100000, False)])
    row = con.execute("""
        SELECT outstanding_low, outstanding_high
        FROM par WHERE segment = 'all loans' AND value_basis = '342k as 192k'
    """).fetchall()
    assert row == [(92000, 192000)]


def test_snapshot_dates(con):
    dates = con.execute("SELECT as_of_date, period FROM snapshot_dates ORDER BY as_of_date").fetchall()
    assert len(dates) == 10
    assert dates[0] == (datetime.date(2018, 10, 31), "lending")
    assert dates[5] == (datetime.date(2019, 3, 31), "lending")
    assert dates[6] == (datetime.date(2019, 4, 30), "run-off")
    assert dates[9] == (datetime.date(2019, 7, 15), "run-off")


def test_high_balance_matches_a_separate_calculation(con):
    """High outstanding = value issued so far - value of loans closed so far."""
    differences = con.execute("""
        WITH closed AS (
            SELECT loan_id, MIN(paid_at)::DATE AS closed_date
            FROM repayments WHERE is_final_payment GROUP BY loan_id
        )
        SELECT COUNT(*)
        FROM par AS p
        WHERE p.segment = 'all loans' AND p.value_basis = 'recorded'
          AND p.outstanding_high <>
              (SELECT SUM(loan_value) FROM loans WHERE issued_at::DATE <= p.as_of_date)
              - (SELECT COALESCE(SUM(l.loan_value), 0)
                 FROM loans AS l JOIN closed AS c ON c.loan_id = l.loan_id
                 WHERE c.closed_date <= p.as_of_date)
    """).fetchall()
    assert differences == [(0,)]


def test_segments_add_up_to_all_loans(con):
    rows = con.execute("""
        SELECT as_of_date, value_basis
        FROM par
        GROUP BY ALL
        HAVING SUM(outstanding_low)  FILTER (WHERE segment = 'all loans') <> SUM(outstanding_low)  FILTER (WHERE segment <> 'all loans')
            OR SUM(outstanding_high) FILTER (WHERE segment = 'all loans') <> SUM(outstanding_high) FILTER (WHERE segment <> 'all loans')
    """).fetchall()
    assert rows == []
