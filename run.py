"""Rebuild the database by running every SQL file in order, then show the checks."""

from pathlib import Path

import duckdb

ROOT = Path(__file__).parent


def build(con):
    """Run each file in sql/ in name order (01, 02, 03, ...)."""
    con.execute(f"SET file_search_path = '{ROOT.as_posix()}'")
    for sql_file in sorted((ROOT / "sql").glob("*.sql")):
        con.execute(sql_file.read_text(encoding="utf-8"))


if __name__ == "__main__":
    con = duckdb.connect(str(ROOT / "loan_book.duckdb"))
    build(con)

    checks = con.execute(
        "SELECT check_no, result, found, check_name FROM data_checks ORDER BY check_no"
    ).fetchall()
    for check_no, result, found, check_name in checks:
        print(f"{check_no:>2}  {result:<6}  {found:>5}  {check_name}")

    print("\nRows in clean_rows:", con.execute("SELECT COUNT(*) FROM clean_rows").fetchall()[0][0])
    con.close()
