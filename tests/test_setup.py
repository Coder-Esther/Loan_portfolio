"""Check that DuckDB works and the expected raw file is in place."""

from pathlib import Path

import duckdb

TRAIN = Path(__file__).parents[1] / "data" / "raw" / "Train.csv"


def test_train_has_expected_rows():
    con = duckdb.connect()  # temporary in-memory database
    rows = con.execute(
        "SELECT COUNT(*) FROM read_csv(?, nullstr = 'NA')", [str(TRAIN)]
    ).fetchall()

    assert rows == [(2100,)]
