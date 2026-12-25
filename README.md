# Relational Joins Queries

This project creates indexed customer and order tables and runs structured INNER, LEFT OUTER, RIGHT OUTER, and FULL OUTER JOIN queries. The generator inserts rows in bounded batches, so it can prepare two million records per table without holding the full dataset in memory. It rejects invalid row counts and refuses to duplicate data in a non-empty database.

## Build multi-million-row test tables

```sh
python generate_test_data.py join-test.sqlite3 --rows 2000000
```

The default is 2,000,000 rows in each table. A new database file is created locally and ignored by Git.

## Run a query

```sh
python join_queries.py join-test.sqlite3 --join inner --limit 10
python join_queries.py join-test.sqlite3 --join left
python join_queries.py join-test.sqlite3 --join right
python join_queries.py join-test.sqlite3 --join full
```

`orders.customer_id` and `customers.region` are indexed. Query rows are fetched in a bounded sample instead of loading a multi-million-row result into memory. RIGHT and FULL OUTER JOIN require SQLite 3.39 or newer.

## Test

```sh
python -m unittest discover -v
```

Tests generate only 20 in-memory rows and verify matched, unmatched, and invalid-input behavior.
