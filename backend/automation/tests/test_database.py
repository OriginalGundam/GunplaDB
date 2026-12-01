import sqlite3


def create_test_database():

    connection = sqlite3.connect(":memory:")

    connection.execute("PRAGMA foreign_keys = ON")

    connection.executescript("""
        CREATE TABLE gunpla (
            id INTEGER PRIMARY KEY,
            manual_id INTEGER UNIQUE NOT NULL,
            name TEXT NOT NULL
        );

        CREATE TABLE stores (
            id INTEGER PRIMARY KEY,
            name TEXT UNIQUE NOT NULL
        );

        CREATE TABLE price_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            gunpla_id INTEGER NOT NULL,
            store_id INTEGER NOT NULL,
            price DECIMAL(10, 2) NOT NULL,
            availability TEXT NOT NULL,
            stock INTEGER,
            updated_at TEXT NOT NULL,
            product_url TEXT NOT NULL,
            FOREIGN KEY (gunpla_id) REFERENCES gunpla(id),
            FOREIGN KEY (store_id) REFERENCES stores(id)
        );

        INSERT INTO gunpla (id, manual_id, name)
        VALUES (1, 1004, 'HGUC RX-78-2 Gundam Revive');

        INSERT INTO stores (id, name)
        VALUES
            (1, 'Test Retailer A'),
            (2, 'Test Retailer B');
    """)

    connection.commit()

    return connection
