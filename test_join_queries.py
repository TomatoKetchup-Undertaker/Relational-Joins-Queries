import sqlite3
import unittest

from generate_test_data import generate_test_data
from join_queries import create_schema, execute_join


class JoinQueryTests(unittest.TestCase):
    def setUp(self):
        self.connection = sqlite3.connect(":memory:")
        create_schema(self.connection)
        generate_test_data(self.connection, rows=20, batch_size=5)

    def tearDown(self):
        self.connection.close()

    def test_inner_left_right_and_full_join_row_counts(self):
        self.assertEqual(len(execute_join(self.connection, "inner").fetchall()), 18)
        self.assertEqual(len(execute_join(self.connection, "left").fetchall()), 20)
        self.assertEqual(len(execute_join(self.connection, "right").fetchall()), 20)
        self.assertEqual(len(execute_join(self.connection, "full").fetchall()), 22)

    def test_invalid_join_type_has_clear_message(self):
        with self.assertRaisesRegex(ValueError, "Join type must be one of"):
            execute_join(self.connection, "cross")

    def test_bad_row_count_is_rejected_before_inserting(self):
        connection = sqlite3.connect(":memory:")
        try:
            with self.assertRaisesRegex(ValueError, "Rows must be a whole number"):
                generate_test_data(connection, rows=0)
        finally:
            connection.close()

    def test_existing_data_is_not_duplicated(self):
        with self.assertRaisesRegex(ValueError, "Target tables must be empty"):
            generate_test_data(self.connection, rows=20)


if __name__ == "__main__":
    unittest.main()
