"""Run indexed SQL joins over customer and order tables."""

import argparse
import json
import sqlite3
import sys
from pathlib import Path

JOIN_QUERIES = {
    "inner": """SELECT c.customer_id, c.name AS customer_name, o.order_id, o.amount
FROM customers AS c INNER JOIN orders AS o ON o.customer_id = c.customer_id""",
    "left": """SELECT c.customer_id, c.name AS customer_name, o.order_id, o.amount
FROM customers AS c LEFT OUTER JOIN orders AS o ON o.customer_id = c.customer_id""",
    "right": """SELECT COALESCE(c.customer_id, o.customer_id) AS customer_id, c.name AS customer_name, o.order_id, o.amount
FROM customers AS c RIGHT OUTER JOIN orders AS o ON o.customer_id = c.customer_id""",
    "full": """SELECT COALESCE(c.customer_id, o.customer_id) AS customer_id, c.name AS customer_name, o.order_id, o.amount
FROM customers AS c FULL OUTER JOIN orders AS o ON o.customer_id = c.customer_id""",
}


def create_schema(connection: sqlite3.Connection) -> None:
    """Create indexed tables suitable for large join exercises."""
    connection.execute("CREATE TABLE IF NOT EXISTS customers (customer_id INTEGER PRIMARY KEY, name TEXT NOT NULL, region TEXT NOT NULL)")
    connection.execute("CREATE TABLE IF NOT EXISTS orders (order_id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL, amount REAL NOT NULL)")
    connection.execute("CREATE INDEX IF NOT EXISTS idx_orders_customer_id ON orders(customer_id)")
    connection.execute("CREATE INDEX IF NOT EXISTS idx_customers_region ON customers(region)")
    connection.commit()


def execute_join(connection: sqlite3.Connection, join_type: str) -> sqlite3.Cursor:
    """Execute one supported join; return a cursor for streaming results."""
    if not isinstance(join_type, str) or join_type not in JOIN_QUERIES:
        raise ValueError("Join type must be one of: " + ", ".join(JOIN_QUERIES) + ".")
    if join_type in {"right", "full"} and sqlite3.sqlite_version_info < (3, 39, 0):
        raise RuntimeError("RIGHT and FULL OUTER JOIN require SQLite 3.39 or newer.")
    return connection.execute(JOIN_QUERIES[join_type])


def main() -> int:
    parser = argparse.ArgumentParser(description="Run an inner or outer join against a SQLite test database.")
    parser.add_argument("database", type=Path, help="SQLite database created by generate_test_data.py")
    parser.add_argument("--join", choices=JOIN_QUERIES, default="inner")
    parser.add_argument("--limit", type=int, default=10, help="Maximum sample rows to print")
    args = parser.parse_args()
    try:
        if not args.database.is_file():
            raise ValueError(f"Database does not exist: {args.database}")
        if args.limit < 1 or args.limit > 1000:
            raise ValueError("Limit must be between 1 and 1000.")
        with sqlite3.connect(args.database) as connection:
            connection.row_factory = sqlite3.Row
            rows = [dict(row) for row in execute_join(connection, args.join).fetchmany(args.limit)]
    except (OSError, sqlite3.Error, RuntimeError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    print(json.dumps({"join": args.join, "sample_rows": rows, "sample_count": len(rows), "limit": args.limit}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
