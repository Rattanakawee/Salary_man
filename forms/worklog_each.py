
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QComboBox, QTableWidget,
    QTableWidgetItem, QMessageBox, QPushButton, QHBoxLayout, QFileDialog, QFrame,  QSizePolicy, QLineEdit, QDateEdit
)
from PySide6.QtPrintSupport import QPrinter
from PySide6.QtGui import QTextDocument
from PySide6.QtCore import Qt, QDate
from datetime import datetime
from models.worklog_model import get_worklogs_by_employee, update_work_log
from models.employee_model import get_all_employees
import os

class WorklogSummaryForm(QDialog):
        
    def update_worklog_data(self):
        if self.selected_log_id is None:
            QMessageBox.warning(self, "คำเตือน", "กรุณาเลือกเรคคอร์ดจากตารางก่อน")
            return

        clock_in = self.clock_in_edit.text().strip()
        clock_out = self.clock_out_edit.text().strip()
        project = self.project_edit.text().strip()

        # คำนวณชั่วโมง
        normal_hours = self.calculate_work_hours(clock_in, clock_out)
        ot_hours = max(0.0, (datetime.strptime(clock_out, "%Y-%m-%d %H:%M") -
                             datetime.strptime(clock_in, "%Y-%m-%d %H:%M")).total_seconds() / 3600 - normal_hours - 1)

        data = {
            "clock_in": clock_in,
            "clock_out": clock_out,
            "project": project,
            "normal_hours": normal_hours,
            "ot_hours": ot_hours
        }

        try:
            update_work_log(self.selected_log_id, data)
            QMessageBox.information(self, "สำเร็จ", "อัปเดตข้อมูลสำเร็จแล้ว")
            self.update_table()
        except Exception as e:
            QMessageBox.critical(self, "ผิดพลาด", f"ไม่สามารถอัปเดตข้อมูลได้: {e}")

    def delete_worklog_data(self):
        if self.selected_log_id is None:
            QMessageBox.warning(self, "คำเตือน", "กรุณาเลือกเรคคอร์ดจากตารางก่อน")
            return

        ret = QMessageBox.question(
            self,
            "ยืนยันการลบ",
            "คุณแน่ใจว่าต้องการลบเรคคอร์ดนี้หรือไม่?",
            QMessageBox.Yes | QMessageBox.No
        )

        if ret == QMessageBox.Yes:
            try:
                from models.worklog_model import delete_work_log_by_id
                delete_work_log_by_id(self.selected_log_id)
                QMessageBox.information(self, "สำเร็จ", "ลบเรคคอร์ดเรียบร้อยแล้ว")
                self.selected_log_id = None
                self.date_label.setText("วันที่: -")
                self.clock_in_edit.clear()
                self.clock_out_edit.clear()
                self.project_edit.clear()
                self.update_table()
            except Exception as e:
                QMessageBox.critical(self, "ผิดพลาด", f"ไม่สามารถลบเรคคอร์ดได้: {e}")

    def load_selected_row(self, row, column):
            try:
                # Get hidden worklog_id stored in QTableWidgetItem's data
                worklogs = get_worklogs_by_employee(
                    self.employee_dropdown.currentText().split(' - ')[0]
                )
                log = worklogs[row]
                self.selected_log_id = log["id"]

                self.date_label.setText(f"วันที่: {log['clock_in'][:10]}")
                self.clock_in_edit.setText(log["clock_in"])
                self.clock_out_edit.setText(log["clock_out"] if log["clock_out"] else "")
                self.project_edit.setText(log["project"] if log["project"] else "")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"โหลดข้อมูลล้มเหลว: {e}")

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("สรุปเวลาทำงานพนักงาน")
        self.resize(900, 500)  # [แก้ไข] ขยายความกว้างให้พอสำหรับ 6 คอลัมน์

        layout = QVBoxLayout(self)
        employee_row = QHBoxLayout()
        
        code_label= QLabel("รหัสพนักงาน")
        code_label.setMaximumWidth(200)
        employee_row.addWidget(code_label)

        self.employee_dropdown = QComboBox()
        employee_row.addWidget(self.employee_dropdown)

        self.employee_name = QPushButton("ดูข้อมูลพนักงาน")
        self.employee_name.clicked.connect(self._reserved)
        employee_row.addWidget(self.employee_name)

        layout.addLayout(employee_row)

        # Date range row
        date_row = QHBoxLayout()

        start_label = QLabel("วันที่เริ่ม:")
        self.start_date_edit = QDateEdit()
        self.start_date_edit.setCalendarPopup(True)
        self.start_date_edit.setDate(QDate.currentDate().addMonths(-1))  # ค่าเริ่มต้นย้อนหลัง 1 เดือน
        date_row.addWidget(start_label)
        date_row.addWidget(self.start_date_edit)

        end_label = QLabel("วันที่สิ้นสุด:")
        self.end_date_edit = QDateEdit()
        self.end_date_edit.setCalendarPopup(True)
        self.end_date_edit.setDate(QDate.currentDate())  # ค่าเริ่มต้นวันนี้
        date_row.addWidget(end_label)
        date_row.addWidget(self.end_date_edit)

        # ปุ่มกรอง
        self.filter_btn = QPushButton("กรองข้อมูล")
        self.filter_btn.clicked.connect(self.update_table)
        date_row.addWidget(self.filter_btn)

        layout.addLayout(date_row)

        # Table with 6 columns [แก้ไข] เพิ่ม column project, normal_hours, ot_hours
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels([
            "วันที่", "เวลาเข้า", "เวลาออก", "โครงการ", "ชั่วโมงปกติ", "ชั่วโมง OT"
        ])
        self.table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.table)

                # แสดงและแก้ไขข้อมูลของแต่ละแถว
        self.selected_log_id = None  # ใช้อ้างอิง log ที่เลือก
        edit_layout = QHBoxLayout()

        # ซ้าย: ตาราง (กินพื้นที่ 2 ใน 3)
        self.table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        edit_layout.addWidget(self.table, 2)  # weight=2

        # ขวา: แบบฟอร์มแก้ไข (กินพื้นที่ 1 ใน 3)
        self.detail_frame = QFrame()
        self.detail_frame.setFrameShape(QFrame.StyledPanel)
        self.detail_frame.setMinimumWidth(250)  # คงไว้ขั้นต่ำ

        form_layout = QVBoxLayout(self.detail_frame)

        self.date_label = QLabel("วันที่: -")
        self.date_label.setMaximumHeight(30)  # ความสูงไม่เกิน 30 px
        form_layout.addWidget(self.date_label)

        self.clock_in_edit = QLineEdit()
        self.clock_in_edit.setPlaceholderText("เวลาเข้า (YYYY-MM-DD HH:MM)")
        form_layout.addWidget(self.clock_in_edit)

        self.clock_out_edit = QLineEdit()
        self.clock_out_edit.setPlaceholderText("เวลาออก (YYYY-MM-DD HH:MM)")
        form_layout.addWidget(self.clock_out_edit)

        self.project_edit = QLineEdit()
        self.project_edit.setPlaceholderText("โครงการ")
        form_layout.addWidget(self.project_edit)

        self.update_btn = QPushButton("อัปเดตข้อมูล")
        self.update_btn.clicked.connect(self.update_worklog_data)
        form_layout.addWidget(self.update_btn)

        self.delete_btn = QPushButton("ลบเรคคอร์ด")
        self.delete_btn.clicked.connect(self.delete_worklog_data)
        form_layout.addWidget(self.delete_btn)


        edit_layout.addWidget(self.detail_frame, 1)  # weight=1

        layout.addLayout(edit_layout)



        # Buttons
        btn_layout = QHBoxLayout()
        self.export_btn = QPushButton("บันทึกเป็น PDF")
        self.export_btn.clicked.connect(self.export_to_pdf)
        btn_layout.addStretch()
        btn_layout.addWidget(self.export_btn)
        layout.addLayout(btn_layout)

        # Load employees
        self.employee_map = {}
        self.load_employees()
        if self.employee_dropdown.count() > 0:
            self.employee_dropdown.setCurrentIndex(0)  # เลือกพนักงานคนแรก
            self.update_table()  # โหลดข้อมูล worklog ของคนแรกมาแสดงเลย


        # Connect selection
        self.employee_dropdown.currentIndexChanged.connect(self.update_table)
        self.table.cellClicked.connect(self.load_selected_row)

    def _reserved(self):
        print("this funtion is reserved for future use.")

    def load_employees(self):
        employees = get_all_employees()
        self.employee_map = {emp["รหัสพนักงาน"]: emp for emp in employees}
        for emp in employees:
            display_text = f"{emp['รหัสพนักงาน']} - {emp['ชื่อ-นามสกุล']} ({emp['ตำแหน่ง']})"
            self.employee_dropdown.addItem(display_text, userData=emp["รหัสพนักงาน"])
            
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
        code = self.employee_dropdown.currentText().split(' - ')[0]
        if not code:
            return

        def safe_float(val):
            try:
                return float(val)
            except (TypeError, ValueError):
                return 0.0

        try:
            worklogs = get_worklogs_by_employee(code)

            # กรองตามวันที่
            start_date = self.start_date_edit.date().toPython()
            end_date = self.end_date_edit.date().toPython()

            worklogs = [
                log for log in worklogs
                if start_date <= datetime.strptime(log["clock_in"][:10], "%Y-%m-%d").date() <= end_date
            ]

            self.table.setRowCount(0)  # clear table

            for log in worklogs:
                date_str = log["clock_in"][:10]
                clock_in = log["clock_in"][11:]  # HH:MM:SS หรือ HH:MM
                clock_out = log["clock_out"][11:] if log["clock_out"] else "-"
                project = log["project"] if log["project"] else "-"                

                normal_hours = f"{safe_float(log['normal_hours']):.2f}"
                ot_hours = f"{safe_float(log['ot_hours']):.2f}"

                row = self.table.rowCount()
                self.table.insertRow(row)
                self.table.setItem(row, 0, QTableWidgetItem(date_str))
                self.table.setItem(row, 1, QTableWidgetItem(clock_in))
                self.table.setItem(row, 2, QTableWidgetItem(clock_out))
                self.table.setItem(row, 3, QTableWidgetItem(project))
                self.table.setItem(row, 4, QTableWidgetItem(normal_hours))
                self.table.setItem(row, 5, QTableWidgetItem(ot_hours))

        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))


    def export_to_pdf(self):
        code = self.employee_dropdown.currentText().split(' - ')[0]
        emp = self.employee_map.get(code)
        if not emp:
            QMessageBox.warning(self, "ข้อผิดพลาด", "ไม่พบข้อมูลพนักงาน")
            return

        name = emp.get("ชื่อ-นามสกุล", "ไม่ทราบชื่อ")
        
        worklogs = get_worklogs_by_employee(code)
        if not worklogs:
            QMessageBox.warning(self, "ข้อผิดพลาด", "ไม่มีข้อมูลบันทึกเวลาทำงาน")
            return
        first_date_str = worklogs[0]["clock_in"][:10]
        month_str = datetime.strptime(first_date_str, "%Y-%m-%d").strftime("%Y%m")

        output_dir = os.path.join(os.getcwd(), "timesheet")
        os.makedirs(output_dir, exist_ok=True)

        safe_name = name.replace(" ", "_")
        filename = f"{code}-{safe_name}-{month_str}.pdf"
        filepath = os.path.join(output_dir, filename)

        title = f"<h2>รายงานเวลาทำงาน</h2><p><b>รหัสพนักงาน:</b> {code}<br><b>ชื่อ:</b> {name}</p>"

        html = title
        html += "<table border='1' cellspacing='0' cellpadding='4' width='100%'>"
        html += "<tr><th>วันที่</th><th>เวลาเข้า</th><th>เวลาออก</th><th>โครงการ</th><th>ชั่วโมงปกติ</th><th>ชั่วโมง OT</th></tr>"  # [แก้ไข] เพิ่ม header

        for row in range(self.table.rowCount()):
            date = self.table.item(row, 0).text()
            in_time = self.table.item(row, 1).text()
            out_time = self.table.item(row, 2).text()
            project = self.table.item(row, 3).text()  # [แก้ไข] เพิ่ม project
            normal_hours = self.table.item(row, 4).text()  # [แก้ไข] เพิ่ม normal_hours
            ot_hours = self.table.item(row, 5).text()  # [แก้ไข] เพิ่ม ot_hours
            html += f"<tr><td>{date}</td><td>{in_time}</td><td>{out_time}</td><td>{project}</td><td>{normal_hours}</td><td>{ot_hours}</td></tr>"

        html += "</table>"

        printer = QPrinter()
        printer.setOutputFormat(QPrinter.PdfFormat)
        printer.setOutputFileName(filepath)

        doc = QTextDocument()
        doc.setHtml(html)
        doc.print_(printer)

        QMessageBox.information(self, "เสร็จสิ้น", f"PDF ถูกบันทึกที่:\n{filepath}")
