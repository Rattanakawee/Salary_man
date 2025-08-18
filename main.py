from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QPushButton, QLabel, QMessageBox, QDialog, QHBoxLayout, QDateEdit, QFrame, QCalendarWidget, QDialogButtonBox
)
from PySide6.QtCore import QDate, Qt

from forms.employee_form import EmployeeForm
from forms.worklog_form import WorklogForm
from forms.worklog_each import WorklogSummaryForm
from forms.salary_report import generate_payroll_report
from models.employee_model import create_employee_table
from models.worklog_model import create_worklog_table
from models.salary_model import create_salary_record
from services.calculate_salary import generate_salary_records
from forms._payslip import PayslipWidget  # import widget ใหม่
from services.issuePayslip import export_all_payslips, create_payslip_pdf

# === ตรวจสอบ QApplication instance ก่อนสร้าง ===
app = QApplication.instance()
if not app:
    app = QApplication([])

# === Global stylesheet ===
app.setStyleSheet("""
QPushButton {
    background-color: #b35998;   
    color: white;
    border-radius: 10px;
    padding: 8px 16px;
    font-size: 12pt;
}
QPushButton:hover {
    background-color: #4a69ad;   /* สีฟ้าอมม่วงเวลาชี้ */
}
QPushButton:pressed {
    background-color: #2d4373;   /* สีน้ำเงินเข้มเวลากด */
}
QLabel#titleLabel {
    font-size: 16pt;
    font-weight: bold;
}
QDateEdit {
    padding: 4px;
    font-size: 11pt;
}
""")

# === Dialogs เหมือนเดิม ===
class SalaryDateDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("เลือกช่วงเงินเดือน")
        self.resize(300, 200)

        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("วันที่เริ่ม"))
        self.start_date = QDateEdit(QDate.currentDate())
        self.start_date.setCalendarPopup(True)
        layout.addWidget(self.start_date)

        layout.addWidget(QLabel("วันที่สิ้นสุด"))
        self.end_date = QDateEdit(QDate.currentDate())
        self.end_date.setCalendarPopup(True)
        layout.addWidget(self.end_date)

        layout.addWidget(QLabel("วันที่จ่าย"))
        self.pay_date = QDateEdit(QDate.currentDate())
        self.pay_date.setCalendarPopup(True)
        layout.addWidget(self.pay_date)

        btn_layout = QHBoxLayout()
        btn_ok = QPushButton("ตกลง")
        btn_cancel = QPushButton("ยกเลิก")
        btn_layout.addWidget(btn_ok)
        btn_layout.addWidget(btn_cancel)
        layout.addLayout(btn_layout)

        btn_ok.clicked.connect(self.accept)
        btn_cancel.clicked.connect(self.reject)

    def get_dates(self):
        return (
            self.start_date.date().toString("yyyy-MM-dd"),
            self.end_date.date().toString("yyyy-MM-dd"),
            self.pay_date.date().toString("yyyy-MM-dd")
        )

class SalaryReportDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("เลือกวันที่จ่าย YYYY-MM-DD")
        self.resize(300, 100)

        layout = QVBoxLayout(self)
        row = QHBoxLayout()
        row.addWidget(QLabel("วันที่จ่าย"))
        self.pay_date = QDateEdit(QDate.currentDate())
        self.pay_date.setCalendarPopup(True)
        row.addWidget(self.pay_date)
        layout.addLayout(row)

        btn_layout = QHBoxLayout()
        btn_ok = QPushButton("ตกลง")
        btn_cancel = QPushButton("ยกเลิก")
        btn_layout.addWidget(btn_ok)
        btn_layout.addWidget(btn_cancel)
        layout.addLayout(btn_layout)

        btn_ok.clicked.connect(self.accept)
        btn_cancel.clicked.connect(self.reject)

    def get_dates(self):
        return self.pay_date.date().toString("yyyy-MM-dd")

