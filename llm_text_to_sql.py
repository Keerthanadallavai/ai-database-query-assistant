import sqlite3
import requests

question = input("Ask in English: ")

schema = """
Table: customers
Columns:
id INTEGER
name TEXT
revenue INTEGER
"""

prompt = f"""
You are a Text-to-SQL assistant.

Convert the user's question into a SQLite SQL query.

Rules:
- Use only the given schema.
- Return only SQL.
- Do not explain.
- Only generate SELECT queries.

Schema:
{schema}

User question:
{question}
"""

response = requests.post(
    "http://localhost:11434/api/generate",
    json={
        "model": "llama3",
        "prompt": prompt,
        "stream": False
    }
)

sql = response.json()["response"].strip()

print("Generated SQL:", sql)

conn = sqlite3.connect("company.db")
cur = conn.cursor()

cur.execute(sql)
rows = cur.fetchall()

print("Result:", rows)

conn.close()