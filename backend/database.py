# Connects to PostgreSQL

import psycopg2
from config import *


def get_connection():

    # Use Neon when a cloud connection is configured.
    if DATABASE_URL:
        return psycopg2.connect(DATABASE_URL)

    # Otherwise, use local PostgreSQL.
    return psycopg2.connect(
        dbname=DATABASE_NAME,
        user=DATABASE_USER,
        password=DATABASE_PASSWORD,
        host=DATABASE_HOST,
        port=DATABASE_PORT
    )