import unittest
import sqlite3
import tempfile

from pathlib import Path
from dataclasses import replace

from automation.providers.mock_provider import MockProvider
from automation.processor import process_listings
from automation.updater import update_test_database
from automation.tests.test_database import create_test_database


class IntegrationTests(unittest.TestCase):

    def setUp(self):
        self.db = create_test_database()
        self.listings = MockProvider().collect()

    def tearDown(self):
        self.db.close()

    def count_records(self):
        return self.db.execute(
            "SELECT COUNT(*) FROM price_history"
        ).fetchone()[0]

    def test_unknown_kit(self):
        invalid = replace(
            self.listings[0],
            manual_id=999999
        )

        with self.assertRaises(ValueError):
            update_test_database(self.db, [invalid])

        self.assertEqual(self.count_records(), 0)

    def test_unknown_retailer(self):
        invalid = replace(
            self.listings[0],
            retailer="Unknown Retailer"
        )

        with self.assertRaises(ValueError):
            update_test_database(self.db, [invalid])

        self.assertEqual(self.count_records(), 0)

    def test_invalid_stock(self):
        invalid = replace(
            self.listings[0],
            stock=-5
        )

        with self.assertRaises(ValueError):
            process_listings([invalid])

    def test_conflicting_duplicate(self):
        conflicting = replace(
            self.listings[0],
            availability="Out-of-stock",
            stock=0
        )

        with self.assertRaises(ValueError):
            process_listings([
                self.listings[0],
                conflicting
            ])

    def test_transaction_rollback(self):
        invalid = replace(
            self.listings[1],
            retailer="Unknown Retailer"
        )

        with self.assertRaises(ValueError):
            update_test_database(
                self.db,
                [self.listings[0], invalid]
            )

        self.assertEqual(self.count_records(), 0)

    def test_persistent_database_blocked(self):

        with tempfile.TemporaryDirectory() as directory:

            path = Path(directory) / "test.sqlite"
            db = sqlite3.connect(str(path))

            try:
                with self.assertRaises(RuntimeError):
                    update_test_database(
                        db,
                        self.listings
                    )
            finally:
                db.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
