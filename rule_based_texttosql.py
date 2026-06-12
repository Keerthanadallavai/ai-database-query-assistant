import sqlite3

question = input("Ask in English: ").lower()

if question == "show all customers":
    sql = "SELECT * FROM customers"

elif question == "show customer names":
    sql = "SELECT name FROM customers"

elif question == "show top customers":
    sql = "SELECT * FROM customers ORDER BY revenue DESC"

elif question == "show highest revenue customer":
    sql = "SELECT * FROM customers ORDER BY revenue DESC LIMIT 1"

elif question == "show all customers":
    sql = "SELECT * FROM customers"

elif question == "show top customer":
    sql = "SELECT * FROM customers ORDER BY revenue DESC LIMIT 1"

elif question == "show customers by revenue":
    sql = "SELECT * FROM customers ORDER BY revenue DESC"

elif question == "show customers with revenue less than 1000":
    sql = "SELECT * FROM customers WHERE revenue < 1000"

elif question == "show lowest revenue customer":
    sql = "SELECT * FROM customers ORDER BY revenue ASC LIMIT 1"

else:
    sql = None

if sql is None:
    print("Sorry, I don't understand that question yet.")
else:
    print("Generated SQL:", sql)

    conn = sqlite3.connect("company.db")
    cur = conn.cursor()

    cur.execute(sql)
    rows = cur.fetchall()

    print("Result:", rows)

    conn.close()