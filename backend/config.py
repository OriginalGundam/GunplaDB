import os
from pathlib import Path

# Load local environment settings.
try:
    from dotenv import load_dotenv

    load_dotenv(Path(__file__).with_name(".env"))
except ImportError:
    pass

# Cloud database connection.
DATABASE_URL = os.getenv("DATABASE_URL", "")

# Local PostgreSQL connection.
DATABASE_NAME = os.getenv("DATABASE_NAME", "gunpla_tracker")
DATABASE_USER = os.getenv("DATABASE_USER", "postgres")
DATABASE_PASSWORD = os.getenv("DATABASE_PASSWORD", "")
DATABASE_HOST = os.getenv("DATABASE_HOST", "localhost")
DATABASE_PORT = os.getenv("DATABASE_PORT", "5432")