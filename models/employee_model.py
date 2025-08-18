import sqlite3
from .database import get_connection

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
        gender TEXT CHECK (gender IN ('ชาย', 'หญิง', 'อื่นๆ')),
        bank_account_number TEXT,
        bank_name TEXT,
        EOS_date TEXT DEFAULT NULL
    );
    """)
    conn.commit()
    conn.close()

def delete_employee(emp_code):
    conn = get_connection()
    c = conn.cursor()
    try:
        c.execute("DELETE FROM employees WHERE emp_code = ?", (emp_code,))
        if c.rowcount == 0:
            raise ValueError(f"ไม่พบรหัสพนักงาน '{emp_code}' ในระบบ")
        conn.commit()
    except Exception as e:
        raise RuntimeError(f"Error deleting employee: {e}")
    finally:
        conn.close()

def add_employee(data):
    conn = get_connection()
    c = conn.cursor()
    try:
        c.execute("""
            INSERT INTO employees (
                emp_code, name, position, project,
                start_date, employment_type,
                salary, birth_date, gender,
                bank_account_number, bank_name, EOS_date
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data["รหัสพนักงาน"],
            data["ชื่อ-นามสกุล"],
            data["ตำแหน่ง"],
            data["โครงการ"],
            data["วันที่เริ่มงาน (YYYY-MM-DD)"],
            data["ประเภทการจ้าง (รายเดือน/รายวัน)"],
            float(data["เงินเดือน"]),
            data["วันเกิด (YYYY-MM-DD)"],
            data["เพศ (ชาย/หญิง/อื่นๆ)"],
            data.get("เลขที่บัญชีธนาคาร", "").strip() or None, # Explicitly nullable
            data.get("ชื่อธนาคาร", "").strip() or None, # Explicitly nullable
            data.get("วันที่ออก (YYYY-MM-DD)", "").strip() or None
        ))
        conn.commit()
    except sqlite3.IntegrityError:
        raise ValueError(f"รหัสพนักงาน '{data['รหัสพนักงาน']}' มีอยู่แล้วในระบบ")
    except Exception as e:
        raise RuntimeError(f"เกิดข้อผิดพลาด: {e}")
    finally:
        conn.close()

def update_employee(emp_code, data):
    conn = get_connection()
    c = conn.cursor()
    try:
        c.execute("""
            UPDATE employees
            SET name=?, position=?, project=?, start_date=?, employment_type=?,
                salary=?, birth_date=?, gender=?, bank_account_number=?, bank_name=?, EOS_date=?
            WHERE emp_code=?
        """, (
            data["ชื่อ-นามสกุล"],
            data["ตำแหน่ง"],
            data["โครงการ"],
            data["วันที่เริ่มงาน (YYYY-MM-DD)"],
            data["ประเภทการจ้าง (รายเดือน/รายวัน)"],
            float(data["เงินเดือน"]) if data["เงินเดือน"] else 0.0,
            data["วันเกิด (YYYY-MM-DD)"],
            data["เพศ (ชาย/หญิง/อื่นๆ)"],
            data.get("เลขที่บัญชีธนาคาร", "").strip() or None, # Explicitly nullable
            data.get("ชื่อธนาคาร", "").strip() or None, # Explicitly nullable
            data.get("วันที่ออก (YYYY-MM-DD)", "").strip() or None,
            emp_code
        ))
        conn.commit()
    except Exception as e:
        raise RuntimeError(f"Error updating employee: {e}")
    finally:
        conn.close()

def get_all_employees():
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        SELECT *
        FROM employees
        ORDER BY start_date DESC
    """)
    rows = c.fetchall()
    conn.close()

    return [
        {
            "รหัสพนักงาน": row[0],
            "ชื่อ-นามสกุล": row[1],
            "ตำแหน่ง": row[2],
            "โครงการ": row[3],
            "วันที่เริ่มงาน": row[4],
            "ประเภทการจ้าง": row[5],
            "เงินเดือน": row[6],
            "วันเกิด": row[7],
            "เพศ": row[8],
            "เลขที่บัญชีธนาคาร": row[9] if len(row) > 9 else "",
            "ชื่อธนาคาร": row[10] if len(row) > 10 else "",
            "วันที่ออก": row[11] if len(row) > 11 else ""
        }
        for row in rows
    ]

def get_employee_by_code(emp_code: str):
    """
    ดึงข้อมูลพนักงานเพียงคนเดียวตามรหัสพนักงาน
    คืนค่าเป็น dict หรือ None ถ้าไม่พบ
    """
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        SELECT *
        FROM employees
        WHERE emp_code = ?
        LIMIT 1
    """, (emp_code,))
    row = c.fetchone()
    conn.close()

    if row:
        return {
            "รหัสพนักงาน": row[0],
            "ชื่อ-นามสกุล": row[1],
            "ตำแหน่ง": row[2],
            "โครงการ": row[3],
            "วันที่เริ่มงาน": row[4],
            "ประเภทการจ้าง": row[5],
            "เงินเดือน": row[6],
            "วันเกิด": row[7],
            "เพศ": row[8],
            "เลขที่บัญชีธนาคาร": row[9] if len(row) > 9 else "",
            "ชื่อธนาคาร": row[10] if len(row) > 10 else "",
            "วันที่ออก": row[11] if len(row) > 11 else ""
        }
    else:
        return None
