from datetime import datetime
from models.employee_model import get_all_employees
from models.worklog_model import get_worklogs_by_employee
from models.salary_model import add_salary_record, update_salary_record, get_salary_record_by_emp_and_payment

def calculate_ot_rate(employment_type, salary):
    if employment_type == "รายวัน":
        return (salary / 8) * 1.5
    elif employment_type == "รายเดือน":
        return (salary / 30 / 8) * 1.5
    return 0.0

def calculate_basic_salary(employment_type, salary, total_normal_hours):
    if employment_type == "รายวัน":
        return total_normal_hours * (salary / 8)
    elif employment_type == "รายเดือน":
        return total_normal_hours * (salary / 30 / 8)
    return 0.0

def generate_salary_records(period_start, period_end, payment_date):
    period_start = datetime.strptime(period_start, "%Y-%m-%d")
    period_end = datetime.strptime(period_end, "%Y-%m-%d").replace(hour=23, minute=59, second=59, microsecond=999999)

    employees = get_all_employees()

    for emp in employees:
        emp_code = emp["รหัสพนักงาน"]
        emp_type = emp["ประเภทการจ้าง"]
        salary = emp["เงินเดือน"]

        # ดึงชั่วโมงทำงาน
        worklogs = get_worklogs_by_employee(emp_code)
        worklogs = [
            {**w, "clock_in": datetime.strptime(w["clock_in"], "%Y-%m-%d %H:%M")}
            for w in worklogs
        ]

        total_normal_hours = sum(
            w["normal_hours"] for w in worklogs
            if period_start <= w["clock_in"] <= period_end
        )
        total_ot_hours = sum(
            w["ot_hours"] for w in worklogs
            if period_start <= w["clock_in"] <= period_end
        )

        ot_rate = calculate_ot_rate(emp_type, salary)
        ot_amount = total_ot_hours * ot_rate
        basic_salary = calculate_basic_salary(emp_type, salary, total_normal_hours)
        social_security = basic_salary * 0.05

        record_data = {
            "employee_code": emp_code,
            "period_start": period_start.strftime("%Y-%m-%d"),
            "period_end": period_end.strftime("%Y-%m-%d"),
            "payment_date": payment_date,
            "basic_salary": round(float(basic_salary), 2),
            "ot_hours": round(float(total_ot_hours), 2),
            "ot_rate": round(float(ot_rate), 2),
            "ot_amount": round(float(ot_amount), 2),
            "allowance": 0.0,
            "social_security": round(float(social_security), 2),
            "loan_deduction": 0.0,
            "other_deduction": 0.0,
            "tax_deduction": 0.0,
            "net_salary": round(float(basic_salary + ot_amount), 2),
            "remarks": ""
        }

        # ✅ กรอง field ที่เป็น 0.0 ออกไป (ยกเว้น field จำเป็น)
        filtered_record_data = {
            k: v for k, v in record_data.items()
            if not (isinstance(v, float) and v == 0.0 and k not in ("basic_salary", "ot_amount", "net_salary", "ot_hours", "ot_rate"))
        }

        # ✅ เช็คก่อนว่า record มีอยู่แล้วหรือยัง
        existing = get_salary_record_by_emp_and_payment(emp_code, payment_date)
        if existing:
            update_salary_record(existing["id"], filtered_record_data)
        else:
            add_salary_record(record_data)

    return True
