from dataclasses import replace
from datetime import datetime, timezone

from automation.tests.test_database import create_test_database
from automation.providers.mock_provider import MockProvider
from automation.providers.csv_provider import CSVProvider
from automation.updater import update_test_database


def count_records(db):
    return db.execute(
        "SELECT COUNT(*) FROM price_history"
    ).fetchone()[0]


def main():

    db = create_test_database()

    try:

        initial = [
            replace(
                listing,
                verified_at=datetime(
                    2026, 11, 1, 18, 0,
                    tzinfo=timezone.utc
                )
            )
            for listing in MockProvider().collect()
        ]

        updated = CSVProvider(
            "automation/tests/sample_listings.csv"
        ).collect()

        print("TEST 1: Initial collection")
        print(update_test_database(db, initial))
        print("Total records:", count_records(db))

        print("\nTEST 2: Monthly update")
        print(update_test_database(db, updated))
        print("Total records:", count_records(db))

        print("\nTEST 3: Duplicate collection")
        print(update_test_database(db, updated))
        print("Total records:", count_records(db))

        print("\nTEST 4: Outdated collection")
        print(update_test_database(db, initial))
        print("Total records:", count_records(db))

    finally:
        db.close()


if __name__ == "__main__":
    main()
