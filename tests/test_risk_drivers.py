"""Check late rates and confidence intervals."""

import duckdb
import pytest

from helpers import run_sql_file


def book_of(loans):
    """loans: (customer_id, days_past_due). Every loan is a 500 airtime loan."""
    con = duckdb.connect()
    con.execute("""
        CREATE TABLE loan_outcomes (loan_id INTEGER, segment VARCHAR, product_category VARCHAR, days_past_due INTEGER)
    """)
    con.execute("""
        CREATE TABLE loans (loan_id INTEGER, customer_id VARCHAR, investor_id VARCHAR,
                            loan_value DOUBLE, customer_loan_number INTEGER)
    """)
    for loan_id, (customer, days) in enumerate(loans):
        con.execute("INSERT INTO loan_outcomes VALUES (?, 'not retail', 'airtime', ?)", [loan_id, days])
        con.execute("INSERT INTO loans VALUES (?, ?, 'InvestorId_1', 500, 1)", [loan_id, customer])
    run_sql_file(con, "12_risk_drivers.sql")
    return con


def airtime(con, outcome="late"):
    return con.execute("""
        SELECT loans, late_loans, late_rate, effective_loans, ci_low, ci_high, is_small_group
        FROM risk_drivers
        WHERE population = 'all loans' AND driver = 'product' AND group_name = 'airtime' AND outcome = ?
    """, [outcome]).fetchall()[0]


def test_one_loan_per_customer():
    """100 customers, 50 late. Every loan is independent, so all 100 count.

    The published Wilson 95% interval for 50 out of 100 is 40.4% to 59.6%.
    """
    con = book_of([(f"C{i}", 5 if i < 50 else 0) for i in range(100)])
    loans, late, rate, effective, low, high, is_small = airtime(con)
    assert (loans, late, rate, is_small) == (100, 50, 0.5, False)
    assert effective == pytest.approx(100)
    assert low == pytest.approx(0.404, abs=0.001)
    assert high == pytest.approx(0.596, abs=0.001)


def test_ten_customers_who_always_do_the_same_thing():
    """10 customers with 10 loans each: 5 always late, 5 never late.

    Also 50 of 100 late, but we have really seen only 10 separate behaviours.
    Each customer is 5 loans from the expected 5 of 10, so
    variance = 10 x 5^2 / 100^2 = 0.025 and effective loans = 0.25 / 0.025 = 10.
    """
    con = book_of([(f"C{c}", 5 if c < 5 else 0) for c in range(10) for _ in range(10)])
    loans, late, rate, effective, low, high, is_small = airtime(con)
    assert (loans, late, rate) == (100, 50, 0.5)
    assert effective == pytest.approx(10)
    assert low < 0.30 and high > 0.70   # a much wider interval
    assert is_small                     # fewer than 30 borrowers


def test_late_and_over_30_are_counted_separately():
    """Days late 0, 1, 30 and 31: three are late, only one is over 30."""
    con = book_of([("A", 0), ("B", 1), ("C", 30), ("D", 31)])
    assert airtime(con, "late")[1] == 3
    assert airtime(con, "over 30 days late")[1] == 1


def test_interval_works_when_nobody_is_late():
    con = book_of([("A", 0), ("B", 0), ("C", 0)])
    _, _, rate, _, low, high, _ = airtime(con)
    assert rate == 0
    assert low == pytest.approx(0)
    assert 0.5 < high < 1   # three good loans prove very little


def test_every_driver_counts_every_loan_once(con):
    rows = con.execute("""
        SELECT population, driver, outcome, SUM(loans), SUM(late_loans)
        FROM risk_drivers WHERE outcome = 'late' GROUP BY ALL
    """).fetchall()
    assert len(rows) == 10
    for population, _, _, loans, late in rows:
        # 350 = 275 closed late + 75 open. Without retail: 261 + 26 = 287.
        assert (loans, late) == ((1159, 350) if population == "all loans" else (1093, 287))


def test_intervals_contain_the_rate_and_stay_between_0_and_1(con):
    broken = con.execute("""
        SELECT COUNT(*) FROM risk_drivers
        WHERE ci_low IS NULL OR ci_high IS NULL
           OR ci_low < -1e-9 OR ci_high > 1 + 1e-9
           OR late_rate < ci_low - 1e-9 OR late_rate > ci_high + 1e-9
    """).fetchall()
    assert broken == [(0,)]
