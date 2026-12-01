
# createtables.py
# Creates and upgrades the GunplaDB database tables.

from database import get_connection


def create_tables():

    connection = get_connection()
    cursor = connection.cursor()

    try:

        # Gunpla catalogue
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS gunpla (
                id SERIAL PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                grade VARCHAR(50) NOT NULL,
                category VARCHAR(20) NOT NULL,
                p_bandai BOOLEAN DEFAULT FALSE,
                variant BOOLEAN DEFAULT FALSE,
                status VARCHAR(50),

                manual_id INTEGER UNIQUE,
                japanese_name TEXT,
                scale VARCHAR(20),
                series TEXT,
                release_date VARCHAR(20),
                manual_url TEXT,
                is_visible BOOLEAN NOT NULL DEFAULT TRUE,
                image_url TEXT
            );
        """)

        # Upgrade existing Gunpla tables.
        cursor.execute("""
            ALTER TABLE gunpla
                ADD COLUMN IF NOT EXISTS manual_id INTEGER,
                ADD COLUMN IF NOT EXISTS japanese_name TEXT,
                ADD COLUMN IF NOT EXISTS scale VARCHAR(20),
                ADD COLUMN IF NOT EXISTS series TEXT,
                ADD COLUMN IF NOT EXISTS release_date VARCHAR(20),
                ADD COLUMN IF NOT EXISTS manual_url TEXT,
                ADD COLUMN IF NOT EXISTS is_visible BOOLEAN NOT NULL DEFAULT TRUE,
                ADD COLUMN IF NOT EXISTS image_url TEXT;
        """)

        # Prevent duplicate Bandai Manual IDs.
        cursor.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
                gunpla_manual_id_unique
            ON gunpla (manual_id);
        """)

        # Retailer information
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS stores (
                id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                website TEXT,
                marketplace BOOLEAN DEFAULT FALSE,
                reliability VARCHAR(20),
                shipping_fee DECIMAL(10,2),
                is_enabled BOOLEAN NOT NULL DEFAULT FALSE
            );
        """)

        # Upgrade existing retailer tables.
        cursor.execute("""
            ALTER TABLE stores
                ADD COLUMN IF NOT EXISTS shipping_fee DECIMAL(10,2),
                ADD COLUMN IF NOT EXISTS is_enabled BOOLEAN NOT NULL DEFAULT FALSE;
        """)

        # Retailer price history
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS price_history (
                id SERIAL PRIMARY KEY,

                gunpla_id INTEGER NOT NULL,
                store_id INTEGER NOT NULL,

                price DECIMAL(10,2) NOT NULL,
                availability VARCHAR(50),
                stock INTEGER,

                updated_at TIMESTAMP
                    DEFAULT CURRENT_TIMESTAMP,

                product_url TEXT,

                FOREIGN KEY (gunpla_id)
                    REFERENCES gunpla(id)
                    ON DELETE CASCADE,

                FOREIGN KEY (store_id)
                    REFERENCES stores(id)
                    ON DELETE CASCADE
            );
        """)

        # Improve grade filtering.
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS
                gunpla_category_index
            ON gunpla (category);
        """)

        # Improve retailer listing retrieval.
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS
                price_history_gunpla_index
            ON price_history (gunpla_id);
        """)

        connection.commit()

        print("Database tables created and upgraded successfully.")

    except Exception:

        connection.rollback()
        print("Database setup failed. Changes rolled back.")
        raise

    finally:

        cursor.close()
        connection.close()


if __name__ == "__main__":
    create_tables()
