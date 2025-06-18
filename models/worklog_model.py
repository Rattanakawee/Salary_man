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

def add_work_log(data):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        INSERT INTO work_logs (employee_code, clock_in, clock_out, project)
        VALUES (?, ?, ?, ?)
        """, (
            data["employee_code"],
            data["clock_in"],
            data["clock_out"],
            data["project"]
        ))
    conn.commit()
    conn.close()

def get_worklogs_by_employee(employee_code):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        SELECT employee_code, clock_in, clock_out, project
        FROM work_logs
        WHERE employee_code = ?
        ORDER BY clock_in ASC
    """, (employee_code,))
    rows = c.fetchall()
    conn.close()

    return [
        {
            "employee_code": row[0],
            "clock_in": row[1],
            "clock_out": row[2],
            "project": row[3]
        }
        for row in rows
    ]
