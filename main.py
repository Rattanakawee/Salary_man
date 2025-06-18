from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QPushButton, QLabel, QMessageBox, QDialog
)
from forms.employee_form import EmployeeForm  # assume converted to QDialog class
from forms.worklog_form import WorklogForm
from forms.worklog_each import WorklogSummaryForm  # assume also converted
from models.employee_model import create_employee_table
from models.worklog_model import create_worklog_table


def main():
    create_employee_table()
    create_worklog_table()

    app = QApplication([])

    window = QWidget()
    window.setWindowTitle("ระบบจัดการเงินเดือน")
    window.resize(800, 400)

    layout = QVBoxLayout(window)

    label = QLabel("ระบบจัดการเงินเดือน")
    label.setStyleSheet("font-size: 16pt; font-weight: bold;")
    layout.addWidget(label)

    # Open Employee Form
    def open_employee():
        dlg = EmployeeForm(window)  # create dialog
        if dlg.exec() == QDialog.Accepted:
            QMessageBox.information(window, "สำเร็จ", "อัปเดตข้อมูลพนักงานแล้ว")
            # You can refresh data here if needed

    btn_employee = QPushButton("จัดการพนักงาน")
    btn_employee.clicked.connect(open_employee)
    layout.addWidget(btn_employee)

    # Open Worklog Form
    def open_worklog():
        dlg = WorklogForm(window)
        if dlg.exec() == QDialog.Accepted:
            QMessageBox.information(window, "สำเร็จ", "บันทึกเวลาเรียบร้อยแล้ว")
            # Refresh UI or do other actions here

    btn_worklog = QPushButton("บันทึกเวลา")
    btn_worklog.clicked.connect(open_worklog)
    layout.addWidget(btn_worklog)

    # Open Worklog Summary Form
    def open_worklog_summary():
        dlg = WorklogSummaryForm(window)
        dlg.exec()  # assuming no return needed or just wait for close

    btn_summary = QPushButton("ดูเวลา")
    btn_summary.clicked.connect(open_worklog_summary)
    layout.addWidget(btn_summary)

    # Exit button
    btn_exit = QPushButton("ปิดโปรแกรม")
    btn_exit.clicked.connect(window.close)
    layout.addWidget(btn_exit)

    window.show()
    app.exec()


if __name__ == "__main__":
    main()
