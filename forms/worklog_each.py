from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QComboBox, QTableWidget,
    QTableWidgetItem, QMessageBox
)
from PySide6.QtCore import Qt
from datetime import datetime
from models.worklog_model import get_worklogs_by_employee
from models.employee_model import get_all_employees

class WorklogSummaryForm(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("สรุปเวลาทำงานพนักงาน")
        self.resize(800, 500)

        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("รหัสพนักงาน"))

        self.employee_dropdown = QComboBox()
        layout.addWidget(self.employee_dropdown)

        # Table with 4 columns
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["วันที่", "เวลาเข้า", "เวลาออก", "จำนวนชั่วโมงทำงาน"])
        self.table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.table)

        # Load employees into dropdown
        self.employee_map = {}
        self.load_employees()

        # Connect selection change to update
        self.employee_dropdown.currentIndexChanged.connect(self.update_table)

    def load_employees(self):
        employees = get_all_employees()
        self.employee_map = {emp["รหัสพนักงาน"]: emp for emp in employees}
        self.employee_dropdown.addItems(self.employee_map.keys())

    def calculate_work_hours(self, clock_in_str, clock_out_str):
        fmt = "%Y-%m-%d %H:%M"
        try:
            clock_in = datetime.strptime(clock_in_str, fmt)
            clock_out = datetime.strptime(clock_out_str, fmt)
        except Exception:
            return 0.0

        work_start = clock_in.replace(hour=8, minute=0, second=0, microsecond=0)
        work_end = clock_in.replace(hour=17, minute=0, second=0, microsecond=0)

        if clock_in < work_start:
            clock_in = work_start
        if clock_out > work_end:
            clock_out = work_end

        worked = clock_out - clock_in
        total_hours = worked.total_seconds() / 3600
        if total_hours > 1:
            total_hours -= 1
        return max(total_hours, 0)

    def update_table(self):
        code = self.employee_dropdown.currentText()
        if not code:
            return

        try:
            worklogs = get_worklogs_by_employee(code)
            logs_by_date = {}
            for log in worklogs:
                date_str = log["clock_in"][:10]
                logs_by_date.setdefault(date_str, []).append(log)

            self.table.setRowCount(0)  # clear table

            for date, logs in sorted(logs_by_date.items()):
                total_hours = 0.0
                for log in logs:
                    if log["clock_out"]:
                        total_hours += self.calculate_work_hours(log["clock_in"], log["clock_out"])

                first_log = logs[0]
                clock_in = first_log["clock_in"][11:]  # HH:MM
                clock_out = first_log["clock_out"][11:] if first_log["clock_out"] else "-"

                row = self.table.rowCount()
                self.table.insertRow(row)

                self.table.setItem(row, 0, QTableWidgetItem(date))
                self.table.setItem(row, 1, QTableWidgetItem(clock_in))
                self.table.setItem(row, 2, QTableWidgetItem(clock_out))
                self.table.setItem(row, 3, QTableWidgetItem(f"{total_hours:.2f}"))

        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

# To open this dialog in your main app:
# dlg = WorklogSummaryForm(parent)
# dlg.exec()
