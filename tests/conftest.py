"""Shared setup for the tests."""

import duckdb
import pytest

from run import build


@pytest.fixture(scope="session")
def con():
    """The full database, built in memory from the real data."""
    connection = duckdb.connect()
    build(connection)
    return connection
