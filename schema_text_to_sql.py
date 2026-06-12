import sqlite3
import requests

DB_PATH = "company.db"


def get_schema(db_path):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    cur.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cur.fetchall()

    schema_text = ""

    for table in tables:
        table_name = table[0]

        cur.execute(f"PRAGMA table_info({table_name});")
        columns = cur.fetchall()

        schema_text += f"Table: {table_name}\n"
        schema_text += "Columns:\n"

        for col in columns:
            column_name = col[1]
            column_type = col[2]
            schema_text += f"- {column_name} {column_type}\n"

        schema_text += "\n"

    conn.close()
    return schema_text


def generate_sql(question, schema):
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

    return response.json()["response"].strip()


def validate_sql(sql):
    sql_upper = sql.upper()

    blocked_words = ["DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "CREATE"]

    if not sql_upper.startswith("SELECT"):
        return False

    for word in blocked_words:
        if word in sql_upper:
            return False

    return True


def run_sql(db_path, sql):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    cur.execute(sql)
    rows = cur.fetchall()

    column_names = [description[0] for description in cur.description]

    conn.close()
    return column_names, rows


schema = get_schema(DB_PATH)

print("Detected Database Schema:")
print(schema)

question = input("Ask in English: ")

sql = generate_sql(question, schema)

print("Generated SQL:", sql)

if not validate_sql(sql):
    print("Unsafe query blocked. Only SELECT queries are allowed.")
    exit()

import pandas as pd

columns, rows = run_sql(DB_PATH, sql)

df = pd.DataFrame(rows, columns=columns)

print("Result:")
print(df)