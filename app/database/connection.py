"""Database layer: creates the PostgreSQL connection pool and hands out connections."""

import os
from collections.abc import Iterator
from contextlib import contextmanager

from dotenv import load_dotenv
from psycopg import Connection
from psycopg.conninfo import make_conninfo
from psycopg_pool import ConnectionPool

load_dotenv()


def _build_conninfo() -> str:
    """Build the connection string from environment variables."""
    required = ("DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD")
    missing = [name for name in required if name not in os.environ]
    if missing:
        raise RuntimeError(
            f"Missing environment variables: {', '.join(missing)}. "
            "Copy .env.example to .env and fill in the values."
        )
    return make_conninfo(
        host=os.environ["DB_HOST"],
        port=os.environ["DB_PORT"],
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
    )


# The pool keeps a few connections open and reuses them, which is faster than
# opening a new one for every request. It is opened and closed in app/main.py.
pool = ConnectionPool(
    conninfo=_build_conninfo(),
    min_size=1,
    max_size=10,
    open=False,
    # Test each connection before use and replace it if the database restarted.
    check=ConnectionPool.check_connection,
)


@contextmanager
def get_connection() -> Iterator[Connection]:
    """Borrow a connection for one unit of work (one transaction).

    - The block finishes normally  -> COMMIT
    - The block raises an exception -> ROLLBACK
    In both cases the connection goes back to the pool.
    """
    with pool.connection() as conn:
        yield conn
