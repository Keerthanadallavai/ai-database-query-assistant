import sqlite3

conn = sqlite3.connect("company.db")
cur = conn.cursor()

cur.execute("""
CREATE TABLE customers(
    id INTEGER,
    name TEXT,
    revenue INTEGER
)
""")

cur.execute("INSERT INTO customers VALUES (1, 'Alice', 1000)")
cur.execute("INSERT INTO customers VALUES (2, 'Bob', 700)")

conn.commit()
conn.close()

print("Database created")