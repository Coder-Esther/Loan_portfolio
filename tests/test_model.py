"""Check the four tables and prove that joins do not multiply loan amounts."""

import duckdb

from run import ROOT, build


def test_row_counts(con):
    counts = con.execute("""
        SELECT
            (SELECT COUNT(*) FROM customers),
            (SELECT COUNT(*) FROM applications),
            (SELECT COUNT(*) FROM loans),
            (SELECT COUNT(*) FROM repayments)
    """).fetchall()
    # 1771 applications = 612 rejected + 1159 loans
    assert counts == [(421, 1771, 1159, 1485)]


def test_rejected_applications_are_not_loans(con):
    rejected_with_loan = con.execute("""
        SELECT COUNT(*)
        FROM applications AS a
        JOIN loans AS l ON l.application_id = a.application_id
        WHERE NOT a.is_accepted
    """).fetchall()
    assert rejected_with_loan == [(0,)]


def test_loan_and_application_agree(con):
    """The two tables link to each other, so both links must match."""
    mismatches = con.execute("""
        SELECT COUNT(*)
        FROM loans AS l
        JOIN applications AS a ON a.application_id = l.application_id
        WHERE a.loan_id <> l.loan_id
           OR a.customer_id <> l.customer_id
           OR a.requested_value <> l.loan_value
    """).fetchall()
    assert mismatches == [(0,)]


def test_every_loan_has_a_repayment(con):
    """A limit of the source data: borrowers who paid nothing are not in it."""
    loans_without = con.execute("""
        SELECT COUNT(*)
        FROM loans AS l
        LEFT JOIN repayments AS r ON r.loan_id = l.loan_id
        WHERE r.loan_id IS NULL
    """).fetchall()
    assert loans_without == [(0,)]


def test_repaid_total_is_unchanged(con):
    model = con.execute("SELECT SUM(repaid_amount) FROM repayments").fetchall()
    clean = con.execute("SELECT SUM(repaid_amount) FROM clean_rows").fetchall()
    assert model == clean == [(17593379,)]


def test_safe_joins_keep_the_loan_total(con):
    safe = con.execute("""
        SELECT DISTINCT row_count, total_loan_value FROM join_checks WHERE step <= 4
    """).fetchall()
    assert safe == [(1159, 24648197)]


def test_raw_repayment_join_is_wrong(con):
    wrong = con.execute("SELECT total_loan_value FROM join_checks WHERE step = 5").fetchall()[0][0]
    assert wrong > 24648197


def test_small_example_worked_by_hand():
    """Two loans and one rejection, run through the real SQL.

    L1 is worth 1,000 and has 3 repayments. L2 is worth 500 and has 1.
    Correct total:       1,000 + 500                 = 1,500
    Joined to raw rows:  1,000 + 1,000 + 1,000 + 500 = 3,500
    """
    con = duckdb.connect()
    build(con)
    # Drop newest first, then keep the clean_rows columns but not the real data
    for table in ["repayments", "loans", "applications", "customers"]:
        con.execute(f"DROP TABLE {table}")
    con.execute("DELETE FROM clean_rows")
    con.execute("""
        INSERT INTO clean_rows BY NAME
        SELECT
            row_id, customer_id, is_accepted, requested_value, loan_id, repayment_id, repaid_amount,
            TIMESTAMP '2019-01-01' AS applied_at,
            'ProductId_1' AS product_id,
            'airtime' AS product_category,
            CASE WHEN is_accepted THEN 'InvestorId_1' END AS investor_id,
            CASE WHEN is_accepted THEN TIMESTAMP '2019-01-01' END AS issued_at,
            CASE WHEN is_accepted THEN TIMESTAMP '2019-01-31' END AS due_at,
            CASE WHEN is_accepted THEN TIMESTAMP '2019-01-10' END AS paid_at,
            FALSE AS due_date_was_filled,
            FALSE AS is_final_payment,
            TRUE AS is_confirmed,
            FALSE AS source_default_flag
        FROM (VALUES
            (1, 'C1', TRUE,  1000, 'L1', 'P1', 200),
            (2, 'C1', TRUE,  1000, 'L1', 'P2', 300),
            (3, 'C1', TRUE,  1000, 'L1', 'P3', 100),
            (4, 'C2', TRUE,   500, 'L2', 'P4', 520),
            (5, 'C2', FALSE,  900, NULL, NULL, NULL)
        ) AS t (row_id, customer_id, is_accepted, requested_value, loan_id, repayment_id, repaid_amount)
    """)
    for name in ["04_model.sql", "05_join_checks.sql"]:
        con.execute((ROOT / "sql" / name).read_text(encoding="utf-8"))

    assert con.execute("SELECT COUNT(*) FROM applications").fetchall() == [(3,)]
    totals = con.execute("SELECT total_loan_value FROM join_checks ORDER BY step").fetchall()
    assert totals == [(1500,), (1500,), (1500,), (1500,), (3500,)]
