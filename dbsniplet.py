import sqlite3

conn = sqlite3.connect("payroll.db")
c = conn.cursor()
c.execute("ALTER TABLE employees ADD COLUMN EOS_date TEXT DEFAULT NULL;")
conn.commit()
conn.close()
