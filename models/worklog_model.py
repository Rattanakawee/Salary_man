from .database import get_connection

def create_worklog_table():
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS work_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
        employee_code TEXT NOT NULL,
        clock_in TEXT,
        clock_out TEXT,
        project TEXT,
        normal_hours REAL DEFAULT 0.0,
        ot_hours REAL DEFAULT 0.0,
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
        INSERT INTO work_logs (
            employee_code, clock_in, clock_out, project,
            normal_hours, ot_hours
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """, (
            data["employee_code"],
            data["clock_in"],
            data["clock_out"],
            data["project"],
            data.get("normal_hours", 0.0),
            data.get("ot_hours", 0.0)
        ))
    conn.commit()
    conn.close()

def get_worklogs_by_employee(employee_code):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        SELECT id, employee_code, clock_in, clock_out, project, normal_hours, ot_hours
        FROM work_logs
        WHERE employee_code = ?
        ORDER BY clock_in ASC
    """, (employee_code,))
    rows = c.fetchall()
    conn.close()

    return [
        {
            "id": row[0],  # ✅ เพิ่ม id
            "employee_code": row[1],
            "clock_in": row[2],
            "clock_out": row[3],
            "project": row[4],
            "normal_hours": row[5],
            "ot_hours": row[6]
        }
        for row in rows
    ]

def update_work_log(log_id, data):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        UPDATE work_logs
        SET clock_in = ?, clock_out = ?, project = ?, normal_hours = ?, ot_hours = ?
        WHERE id = ?
    """, (
        data["clock_in"],
        data["clock_out"],
        data["project"],
        data.get("normal_hours", 0.0),
        data.get("ot_hours", 0.0),
        log_id
    ))
    conn.commit()
    conn.close()

def delete_work_log_by_id(log_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM work_logs WHERE id = ?", (log_id,))
    conn.commit()
    conn.close()


