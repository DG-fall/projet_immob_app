import sqlite3

conn = sqlite3.connect('immob_dev.sqlite')
cursor = conn.cursor()

cursor.execute("SELECT COUNT(*) FROM depenses")
print("Number of depenses:", cursor.fetchone()[0])

cursor.execute("SELECT COUNT(*) FROM paiements")
print("Number of paiements:", cursor.fetchone()[0])

conn.close()