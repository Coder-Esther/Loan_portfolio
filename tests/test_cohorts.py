"""Check the cohort comparison."""

from helpers import run_sql_file, small_book


def test_small_example_worked_by_hand():
    """Two January loans and one February loan. The last repayment is on 31 May.

    A: 100, issued  1 January, closed 10 February (age 40)
    B: 300, issued 31 January, repaid 100 on 5 March (age 33), never closed
    C: 1,000, issued 28 February, closed 31 May (age 92)

    January at age 30: both open                              = 100%
    January at age 60: only B open = 1 of 2                   = 50%
                       by value, high 300 / 400               = 75%
                       by value, low  (300 - 100) / 400       = 50%
    January at age 120: B reaches it on 31 May, the last day, so it counts.
    January at age 150: B reaches it on 30 June. Too recent.
    February at age 120: C reaches it on 28 June. Too recent, even though C has closed.
    """
    con = small_book(
        dates=[],
        loans=[
            ("A", 100, "2019-01-01", "2019-01-31"),
            ("B", 300, "2019-01-31", "2019-03-02"),
            ("C", 1000, "2019-02-28", "2019-03-30"),
        ],
        repayments=[
            ("A", "2019-02-10", 110, True),
            ("B", "2019-03-05", 100, False),
            ("C", "2019-05-31", 1300, True),
        ],
    )
    run_sql_file(con, "11_cohorts.sql")
    rows = con.execute("""
        SELECT MONTH(cohort_month), age_days, open_share, open_value_share_low, open_value_share_high
        FROM cohorts WHERE segment = 'all loans' ORDER BY cohort_month, age_days
    """).fetchall()
    assert rows == [
        (1, 30, 1.0, 1.0, 1.0),
        (1, 60, 0.5, 0.5, 0.75),
        (1, 90, 0.5, 0.5, 0.75),
        (1, 120, 0.5, 0.5, 0.75),
        (1, 150, None, None, None),
        (2, 30, 1.0, 1.0, 1.0),
        (2, 60, 1.0, 1.0, 1.0),
        (2, 90, 1.0, 1.0, 1.0),
        (2, 120, None, None, None),
        (2, 150, None, None, None),
    ]


def test_every_loan_is_in_one_cohort(con):
    rows = con.execute("""
        SELECT age_days, SUM(loans), SUM(value_issued)
        FROM cohorts WHERE segment = 'all loans' GROUP BY age_days ORDER BY age_days
    """).fetchall()
    assert rows == [(age, 1159, 24648197) for age in [30, 60, 90, 120, 150]]


def test_open_share_never_rises_with_age(con):
    """A closed loan stays closed, so the share still open can only fall."""
    rises = con.execute("""
        SELECT COUNT(*) FROM (
            SELECT open_share, LAG(open_share) OVER (PARTITION BY cohort_month, segment ORDER BY age_days) AS previous
            FROM cohorts
        ) WHERE open_share > previous
    """).fetchall()
    assert rises == [(0,)]


def test_cohorts_too_recent_to_judge(con):
    rows = con.execute("""
        SELECT STRFTIME(cohort_month, '%Y-%m'), age_days
        FROM cohorts WHERE segment = 'all loans' AND NOT is_old_enough ORDER BY 1, 2
    """).fetchall()
    assert rows == [("2019-02", 150), ("2019-03", 120), ("2019-03", 150)]
