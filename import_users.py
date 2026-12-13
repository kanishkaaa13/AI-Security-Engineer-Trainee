import csv
import getpass
from pathlib import Path

import psycopg2


csv_path = Path(__file__).resolve().with_name("users.csv")
rows = []

with csv_path.open("r", newline="", encoding="utf-8") as csv_file:
    reader = csv.DictReader(csv_file)
    required_columns = {"name", "email"}

    if reader.fieldnames is None or not required_columns.issubset(reader.fieldnames):
        raise ValueError("The CSV must have 'name' and 'email' column headers.")

    for line_number, record in enumerate(reader, start=2):
        name = (record.get("name") or "").strip()
        email = (record.get("email") or "").strip()

        if not name or not email:
            raise ValueError(f"CSV line {line_number} is missing a name or email.")

        rows.append((name, email))

if not rows:
    raise ValueError("The CSV contains no user records.")

password = getpass.getpass("PostgreSQL password: ")
conn = psycopg2.connect(
    host="localhost",
    port=5432,
    dbname="booksDB",
    user="postgres",
    password=password,
)

try:
    with conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE
                )
            """)

            cur.executemany("""
                INSERT INTO users (name, email)
                VALUES (%s, %s)
                ON CONFLICT (email) DO NOTHING
            """, rows)

            cur.execute("""
                SELECT id, name, email
                FROM users
                ORDER BY id
            """)

            print("Users in the database:")
            for user in cur.fetchall():
                print(user)
finally:
    conn.close()
