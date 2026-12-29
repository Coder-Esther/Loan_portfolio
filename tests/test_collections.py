"""Check the collections list and the provision scenario."""

import pytest

from helpers import run_sql_file, small_book
from run import ROOT

AS_OF = "2019-06-30"


def test_each_action_worked_by_hand():
    """Seven overdue loans, one for each action, and one loan that is not due yet.

    A: owes 0 after repaying its full value          -> check records
    B: 5 days late                                   -> reminder
    C: 30 days late                                  -> call
    D: 60 days late, paid 10 days ago                -> still paying
    E: 60 days late, owes 50,000                     -> senior collector
    F: 90 days late, owes 49,999                     -> call and offer a plan
    G: 91 days late, owes 100                        -> final contact
    H: due tomorrow                                  -> not on the list
    """
    con = small_book(
        dates=[AS_OF],
        loans=[
            ("A", 1000, "2019-01-01", "2019-03-01"),
            ("B", 1000, "2019-01-01", "2019-06-25"),
            ("C", 1000, "2019-01-01", "2019-05-31"),
            ("D", 1000, "2019-01-01", "2019-05-01"),
            ("E", 50000, "2019-01-01", "2019-05-01"),
            ("F", 49999, "2019-01-01", "2019-04-01"),
            ("G", 100, "2019-01-01", "2019-03-31"),
            ("H", 9000, "2019-01-01", "2019-07-01"),
        ],
        repayments=[("A", "2019-02-01", 1100, False), ("D", "2019-06-20", 200, False)],
    )
    run_sql_file(con, "13_collections.sql")
    rows = con.execute("SELECT loan_id, LEFT(suggested_action, 1) FROM collections ORDER BY loan_id").fetchall()
    assert rows == [("A", "1"), ("B", "2"), ("C", "3"), ("D", "4"), ("E", "5"), ("F", "6"), ("G", "7")]


def test_ranking_and_running_share():
    """Balances 600, 300, 300. The two loans of 300 are ordered by days late.

    Order: X 600, Z 300 (more days late), Y 300. Running share: 50%, 75%, 100%.
    """
    con = small_book(
        dates=[AS_OF],
        loans=[
            ("X", 600, "2019-01-01", "2019-06-01"),
            ("Y", 300, "2019-01-01", "2019-06-01"),
            ("Z", 300, "2019-01-01", "2019-05-01"),
        ],
        repayments=[],
    )
    run_sql_file(con, "13_collections.sql")
    rows = con.execute("SELECT priority, loan_id, running_share FROM collections ORDER BY priority").fetchall()
    assert rows == [(1, "X", 0.5), (2, "Z", 0.75), (3, "Y", 1.0)]


def test_provision_worked_by_hand():
    """One loan of 1,000 not yet due, and one of 1,000 that is 45 days late with 400 repaid.

    With made-up rates of 10% (current) and 50% (31-60):
    low  = 1,000 x 10% +   600 x 50% = 400
    high = 1,000 x 10% + 1,000 x 50% = 600
    """
    con = small_book(
        dates=[AS_OF],
        loans=[("A", 1000, "2019-06-10", "2019-07-10"), ("B", 1000, "2019-04-16", "2019-05-16")],
        repayments=[("B", "2019-05-01", 400, False)],
    )
    con.execute(f"SET file_search_path = '{ROOT.as_posix()}'")
    run_sql_file(con, "14_provision.sql")
    # Swap in simple rates, then rerun only the second half of the file
    con.execute("DELETE FROM provision_rates")
    con.execute("INSERT INTO provision_rates VALUES ('0 current', 'test', 0.10), ('31-60', 'test', 0.50)")
    sql = (ROOT / "sql" / "14_provision.sql").read_text(encoding="utf-8")
    con.execute(sql[sql.index("CREATE OR REPLACE TABLE provision AS"):])

    low, high = con.execute("SELECT SUM(provision_low), SUM(provision_high) FROM provision").fetchall()[0]
    assert low == pytest.approx(400)
    assert high == pytest.approx(600)


def test_list_matches_par(con):
    """The overdue value on the list must equal PAR1 x total outstanding."""
    differences = con.execute("""
        WITH listed AS (
            SELECT as_of_date, SUM(outstanding_low) AS low, SUM(outstanding_high) AS high
            FROM collections GROUP BY as_of_date
        )
        SELECT COUNT(*)
        FROM par AS p
        LEFT JOIN listed AS c ON c.as_of_date = p.as_of_date
        WHERE p.segment = 'all loans' AND p.value_basis = 'recorded'
          AND (ABS(COALESCE(c.low, 0)  - p.par1_low  * p.outstanding_low)  > 1
            OR ABS(COALESCE(c.high, 0) - p.par1_high * p.outstanding_high) > 1)
    """).fetchall()
    assert differences == [(0,)]


def test_provision_covers_the_whole_open_book(con):
    """Every scenario must include all outstanding value. A missing rate would drop a DPD group."""
    rows = con.execute("""
        SELECT v.as_of_date, v.scenario
        FROM provision AS v
        JOIN par AS p ON p.as_of_date = v.as_of_date AND p.segment = 'all loans' AND p.value_basis = 'recorded'
        GROUP BY v.as_of_date, v.scenario
        HAVING SUM(v.outstanding_low) <> ANY_VALUE(p.outstanding_low)
            OR SUM(v.outstanding_high) <> ANY_VALUE(p.outstanding_high)
    """).fetchall()
    assert rows == []


def test_rates_are_sensible(con):
    """Rates lie between 0 and 1, and never fall as loans get later."""
    bad = con.execute("SELECT COUNT(*) FROM provision_rates WHERE loss_rate NOT BETWEEN 0 AND 1").fetchall()
    assert bad == [(0,)]
    order = ["0 current", "1-7", "8-30", "31-60", "61-90", "over 90"]
    for scenario in ["mild", "middle", "severe"]:
        rates = dict(con.execute(
            "SELECT dpd_group, loss_rate FROM provision_rates WHERE scenario = ?", [scenario]
        ).fetchall())
        assert [rates[group] for group in order] == sorted(rates.values())
