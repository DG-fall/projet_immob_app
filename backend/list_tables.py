import sqlite3
import os

db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'immob_dev.sqlite')

try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM biens;")
    biens = cursor.fetchall()
    if biens:
        print("Records in biens table:")
        for bien in biens:
            print(bien)
    else:
        print("No records found in biens table.")
except sqlite3.Error as e:
    print(f"Database error: {e}")
finally:
    if conn:
        conn.close()