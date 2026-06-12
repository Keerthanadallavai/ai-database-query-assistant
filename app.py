import streamlit as st
import requests
import pandas as pd
from sqlalchemy import create_engine, inspect, text
import time

DEFAULT_CONNECTION_STRING = "sqlite:///company.db"


def clean_sql(sql):
    sql = sql.replace("```sql", "")
    sql = sql.replace("```", "")
    return sql.strip()


def get_schema(connection_string):
    engine = create_engine(connection_string)
    inspector = inspect(engine)

    schema_text = ""
    table_names = inspector.get_table_names()

    for table_name in table_names:
        schema_text += f"Table: {table_name}\n"
        schema_text += "Columns:\n"

        columns = inspector.get_columns(table_name)

        for column in columns:
            schema_text += f"- {column['name']} {column['type']}\n"

        foreign_keys = inspector.get_foreign_keys(table_name)

        if foreign_keys:
            schema_text += "Foreign Keys:\n"

            for fk in foreign_keys:
                for col, ref_col in zip(
                    fk["constrained_columns"],
                    fk["referred_columns"]
                ):
                    schema_text += (
                        f"- {table_name}.{col} -> "
                        f"{fk['referred_table']}.{ref_col}\n"
                    )

        schema_text += "\n"

    return schema_text


def generate_sql(question, schema):
    prompt = f"""
You are a Text-to-SQL assistant.

Convert the user's question into a SQL query.

Rules:
- Use only the given schema.
- Use foreign key relationships when joining tables.
- Return only SQL.
- Do not explain.
- Only generate SELECT queries.
- Do not generate INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, or TRUNCATE.
- For aggregation questions, use GROUP BY correctly.
- Use table aliases when queries involve multiple tables.
- Prefer explicit JOIN syntax.
- If the user asks "which", "most", "highest", "largest", "best", or "top one", return only one result using LIMIT 1.
- If the user asks for "top N", use LIMIT N.
- If using COUNT, SUM, AVG, MIN, or MAX, include that calculated value in SELECT output with a clear alias.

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

    return clean_sql(response.json()["response"])


def fix_sql(sql, error_message, schema):
    prompt = f"""
You are a SQL expert.

The following SQL generated an error.

Database Schema:
{schema}

SQL:
{sql}

Error:
{error_message}

Fix the SQL.

Rules:
- Return only SQL.
- Do not explain.
- Only generate SELECT queries.
"""

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "llama3",
            "prompt": prompt,
            "stream": False
        }
    )

    return clean_sql(response.json()["response"])


def explain_sql(sql):
    prompt = f"""
Explain this SQL query in simple English.

SQL:
{sql}

Keep it short and clear.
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
    sql_upper = sql.strip().upper()

    blocked_words = [
        "DROP",
        "DELETE",
        "UPDATE",
        "INSERT",
        "ALTER",
        "CREATE",
        "TRUNCATE"
    ]

    if not sql_upper.startswith("SELECT"):
        return False

    for word in blocked_words:
        if word in sql_upper:
            return False

    return True


def run_sql(connection_string, sql):
    engine = create_engine(connection_string)

    start_time = time.time()

    with engine.connect() as conn:
        df = pd.read_sql_query(text(sql), conn)

    end_time = time.time()
    execution_time = round(end_time - start_time, 4)

    return df, execution_time


st.title("AI Database Query Assistant")

st.write(
    "Connect to a relational database and ask questions in plain English."
)

if "history" not in st.session_state:
    st.session_state.history = []

with st.sidebar:
    st.header("Query History")

    if st.session_state.history:
        for item in reversed(st.session_state.history):
            st.write(f"**Q:** {item['question']}")
            st.code(item["sql"], language="sql")
    else:
        st.write("No queries yet.")


mode = st.radio(
    "Choose database mode",
    ["Use demo SQLite database", "Use database connection string"]
)

if mode == "Use demo SQLite database":
    connection_string = DEFAULT_CONNECTION_STRING
else:
    connection_string = st.text_input(
        "Enter database connection string",
        placeholder="Example: sqlite:///chinook.db"
    )

    if not connection_string:
        st.warning("Please enter a database connection string.")
        st.stop()

st.write("Current connection string:")
st.code(connection_string)

try:
    schema = get_schema(connection_string)

    if not schema.strip():
        st.warning("Connected, but no tables were detected.")

except Exception as e:
    st.error(f"Could not connect to database: {e}")
    st.stop()

st.subheader("Detected Schema")
st.code(schema)

question = st.text_input(
    "Ask a question about your database",
    placeholder="Example: which country has the most customers"
)

if st.button("Generate Answer"):

    if not question:
        st.warning("Please enter a question.")
        st.stop()

    sql = generate_sql(question, schema)

    st.subheader("Generated SQL")
    st.code(sql, language="sql")

    if not validate_sql(sql):
        st.error("Unsafe query blocked. Only SELECT queries are allowed.")
        st.stop()

    try:
        result_df, execution_time = run_sql(connection_string, sql)

    except Exception as e:
        st.warning("SQL failed. Asking AI to repair the query...")

        sql = fix_sql(sql, str(e), schema)

        st.subheader("Repaired SQL")
        st.code(sql, language="sql")

        if not validate_sql(sql):
            st.error("Repaired query was unsafe. Blocked.")
            st.stop()

        try:
            result_df, execution_time = run_sql(connection_string, sql)
            st.success("Query repaired successfully.")

        except Exception as e2:
            st.error(f"Repair failed: {e2}")
            st.stop()

    explanation = explain_sql(sql)

    st.subheader("SQL Explanation")
    st.write(explanation)

    st.subheader("Results")
    st.dataframe(result_df)

    csv_data = result_df.to_csv(index=False)

    st.download_button(
        label="Download Results CSV",
        data=csv_data,
        file_name="query_results.csv",
        mime="text/csv"
    )

    st.caption(f"Query execution time: {execution_time} seconds")

    st.session_state.history.append(
        {
            "question": question,
            "sql": sql
        }
    )

    numeric_columns = result_df.select_dtypes(
        include=["number"]
    ).columns.tolist()

    non_numeric_columns = result_df.select_dtypes(
        exclude=["number"]
    ).columns.tolist()

    if len(result_df) > 1 and numeric_columns and non_numeric_columns:
        st.subheader("Chart")

        chart_df = result_df.set_index(non_numeric_columns[0])

        st.bar_chart(chart_df[numeric_columns[0]])