def main():
    create_employee_table()
    create_worklog_table()
    create_salary_record()

    window = QWidget()
    window.setWindowTitle("ระบบจัดการเงินเดือน")
    window.resize(800, 400)

    # === Frameless และโปร่งเล็กน้อย ===
    window.setWindowFlags(Qt.Window | Qt.FramelessWindowHint)
    window.setAttribute(Qt.WA_TranslucentBackground)

    # === Container frame ภายใน สำหรับ background ทึบ + มุมโค้งมน ===
    container = QFrame(window)
    container.setStyleSheet("""
    QFrame {
        background-color: rgba(255, 255, 255, 0.95);  /* ทึบ 95% */
        border-radius: 15px;
    }
    """)
    container.setGeometry(0, 0, 800, 400)

    layout = QVBoxLayout(container)
    layout.setSpacing(10)

    # Header label
    label = QLabel("ระบบจัดการเงินเดือน")
    label.setObjectName("titleLabel")
    label.setAlignment(Qt.AlignmentFlag.AlignHCenter)
    layout.addWidget(label)
    layout.addSpacing(20)

    # === Buttons ===
    def open_employee():
        dlg = EmployeeForm(window)
        if dlg.exec() == QDialog.Accepted:
            QMessageBox.information(window, "สำเร็จ", "อัปเดตข้อมูลพนักงานแล้ว")

    btn_employee = QPushButton("จัดการพนักงาน")
    btn_employee.clicked.connect(open_employee)
    layout.addWidget(btn_employee)

    def open_worklog():
        dlg = WorklogForm(window)
        if dlg.exec() == QDialog.Accepted:
            QMessageBox.information(window, "สำเร็จ", "บันทึกเวลาเรียบร้อยแล้ว")

    btn_worklog = QPushButton("บันทึกเวลา")
    btn_worklog.clicked.connect(open_worklog)
    layout.addWidget(btn_worklog)

    def open_worklog_summary():
        dlg = WorklogSummaryForm(window)
        dlg.exec()

    btn_summary = QPushButton("ดูเวลา")
    btn_summary.clicked.connect(open_worklog_summary)
    layout.addWidget(btn_summary)

    def open_calculate_salary():
        dlg = SalaryDateDialog(window)
        if dlg.exec() == QDialog.Accepted:
            period_start, period_end, payment_date = dlg.get_dates()
            try:
                generate_salary_records(period_start=period_start, period_end=period_end, payment_date=payment_date)
                QMessageBox.information(window, "สำเร็จ", "คำนวณและบันทึกเงินเดือนแล้ว")
            except Exception as e:
                QMessageBox.critical(window, "ผิดพลาด", str(e))

    btn_calculate_salary = QPushButton("คำนวณเงินเดือน")
    btn_calculate_salary.clicked.connect(open_calculate_salary)
    layout.addWidget(btn_calculate_salary)

    def build_payrollReport():
        dlg = SalaryReportDialog(window)
        if dlg.exec() == QDialog.Accepted:
            payDate = dlg.get_dates()
            try:
                generate_payroll_report(payDate)
                print(f"{payDate}")
            except Exception as e:
                QMessageBox.critical(window, "error", str(e))

    btn_salaryReport = QPushButton("รายงานสรุปเงินเดือน")
    btn_salaryReport.clicked.connect(build_payrollReport)
    layout.addWidget(btn_salaryReport)    

    # === Payslip buttons ===
    payslip_layout = QHBoxLayout()
    layout.addLayout(payslip_layout)

    # ปุ่มบันทึก/แก้ไขเบี้ยเลี้ยงและหัก
    btn_payslip_edit = QPushButton("บันทึกรายการ เบี้ยเลี้ยง/หัก")
    def open_payslip_edit():
        dlg = QDialog(window)
        dlg.setWindowTitle("Payslip Editor")
        dlg.resize(650, 500)
        layout_dialog = QVBoxLayout(dlg)
        payslip_widget = PayslipWidget(dlg)
        layout_dialog.addWidget(payslip_widget)
        dlg.exec()  # Modal dialog

    btn_payslip_edit.clicked.connect(open_payslip_edit)
    payslip_layout.addWidget(btn_payslip_edit)

    # ปุ่มออก payslip แบบหมู่
    btn_payslip_issue = QPushButton("ออก Payslip (หมู่)")    
    payslip_layout.addWidget(btn_payslip_issue)

    def on_issue_payslip():
        dialog = QDialog()
        dialog.setWindowTitle("เลือกวันจ่ายเงิน")
        layout = QVBoxLayout(dialog)

        # Calendar widget
        calendar = QCalendarWidget()
        calendar.setSelectedDate(QDate.currentDate())  # default วันนี้
        layout.addWidget(calendar)

        # OK / Cancel ปุ่มมาตรฐาน
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        layout.addWidget(buttons)

        # event กดปุ่ม
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)

        if dialog.exec():  # ถ้า user กด OK
            payDate = calendar.selectedDate().toString("yyyy-MM-dd")
            try:
                export_all_payslips(payDate)
                QMessageBox.information(None, "สำเร็จ", f"ออก Payslip สำหรับ {payDate} เรียบร้อยแล้ว")
            except Exception as e:
                QMessageBox.critical(None, "ผิดพลาด", f"เกิดข้อผิดพลาด: {e}")

    btn_payslip_issue.clicked.connect(on_issue_payslip)

    # Exit button
    btn_exit = QPushButton("ปิดโปรแกรม")
    btn_exit.clicked.connect(window.close)
    layout.addWidget(btn_exit)

    window.show()
    app.exec()

if __name__ == "__main__":
    main()
