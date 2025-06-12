# init_db.py
from employee_model import create_employee_table
from worklog_model import create_worklog_table

def init_db():
    create_employee_table()
    create_worklog_table()

if __name__ == "__main__":
    init_db()
