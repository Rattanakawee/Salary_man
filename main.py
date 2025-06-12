import tkinter as tk
from forms.employee_form import open_employee_form
from models.employee_model import create_employee_table
from models.worklog_model import create_worklog_table

def main():
    # สร้างตารางในฐานข้อมูล (ถ้ายังไม่มี)
    create_employee_table()
    create_worklog_table()

    # เริ่มต้น GUI
    root = tk.Tk()
    root.title("ระบบจัดการเงินเดือน")
    root.geometry("800x400")

    tk.Label(root, text="ระบบจัดการเงินเดือน", font=("Arial", 16)).pack(pady=20)

    tk.Button(root, text="เพิ่มพนักงาน", width=20, command=lambda: open_employee_form(root)).pack(pady=10)

    root.mainloop()

if __name__ == "__main__":
    main()
