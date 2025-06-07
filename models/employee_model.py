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
        gender TEXT CHECK (gender IN ('ชาย', 'หญิง', 'อื่นๆ'))
    );
    """)
    conn.commit()
    conn.close()
