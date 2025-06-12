import tkinter as tk
from tkinter import messagebox, ttk
from models.employee_model import add_employee, get_all_employees  # make sure this function is defined

def open_employee_form(master):
    win = tk.Toplevel(master)
    win.title("เพิ่มข้อมูลพนักงาน")
    win.geometry("800x450")  # wider to accommodate the table on the right

    # === Left Form Frame ===
    form_frame = tk.Frame(win)
    form_frame.pack(side="left", fill="both", expand=False, padx=10, pady=10)

    fields = {
        "รหัสพนักงาน": tk.StringVar(),
        "ชื่อ-นามสกุล": tk.StringVar(),
        "ตำแหน่ง": tk.StringVar(),
        "โครงการ": tk.StringVar(),
        "วันที่เริ่มงาน (YYYY-MM-DD)": tk.StringVar(),
        "ประเภทการจ้าง (รายเดือน/รายวัน)": tk.StringVar(),
        "เงินเดือน": tk.DoubleVar(),
        "วันเกิด (YYYY-MM-DD)": tk.StringVar(),
        "เพศ (ชาย/หญิง/อื่นๆ)": tk.StringVar()
    }

    row = 0
    for label, var in fields.items():
        tk.Label(form_frame, text=label).grid(row=row, column=0, sticky="e", padx=5, pady=3)
        tk.Entry(form_frame, textvariable=var).grid(row=row, column=1, padx=5, pady=3)
        row += 1

    def save():
        try:
            data = {k: v.get() for k, v in fields.items()}
            add_employee(data)
            messagebox.showinfo("สำเร็จ", "เพิ่มข้อมูลพนักงานแล้ว")
            update_table()  # refresh the table
            for var in fields.values(): var.set("")  # clear form
        except Exception as e:
            messagebox.showerror("เกิดข้อผิดพลาด", str(e))

    tk.Button(form_frame, text="บันทึก", command=save).grid(row=row, column=0, columnspan=2, pady=10)

    # === Right Table Frame ===
    table_frame = tk.Frame(win)
    table_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)

    columns = ("รหัสพนักงาน", "ชื่อ-นามสกุล", "ตำแหน่ง", "โครงการ", "วันที่เริ่มงาน")

    tree = ttk.Treeview(table_frame, columns=columns, show="headings")
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=100)

    tree.pack(fill="both", expand=True)

    def update_table():
        # Clear current contents
        for row in tree.get_children():
            tree.delete(row)
        # Insert new data
        try:
            employee_list = get_all_employees()  # You must implement this in your employee_model
            for emp in employee_list:
                tree.insert("", "end", values=(emp["รหัสพนักงาน"], emp["ชื่อ-นามสกุล"], emp["ตำแหน่ง"], emp["โครงการ"], emp["วันที่เริ่มงาน"]))
        except Exception as e:
            messagebox.showerror("Error loading data", str(e))

    update_table()
