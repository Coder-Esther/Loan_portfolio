"""Rebuild the database by running every SQL file in order, then show the checks."""

from pathlib import Path

import duckdb

ROOT = Path(__file__).parent


def build(con):
    """Run each file in sql/ in name order (01, 02, 03, ...)."""
    con.execute(f"SET file_search_path = '{ROOT.as_posix()}'")
    for sql_file in sorted((ROOT / "sql").glob("*.sql")):
        con.execute(sql_file.read_text(encoding="utf-8"))


STAR_TABLES = [
    "dim_date", "dim_snapshot_date", "dim_customer", "dim_product", "dim_loan", "dim_dpd_group",
    "fact_applications", "fact_loan_snapshots", "fact_loan_ages", "provision_rates",
]


def export_for_power_bi(con):
    """Save each star schema table as a CSV file in powerbi/data/."""
    folder = ROOT / "powerbi" / "data"
    folder.mkdir(parents=True, exist_ok=True)
    for table in STAR_TABLES:
        con.execute(f"COPY (SELECT * FROM {table} ORDER BY ALL) TO '{(folder / table).as_posix()}.csv' (HEADER)")


if __name__ == "__main__":
    con = duckdb.connect(str(ROOT / "loan_book.duckdb"))
    build(con)

    checks = con.execute(
        "SELECT check_no, result, found, check_name FROM data_checks ORDER BY check_no"
    ).fetchall()
    for check_no, result, found, check_name in checks:
        print(f"{check_no:>2}  {result:<6}  {found:>5}  {check_name}")

    print()
    for table in ["customers", "applications", "loans", "repayments"]:
        row_count = con.execute(f"SELECT COUNT(*) FROM {table}").fetchall()[0][0]
        print(f"{row_count:>5}  rows in {table}")

    print()
    joins = con.execute(
        "SELECT row_count, total_loan_value, times_correct, join_used FROM join_checks ORDER BY step"
    ).fetchall()
    for row_count, total, times_correct, join_used in joins:
        print(f"{row_count:>5} rows  UGX {total:>12,.0f}  x{times_correct:.2f}  {join_used}")

    print()
    months = con.execute("""
        SELECT STRFTIME(month, '%b %Y'), applications, loans, approval_rate, COALESCE(value_issued, 0)
        FROM overview WHERE split_by = 'month' ORDER BY month
    """).fetchall()
    print("Month     Applied  Loans  Approved  Value issued (UGX)")
    for month, applied, loans, rate, value in months:
        print(f"{month}  {applied:>7}  {loans:>5}  {rate:>8.1%}  {value:>18,.0f}")

    print()
    segments = con.execute("""
        SELECT COALESCE(segment, 'all loans'), loans, on_time_rate, on_time_rate_by_value,
               open_value_repaid + open_value_not_repaid
        FROM repayment_summary WHERE split_by IN ('total', 'segment') ORDER BY loans DESC
    """).fetchall()
    print("Segment     Loans  On time  On time (by value)  Still open")
    for segment, loans, rate, rate_by_value, still_open in segments:
        print(f"{segment:<10}  {loans:>5}  {rate:>7.1%}  {rate_by_value:>18.1%}  {still_open:>10}")

    print()
    par_rows = con.execute("""
        SELECT as_of_date, period, outstanding_low, outstanding_high, par1_high, par30_low, par30_high, par90_high
        FROM par WHERE value_basis = 'recorded' AND segment = 'all loans' ORDER BY as_of_date
    """).fetchall()
    print("As of       Period   Outstanding low  Outstanding high   PAR1  PAR30 (low, high)  PAR90")
    for date, period, low, high, par1, par30_low, par30_high, par90 in par_rows:
        print(f"{date}  {period:<7}  {low:>15,.0f}  {high:>16,.0f}  {par1:>5.1%}"
              f"  {par30_low:>8.1%} {par30_high:>8.1%}  {par90:>5.1%}")

    print()
    actions = con.execute("""
        SELECT suggested_action, COUNT(*), SUM(outstanding_low), SUM(outstanding_high)
        FROM collections
        WHERE as_of_date = (SELECT MAX(as_of_date) FROM collections)
        GROUP BY suggested_action ORDER BY suggested_action
    """).fetchall()
    print("Collections on the last date: loans, outstanding low, outstanding high")
    for action, loans, low, high in actions:
        print(f"{loans:>3}  {low:>11,.0f}  {high:>11,.0f}  {action}")

    export_for_power_bi(con)
    print(f"\nSaved {len(STAR_TABLES)} files for Power BI in powerbi/data/")

    con.close()
