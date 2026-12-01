import sqlite3

from decimal import Decimal
from datetime import datetime, timezone

from automation.processor import process_listings


def update_test_database(connection, listings):

    if not isinstance(connection, sqlite3.Connection):
        raise TypeError("Only SQLite test connections are supported.")

    databases = connection.execute("PRAGMA database_list").fetchall()

    if any(database[2] for database in databases):
        raise RuntimeError("Only in-memory databases are permitted.")

    results = {
        "inserted": 0,
        "unchanged": 0,
        "outdated": 0
    }

    listings = process_listings(listings)

    with connection:

        for listing in listings:

            kit = connection.execute(
                "SELECT id FROM gunpla WHERE manual_id = ?",
                (listing.manual_id,)
            ).fetchone()

            if kit is None:
                raise ValueError(
                    f"Unknown manual ID: {listing.manual_id}"
                )

            store = connection.execute(
                "SELECT id FROM stores WHERE LOWER(name) = LOWER(?)",
                (listing.retailer,)
            ).fetchone()

            if store is None:
                raise ValueError(
                    f"Unknown retailer: {listing.retailer}"
                )

            kit_id = kit[0]
            store_id = store[0]

            latest = connection.execute("""
                SELECT price, availability, stock,
                       product_url, updated_at
                FROM price_history
                WHERE gunpla_id = ? AND store_id = ?
                ORDER BY updated_at DESC, id DESC
                LIMIT 1
            """, (kit_id, store_id)).fetchone()

            if latest is not None:

                previous_time = datetime.fromisoformat(latest[4])

                if listing.verified_at < previous_time:
                    results["outdated"] += 1
                    continue

                unchanged = (
                    Decimal(str(latest[0])) == listing.price
                    and latest[1] == listing.availability
                    and latest[2] == listing.stock
                    and latest[3] == listing.product_url
                )

                if unchanged:
                    results["unchanged"] += 1
                    continue

                if listing.verified_at == previous_time:
                    raise ValueError("Conflicting listing timestamp.")

            connection.execute("""
                INSERT INTO price_history (
                    gunpla_id,
                    store_id,
                    price,
                    availability,
                    stock,
                    updated_at,
                    product_url
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                kit_id,
                store_id,
                str(listing.price),
                listing.availability,
                listing.stock,
                listing.verified_at.astimezone(
                    timezone.utc
                ).isoformat(),
                listing.product_url
            ))

            results["inserted"] += 1

    return results
