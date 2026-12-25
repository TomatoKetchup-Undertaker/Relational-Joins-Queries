"""Generate bounded, batched customer and order tables for join tests."""

import argparse
import sqlite3
import sys
from pathlib import Path

from join_queries import create_schema


def generate_test_data(connection: sqlite3.Connection, rows: int = 2_000_000, batch_size: int = 10_000) -> dict[str, int]:
    if not isinstance(rows, int) or isinstance(rows, bool) or not 1 <= rows <= 10_000_000:
        raise ValueError("Rows must be a whole number from 1 to 10000000.")
    if not isinstance(batch_size, int) or isinstance(batch_size, bool) or not 1 <= batch_size <= 100_000:
        raise ValueError("Batch size must be a whole number from 1 to 100000.")
    create_schema(connection)
    existing = connection.execute("SELECT (SELECT COUNT(*) FROM customers), (SELECT COUNT(*) FROM orders)").fetchone()
    if existing != (0, 0):
        raise ValueError("Target tables must be empty. Choose a new database to avoid duplicating test rows.")
    for start in range(1, rows + 1, batch_size):
        stop = min(start + batch_size, rows + 1)
        customer_batch = []
        order_batch = []
        for customer_id in range(start, stop):
            customer_batch.append((customer_id, f"Customer {customer_id}", f"region-{customer_id % 8 + 1}"))
            order_customer_id = customer_id if customer_id % 10 else rows + customer_id
            order_batch.append((customer_id, order_customer_id, round((customer_id * 37 % 10000) / 100, 2)))
        with connection:
            connection.executemany("INSERT INTO customers(customer_id, name, region) VALUES (?, ?, ?)", customer_batch)
            connection.executemany("INSERT INTO orders(order_id, customer_id, amount) VALUES (?, ?, ?)", order_batch)
    return {"customers": rows, "orders": rows}


def main() -> int:
    parser = argparse.ArgumentParser(description="Build indexed, multi-million-row SQLite tables in bounded batches.")
    parser.add_argument("database", type=Path, help="New SQLite database path")
    parser.add_argument("--rows", type=int, default=2_000_000, help="Rows per table (default: 2000000; max: 10000000)")
    parser.add_argument("--batch-size", type=int, default=10_000)
    args = parser.parse_args()
    try:
        args.database.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(args.database) as connection:
            result = generate_test_data(connection, args.rows, args.batch_size)
    except (OSError, sqlite3.Error, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    print(f"Created {result['customers']:,} customers and {result['orders']:,} orders in {args.database}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
