from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QComboBox, QMessageBox, QFormLayout, QLineEdit,
    QPushButton, QGroupBox
)
from PySide6.QtCore import Qt
import html

from models.employee_model import get_all_employees
from models.salary_model import get_salary_record_by_emp_and_payment, update_salary_record
from models.database import get_connection

# ------------------ Payslip Widget ------------------
class PayslipWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Payslip Viewer")
        self.resize(600, 500)

        self.salary_record = None
        self.employee = None

        main_layout = QVBoxLayout(self)

        # Dropdowns
        dropdown_layout = QHBoxLayout()
        main_layout.addLayout(dropdown_layout)
        dropdown_layout.addWidget(QLabel("วันที่จ่ายเงิน:"))
        self.payment_date_cb = QComboBox()
        dropdown_layout.addWidget(self.payment_date_cb)
        dropdown_layout.addWidget(QLabel("พนักงาน:"))
        self.employee_cb = QComboBox()
        dropdown_layout.addWidget(self.employee_cb)

        # Payslip details
        self.payslip_group = QGroupBox("รายละเอียดเงินเดือน")
        main_layout.addWidget(self.payslip_group)
        form_layout = QFormLayout()
        self.payslip_group.setLayout(form_layout)

        self.name_label = QLabel()
        self.position_label = QLabel()
        self.employment_type_label = QLabel()
        self.period_label = QLabel()
        self.payment_date_label = QLabel()
        self.basic_salary_label = QLabel()
        self.ot_hours_label = QLabel()
        self.ot_amount_label = QLabel()
        self.allowance_edit = QLineEdit()
        self.loan_deduction_edit = QLineEdit()
        self.other_deduction_edit = QLineEdit()
        self.social_security_label = QLabel()
        self.tax_deduction_label = QLabel()
        self.net_salary_label = QLabel()

        form_layout.addRow("ชื่อ-นามสกุล:", self.name_label)
        form_layout.addRow("ตำแหน่ง:", self.position_label)
        form_layout.addRow("ประเภทการจ้าง:", self.employment_type_label)
        form_layout.addRow("รอบเงินเดือน:", self.period_label)
        form_layout.addRow("วันที่จ่ายเงิน:", self.payment_date_label)
        form_layout.addRow("เงินเดือนพื้นฐาน:", self.basic_salary_label)
        form_layout.addRow("ชั่วโมง OT:", self.ot_hours_label)
        form_layout.addRow("ค่าแรง OT:", self.ot_amount_label)
        form_layout.addRow("เบี้ยเลี้ยง (Allowance):", self.allowance_edit)
        form_layout.addRow("หักสินเชื่อ:", self.loan_deduction_edit)
        form_layout.addRow("หักอื่น ๆ:", self.other_deduction_edit)
        form_layout.addRow("ประกันสังคม(ยังไม่หัก):", self.social_security_label)
        form_layout.addRow("ภาษี:", self.tax_deduction_label)
        form_layout.addRow("เงินสุทธิ:", self.net_salary_label)

        # Buttons
        button_layout = QHBoxLayout()
        main_layout.addLayout(button_layout)
        self.save_btn = QPushButton("บันทึกข้อมูล")
        self.html_btn = QPushButton("บันทึก HTML")
        button_layout.addWidget(self.html_btn)
        button_layout.addWidget(self.save_btn)

        # Signals
        self.payment_date_cb.currentTextChanged.connect(self.on_payment_date_changed)
        self.employee_cb.currentTextChanged.connect(self.on_employee_changed)
        self.save_btn.clicked.connect(self.on_save)
        self.html_btn.clicked.connect(self.on_save_html)

        self.load_payment_dates()

    # ----------------------------------
    # Load payment dates (ยังใช้ SQL ตรง ๆ)
    # ----------------------------------
    def load_payment_dates(self):        
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT DISTINCT payment_date FROM salary_records ORDER BY payment_date DESC")
        dates = [row[0] for row in c.fetchall()]
        conn.close()
        self.payment_date_cb.clear()
        self.payment_date_cb.addItems(dates)
        if dates:
            self.payment_date_cb.setCurrentIndex(0)

    def on_payment_date_changed(self, payment_date):
        if not payment_date:
            return
        employees = get_all_employees()  # ใช้ฟังก์ชันจาก employee_model
        filtered = [(e["รหัสพนักงาน"], f"{e['รหัสพนักงาน']} - {e['ชื่อ-นามสกุล']}") 
                    for e in employees]
        self.employee_cb.clear()
        for emp_code, display in filtered:
            self.employee_cb.addItem(display, emp_code)
        if filtered:
            self.employee_cb.setCurrentIndex(0)
        else:
            self.clear_payslip()

    def on_employee_changed(self, _):
        emp_code = self.employee_cb.currentData()
        payment_date = self.payment_date_cb.currentText()
        if not emp_code or not payment_date:
            self.clear_payslip()
            return
        self.load_payslip(emp_code, payment_date)

    def clear_payslip(self):
        self.salary_record = None
        self.employee = None
        for widget in [
            self.name_label, self.position_label, self.employment_type_label,
            self.period_label, self.payment_date_label, self.basic_salary_label,
            self.ot_hours_label, self.ot_amount_label, self.social_security_label,
            self.tax_deduction_label, self.net_salary_label
        ]:
            widget.setText("")
        self.allowance_edit.clear()
        self.loan_deduction_edit.clear()
        self.other_deduction_edit.clear()

    def load_payslip(self, emp_code, payment_date):
        self.salary_record = get_salary_record_by_emp_and_payment(emp_code, payment_date)  # ใช้ salary_model
        self.employee = next((e for e in get_all_employees() if e["รหัสพนักงาน"] == emp_code), None)

        if not self.salary_record or not self.employee:
            QMessageBox.warning(self, "ข้อมูลไม่ครบ", "ไม่พบข้อมูลเงินเดือนหรือข้อมูลพนักงาน")
            self.clear_payslip()
            return

        self.name_label.setText(self.employee['ชื่อ-นามสกุล'])
        self.position_label.setText(self.employee.get('ตำแหน่ง', ''))
        self.employment_type_label.setText(self.employee.get('ประเภทการจ้าง', ''))
        self.period_label.setText(f"{self.salary_record['period_start']} ถึง {self.salary_record['period_end']}")
        self.payment_date_label.setText(payment_date)
        self.basic_salary_label.setText(f"{self.salary_record['basic_salary']:.2f}")
        self.ot_hours_label.setText(f"{self.salary_record['ot_hours']:.2f}")
        self.ot_amount_label.setText(f"{self.salary_record['ot_amount']:.2f}")
        self.allowance_edit.setText(f"{self.salary_record['allowance']:.2f}")
        self.loan_deduction_edit.setText(f"{self.salary_record['loan_deduction']:.2f}")
        self.other_deduction_edit.setText(f"{self.salary_record['other_deduction']:.2f}")
        self.social_security_label.setText(f"{self.salary_record['social_security']:.2f}")
        self.tax_deduction_label.setText(f"{self.salary_record['tax_deduction']:.2f}")
        self.net_salary_label.setText(f"{self.salary_record['net_salary']:.2f}")

    def on_save(self):
        if not self.salary_record:
            QMessageBox.warning(self, "ไม่มีข้อมูล", "ไม่มีข้อมูลให้บันทึก")
            return
        try:
            allowance = float(self.allowance_edit.text())
            loan_deduction = float(self.loan_deduction_edit.text())
            other_deduction = float(self.other_deduction_edit.text())
        except ValueError:
            QMessageBox.warning(self, "ข้อมูลไม่ถูกต้อง", "กรุณากรอกตัวเลขในช่องเบี้ยเลี้ยงและหักเงินให้ถูกต้อง")
            return

        basic_salary = self.salary_record['basic_salary']
        ot_amount = self.salary_record['ot_amount']
        social_security = self.salary_record['social_security']
        tax_deduction = self.salary_record['tax_deduction']

        net_salary = basic_salary + ot_amount + allowance - (loan_deduction + other_deduction + tax_deduction)
        net_salary = round(net_salary, 2)

        update_salary_record(self.salary_record['id'], allowance, loan_deduction, other_deduction, net_salary)  # salary_model

        self.net_salary_label.setText(f"{net_salary:.2f}")
        QMessageBox.information(self, "สำเร็จ", "บันทึกข้อมูลเรียบร้อยแล้ว")

    def on_save_html(self):
        QMessageBox.information(self, "ยังไม่ได้ implement", "ฟังก์ชัน HTML สามารถเรียกต่อจากโค้ดเดิมได้")
