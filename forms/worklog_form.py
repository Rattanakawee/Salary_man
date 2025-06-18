from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QComboBox, QCheckBox, QMessageBox, QWidget, QSizePolicy
)
from PySide6.QtCore import Qt, QDateTime
from datetime import datetime
from models.employee_model import get_all_employees
from models.worklog_model import add_work_log

class WorklogForm(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("บันทึกเวลาทำงาน")
        self.resize(450, 400)

        layout = QVBoxLayout(self)

        # Today string
        self.today_str = datetime.now().strftime("%Y-%m-%d")

        # Today label (right aligned)
        today_label = QLabel(f"วันนี้: {self.today_str}")
        today_label.setAlignment(Qt.AlignRight)
        layout.addWidget(today_label)

        # Employee Code ComboBox
        layout.addWidget(QLabel("รหัสพนักงาน"))
        self.employee_combo = QComboBox()
        layout.addWidget(self.employee_combo)

        # Load employees
        self.employees = get_all_employees()
        self.employee_map = {emp["รหัสพนักงาน"]: emp for emp in self.employees}
        self.employee_combo.addItems(self.employee_map.keys())
        self.employee_combo.currentTextChanged.connect(self.on_employee_select)

        # Use Today checkbox
        self.use_today_cb = QCheckBox("ใช้วันที่วันนี้")
        self.use_today_cb.setChecked(True)
        self.use_today_cb.stateChanged.connect(self.toggle_today)
        layout.addWidget(self.use_today_cb)

        # Clock In Inputs
        layout.addWidget(QLabel("เวลาเข้า"))

        self.clockin_date = QLineEdit(self.today_str)
        self.clockin_time = QLineEdit()
        layout.addWidget(self.clockin_date)
        layout.addWidget(self.clockin_time)

        # Clock Out Inputs
        layout.addWidget(QLabel("เวลาออก"))

        self.clockout_date = QLineEdit(self.today_str)
        self.clockout_time = QLineEdit()
        layout.addWidget(self.clockout_date)
        layout.addWidget(self.clockout_time)

        # Project Display (read-only)
        layout.addWidget(QLabel("โครงการ"))
        self.project_entry = QLineEdit()
        self.project_entry.setReadOnly(True)
        layout.addWidget(self.project_entry)

        # Buttons
        self.save_btn = QPushButton("บันทึก")
        self.save_btn.clicked.connect(self.save)
        layout.addWidget(self.save_btn)

        # Initialize states
        self.toggle_today()
        self.on_employee_select(self.employee_combo.currentText())

    def on_employee_select(self, code):
        if code in self.employee_map:
            self.project_entry.setText(self.employee_map[code].get("โครงการ", ""))
        else:
            self.project_entry.clear()

    def toggle_today(self):
        use_today = self.use_today_cb.isChecked()
        self.clockin_date.setReadOnly(use_today)
        self.clockout_date.setReadOnly(use_today)

        if use_today:
            self.clockin_date.setText(self.today_str)
            self.clockout_date.setText(self.today_str)


    def save(self):
        code = self.employee_combo.currentText()
        clockin_date = self.clockin_date.text().strip()
        clockin_time = self.clockin_time.text().strip()
        clockout_date = self.clockout_date.text().strip()
        clockout_time = self.clockout_time.text().strip()

        if not code:
            QMessageBox.warning(self, "ขาดข้อมูล", "กรุณาเลือกรหัสพนักงาน")
            return
        if not clockin_time:
            QMessageBox.warning(self, "ขาดข้อมูล", "กรุณากรอกเวลาเข้า")
            return

        clock_in = f"{clockin_date} {clockin_time}"
        clock_out = f"{clockout_date} {clockout_time}" if clockout_time else None

        try:
            add_work_log({
                "employee_code": code,
                "clock_in": clock_in,
                "clock_out": clock_out,
                "project": self.project_entry.text()
            })
            self.accept()  # Just accept without showing QMessageBox
        except Exception as e:
            QMessageBox.critical(self, "ผิดพลาด", str(e))

