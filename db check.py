import sqlite3


conn = sqlite3.connect('portfolio.db')
cursor = conn.cursor()

cursor.execute(
    "SELECT * FROM portfolio"
)
row = cursor.fetchall()
print(row)
conn.close()





