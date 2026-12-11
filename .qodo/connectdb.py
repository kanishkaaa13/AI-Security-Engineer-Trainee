import getpass
import psycopg2
import requests

url = "https://openlibrary.org/search.json"
searches = [
    {"q": "python"},
    {"subject": "science_fiction"},
]
all_docs = []

for search in searches:
    params = {
        **search,
        "limit": 100,
        "fields": "title,author_name,first_publish_year"
    }

    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    all_docs.extend(response.json().get("docs", []))

password = getpass.getpass("PostgreSQL password: ")

conn = psycopg2.connect(
    host="localhost",
    port=5432,
    dbname="booksDB",  
    user="postgres",
    password=password
)

try:
    with conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS books (
                    id SERIAL PRIMARY KEY,
                    title TEXT,
                    authors TEXT,
                    first_publish_year INTEGER
                )
            """)

            rows = [
                (
                    book.get("title"),
                    ", ".join(book.get("author_name") or []),
                    book.get("first_publish_year")
                )
                for book in all_docs
            ]

            cur.executemany("""
                INSERT INTO books (title, authors, first_publish_year)
                VALUES (%s, %s, %s)
            """, rows)

            cur.execute("""
                SELECT title, authors, first_publish_year
                FROM books
                ORDER BY id
            """)

            for book in cur.fetchall():
                print(book)
finally:
    conn.close()