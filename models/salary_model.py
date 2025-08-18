from .database import get_connection
import sqlite3

def create_salary_record():
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS salary_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_code TEXT NOT NULL,       
        period_start TEXT NOT NULL,        
        period_end TEXT NOT NULL,          
        payment_date TEXT NOT NULL,        

        basic_salary REAL DEFAULT 0.0,     
        ot_hours REAL DEFAULT 0.0,         
        ot_rate REAL DEFAULT 0.0,          
        ot_amount REAL DEFAULT 0.0,        

        allowance REAL DEFAULT 0.0,        
        social_security REAL DEFAULT 0.0,  
        loan_deduction REAL DEFAULT 0.0,   
        other_deduction REAL DEFAULT 0.0,  
        tax_deduction REAL DEFAULT 0.0,    

        net_salary REAL DEFAULT 0.0,       
        remarks TEXT,                      

        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (employee_code) REFERENCES employees(emp_code)
    )
    """)
    conn.commit()
    conn.close()


SALARY_FIELDS = [
    "period_start", "period_end", "payment_date",
    "basic_salary", "ot_hours", "ot_rate", "ot_amount",
    "allowance", "social_security", "loan_deduction",
    "other_deduction", "tax_deduction", "net_salary", "remarks"
]

# ------------------------------
# Add salary record (insert all fields)
# ------------------------------
def add_salary_record(data):
    conn = get_connection()
    c = conn.cursor()

    fields = ["employee_code"] + SALARY_FIELDS
    placeholders = ", ".join(["?"] * len(fields))
    values = [data.get("employee_code", "")] + [data.get(f, "") for f in SALARY_FIELDS]

    c.execute(f"INSERT INTO salary_records ({', '.join(fields)}) VALUES ({placeholders})", values)
    conn.commit()
    conn.close()


# update_salary_record: รองรับการเรียกแบบเดิม (id, allowance, loan, other, net)
def update_salary_record(record_id, allowance=None, loan_deduction=None, other_deduction=None, net_salary=None):
    conn = get_connection()
    c = conn.cursor()

    fields = []
    values = []

    if allowance is not None:
        fields.append("allowance=?")
        values.append(allowance)
    if loan_deduction is not None:
        fields.append("loan_deduction=?")
        values.append(loan_deduction)
    if other_deduction is not None:
        fields.append("other_deduction=?")
        values.append(other_deduction)
    if net_salary is not None:
        fields.append("net_salary=?")
        values.append(net_salary)

    if not fields:
        conn.close()
        return  # ไม่มี field ให้ update

    values.append(record_id)
    sql = f"UPDATE salary_records SET {', '.join(fields)} WHERE id=?"
    c.execute(sql, values)
    conn.commit()
    conn.close()



def delete_salary_record(record_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM salary_records WHERE id=?", (record_id,))
    conn.commit()
    conn.close()


def get_salary_records_by_period(period_start, period_end):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        SELECT * FROM salary_records
        WHERE period_start=? AND period_end=?
    """, (period_start, period_end))
    rows = c.fetchall()
    conn.close()
    return rows


def get_salary_records_by_payment_date(payment_date):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        SELECT id, employee_code, period_start, period_end, payment_date,
               basic_salary, ot_hours, ot_rate, ot_amount,
               allowance, social_security, loan_deduction,
               other_deduction, tax_deduction, net_salary, remarks
        FROM salary_records
        WHERE payment_date=?
    """, (payment_date,))
    rows = c.fetchall()
    conn.close()
    return rows


def get_salary_record_by_emp_and_payment(employee_code, payment_date):
    conn = get_connection()
    conn.row_factory = sqlite3.Row  # เพิ่มบรรทัดนี้
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM salary_records
        WHERE employee_code = ? AND payment_date = ?
    """, (employee_code, payment_date))
    row = cursor.fetchone()
    conn.close()
    # ป้องกัน row เป็น None
    return row if row else None
