import os
import time

import psycopg


for attempt in range(30):
    try:
        with psycopg.connect(
            host=os.environ["PGHOST"],
            dbname=os.environ["POSTGRES_DB"],
            user=os.environ["POSTGRES_USER"],
            password=os.environ["POSTGRES_PASSWORD"],
            connect_timeout=2,
        ) as connection:
            connection.execute("SELECT 1")
        print("PostgreSQL готов")
        break
    except psycopg.OperationalError:
        if attempt == 29:
            raise
        time.sleep(2)
