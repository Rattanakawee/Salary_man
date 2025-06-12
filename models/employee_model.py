from .database import get_connection
import sqlite3

def create_employee_table():
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS employees (
        emp_code TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        position TEXT,
        project TEXT,
        start_date TEXT NOT NULL,
        employment_type TEXT CHECK (employment_type IN ('รายเดือน', 'รายวัน')),
        salary REAL NOT NULL,
        birth_date TEXT,
        gender TEXT CHECK (gender IN ('ชาย', 'หญิง', 'อื่นๆ'))
    );
    """)
    conn.commit()
    conn.close()

def add_employee(data):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        INSERT INTO employees (
            emp_code, name, position, project,
            start_date, employment_type,
            salary, birth_date, gender
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["รหัสพนักงาน"],
        data["ชื่อ-นามสกุล"],
        data["ตำแหน่ง"],
        data["โครงการ"],
        data["วันที่เริ่มงาน (YYYY-MM-DD)"],
        data["ประเภทการจ้าง (รายเดือน/รายวัน)"],
        data["เงินเดือน"],
        data["วันเกิด (YYYY-MM-DD)"],
        data["เพศ (ชาย/หญิง/อื่นๆ)"]
    ))
    conn.commit()
    conn.close()

def get_all_employees():
    with sqlite3.connect("your_database.db") as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, position, project, start_date FROM employees")
        rows = cursor.fetchall()

    return [
        {"รหัสพนักงาน": row[0], "ชื่อ-นามสกุล": row[1], "ตำแหน่ง": row[2], "โครงการ": row[3], "วันที่เริ่มงาน": row[4]}
        for row in rows
    ]


