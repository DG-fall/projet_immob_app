import sqlite3

conn = sqlite3.connect('backend/immob_dev.sqlite')
c = conn.cursor()
c.execute('SELECT * FROM users')
rows = c.fetchall()
for row in rows:
    print(row)
conn.close()