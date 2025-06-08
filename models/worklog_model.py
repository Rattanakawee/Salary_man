from .database import get_connection

def create_worklog_table():
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS work_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_code TEXT NOT NULL,
        clock_in TEXT NOT NULL,
        clock_out TEXT,
        project TEXT,
        FOREIGN KEY (employee_code) REFERENCES employees(emp_code)
    );
    """)

    c.execute("""
    CREATE INDEX IF NOT EXISTS idx_worklog_employee_code 
    ON work_logs(employee_code);
    """)
    
    conn.commit()
    conn.close()
