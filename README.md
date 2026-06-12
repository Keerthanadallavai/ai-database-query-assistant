# AI Database Query Assistant

## Overview

AI-powered Text-to-SQL application that converts natural language questions into SQL queries and executes them against relational databases.

The system automatically discovers database schemas, extracts foreign key relationships, generates SQL using Llama 3, validates queries for safety, repairs invalid SQL, and visualizes results.

---

# Screenshots

## Schema Discovery

![Schema Discovery](screenshots/schema.png)

## Query Results

![Query Results](screenshots/query_result.png)

## Interactive Charts

![Charts](screenshots/chart.png)

## Query History

![History](screenshots/history.png)

---

# Problem Statement

Business users often need insights from databases but may not know SQL.

This project enables users to ask questions in plain English such as:

```text
Which country has the most customers?
```

or

```text
Top 10 customers by spending
```

The system automatically generates, validates, repairs, and executes SQL queries while displaying results and visualizations.

---

# System Architecture

```text
User Question
      │
      ▼
Schema Discovery
      │
      ▼
Foreign Key Discovery
      │
      ▼
Llama 3 (Ollama)
      │
      ▼
SQL Generation
      │
      ▼
SQL Validation
      │
      ▼
AI SQL Repair
      │
      ▼
Database Execution
      │
      ▼
Results + Charts + CSV Export
```

---

# Features

## Dynamic Schema Discovery

Automatically detects:

- Tables
- Columns
- Data Types
- Foreign Keys

Example:

```text
Table: customers

Columns:
- CustomerId INTEGER
- FirstName TEXT
- LastName TEXT
- Country TEXT

Foreign Keys:
- customers.SupportRepId -> employees.EmployeeId
```

---

## Natural Language to SQL

Example Input:

```text
Which country has the most customers?
```

Generated SQL:

```sql
SELECT
    Country,
    COUNT(CustomerId) AS TotalCustomers
FROM customers
GROUP BY Country
ORDER BY TotalCustomers DESC
LIMIT 1;
```

---

## Relationship-Aware Query Generation

Uses detected foreign-key relationships to build JOIN queries automatically.

Example:

```text
Top 10 customers by spending
```

Generated SQL:

```sql
SELECT
    c.FirstName,
    c.LastName,
    SUM(i.Total) AS TotalSpent
FROM customers c
JOIN invoices i
ON c.CustomerId = i.CustomerId
GROUP BY c.CustomerId
ORDER BY TotalSpent DESC
LIMIT 10;
```

---

## SQL Safety Layer

Only SELECT statements are allowed.

Blocked operations:

- DELETE
- UPDATE
- INSERT
- DROP
- ALTER
- CREATE
- TRUNCATE

Example:

```text
Delete all customers
```

Output:

```text
Unsafe query blocked.
Only SELECT queries are allowed.
```

---

## AI-Based SQL Repair

If generated SQL fails:

1. Error message is captured
2. SQL + Error + Schema are sent back to Llama 3
3. Corrected SQL is generated automatically
4. Query is re-executed

---

## SQL Explanation

Example:

```sql
SELECT Country,
COUNT(CustomerId)
FROM customers
GROUP BY Country;
```

Explanation:

```text
Counts the number of customers in each country.
```

---

## Interactive Charts

Automatically generates charts for analytical queries.

Examples:

- Top Countries by Customers
- Top Customers by Spending
- Top Artists by Album Count

---

## CSV Export

Allows users to export query results directly as CSV files.

---

## Query History

Stores:

- User Question
- Generated SQL

Allows users to revisit previous queries.

---

# Supported Databases

## SQLite

```text
sqlite:///chinook.db
```

## PostgreSQL

```text
postgresql://username:password@localhost/database
```

## MySQL

```text
mysql+pymysql://username:password@localhost/database
```

---

# Technology Stack

## Programming Language

- Python

## AI / LLM

- Ollama
- Llama 3

## Frontend

- Streamlit

## Data Processing

- Pandas

## Database Connectivity

- SQLAlchemy

## Databases

- SQLite
- PostgreSQL
- MySQL

---

# Installation

Clone repository:

```bash
git clone <repository-url>
cd ai-database-query-assistant
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Install Ollama:

```bash
https://ollama.com
```

Download Llama 3:

```bash
ollama pull llama3
```

Start Ollama:

```bash
ollama serve
```

Run application:

```bash
streamlit run app.py
```

---

# Example Questions

```text
Which country has the most customers?
```

```text
Top 10 customers by spending
```

```text
Which artist has the most albums?
```

```text
Top 10 countries by customers
```

```text
Which employee supports the most customers?
```

---

# Performance Features

- Dynamic schema loading
- Foreign key extraction
- Query validation
- Automatic SQL repair
- Interactive visualization
- CSV export
- Multi-database connectivity

---

# Future Enhancements

- Smart Schema Selection
- Query Caching
- Database Authentication Management
- Natural Language Dashboards
- AI-Powered Query Suggestions
- Enterprise Database Connectors

---