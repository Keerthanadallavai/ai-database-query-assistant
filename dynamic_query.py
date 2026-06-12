import sqlite3

conn = sqlite3.connect("company.db")

cur = conn.cursor()

sql = input("Enter SQL query: ")

cur.execute(sql)

rows = cur.fetchall()

print(rows)

conn.close()