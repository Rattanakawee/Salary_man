from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QComboBox, QMessageBox, QWidget, QScrollArea
)
from PySide6.QtCore import Qt
from models.employee_model import add_employee, get_all_employees, update_employee, delete_employee

class EmployeeForm(QDialog):
    def accept(self):
        # Override default to prevent auto-close
        self.setResult(QDialog.Accepted)
        # Do NOT call super().accept()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("เพิ่มข้อมูลพนักงาน")
        self.resize(1200, 500)

        main_layout = QHBoxLayout(self)

        # Left form layout (scrollable if needed)
        form_widget = QWidget()
        form_layout = QVBoxLayout(form_widget)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(form_widget)
        main_layout.addWidget(scroll, 1)

        # Right table layout
        self.table = QTableWidget(0, 12)
        self.table.setHorizontalHeaderLabels([
            "รหัสพนักงาน", "ชื่อ-นามสกุล", "ตำแหน่ง", "โครงการ", "วันที่เริ่มงาน",
            "ประเภทการจ้าง", "เงินเดือน", "วันเกิด", "เพศ", "เลขที่บัญชีธนาคาร", 
            "ชื่อธนาคาร", "วันที่ออก"
        ])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        main_layout.addWidget(self.table, 2)

        # Store fields with labels and widgets
        self.fields = {}

        # Field definitions (label text, widget type)
        field_defs = [
            ("รหัสพนักงาน", QLineEdit),
            ("ชื่อ-นามสกุล", QLineEdit),
            ("ตำแหน่ง", QLineEdit),
            ("โครงการ", QLineEdit),
            ("วันที่เริ่มงาน (YYYY-MM-DD)", QLineEdit),
            ("ประเภทการจ้าง (รายเดือน/รายวัน)", QLineEdit),
            ("เงินเดือน", QLineEdit),
            ("วันเกิด (YYYY-MM-DD)", QLineEdit),
            ("เพศ (ชาย/หญิง/อื่นๆ)", QLineEdit),
            ("เลขที่บัญชีธนาคาร", QLineEdit),  # New field
            ("ชื่อธนาคาร", QLineEdit),  # New field
            ("วันที่ออก (YYYY-MM-DD)", QLineEdit),
        ]

        for label_text, widget_cls in field_defs:
            row = QWidget()
            row_layout = QHBoxLayout(row)
            row_layout.setContentsMargins(0, 0, 0, 0)

            label = QLabel(label_text)
            edit = widget_cls()

            row_layout.addWidget(label)
            row_layout.addWidget(edit)

            form_layout.addWidget(row)
            self.fields[label_text] = edit

        # Buttons
        btn_save = QPushButton("บันทึก")
        btn_update = QPushButton("อัปเดต")
        btn_clear = QPushButton("ล้างข้อมูล")
        btn_delete = QPushButton("ลบพนักงาน")

        btn_layout = QHBoxLayout()
        btn_layout.addWidget(btn_save)
        btn_layout.addWidget(btn_update)
        btn_layout.addWidget(btn_clear)
        btn_layout.addWidget(btn_delete)
        form_layout.addLayout(btn_layout)

        # Connect buttons
        btn_save.clicked.connect(self.save)
        btn_update.clicked.connect(self.update)
        btn_clear.clicked.connect(self.clear_form)
        btn_delete.clicked.connect(self.delete)

        # Connect table selection
        self.table.itemSelectionChanged.connect(self.on_row_selected)

        self.selected_emp_code = None

        self.update_table()

    def clear_form(self):
        for edit in self.fields.values():
            edit.clear()
        self.selected_emp_code = None
        self.table.clearSelection()

    def save(self):
        try:
            data = {k: w.text() for k, w in self.fields.items()}
            add_employee(data)
            self.update_table()
            self.clear_form()
            self.accept()  # Tell parent it was successful
        except ValueError as ve:
            QMessageBox.warning(self, "ข้อมูลซ้ำ", str(ve))
        except Exception as e:
            QMessageBox.critical(self, "เกิดข้อผิดพลาด", str(e))

    def update(self):
        if not self.selected_emp_code:
            QMessageBox.warning(self, "ไม่มีรายการที่เลือก", "กรุณาเลือกพนักงานที่ต้องการแก้ไขก่อน")
            return
        try:
            data = {k: w.text() for k, w in self.fields.items()}
            update_employee(self.selected_emp_code, data)
            self.update_table()
            self.clear_form()
            self.accept()  # Also signal success here
        except Exception as e:
            QMessageBox.critical(self, "เกิดข้อผิดพลาด", str(e))

    def update_table(self):
        self.table.setRowCount(0)
        try:
            employees = get_all_employees()
            for emp in employees:
                row = self.table.rowCount()
                self.table.insertRow(row)
                self.table.setItem(row, 0, QTableWidgetItem(emp.get("รหัสพนักงาน", "")))
                self.table.setItem(row, 1, QTableWidgetItem(emp.get("ชื่อ-นามสกุล", "")))
                self.table.setItem(row, 2, QTableWidgetItem(emp.get("ตำแหน่ง", "")))
                self.table.setItem(row, 3, QTableWidgetItem(emp.get("โครงการ", "")))
                self.table.setItem(row, 4, QTableWidgetItem(emp.get("วันที่เริ่มงาน", "")))
                self.table.setItem(row, 5, QTableWidgetItem(emp.get("ประเภทการจ้าง", "")))
                self.table.setItem(row, 6, QTableWidgetItem(str(emp.get("เงินเดือน", ""))))
                self.table.setItem(row, 7, QTableWidgetItem(emp.get("วันเกิด", "")))
                self.table.setItem(row, 8, QTableWidgetItem(emp.get("เพศ", "")))
                self.table.setItem(row, 9, QTableWidgetItem(emp.get("เลขที่บัญชีธนาคาร", "")))
                self.table.setItem(row, 10, QTableWidgetItem(emp.get("ชื่อธนาคาร", "")))
                self.table.setItem(row, 11, QTableWidgetItem(emp.get("วันที่ออก", "")))
                self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Error loading data", str(e))

    def delete(self):
        if not self.selected_emp_code:
            QMessageBox.warning(self, "ไม่มีรายการที่เลือก", "กรุณาเลือกพนักงานที่ต้องการลบก่อน")
            return
        reply = QMessageBox.question(
            self, "ยืนยันการลบ", f"คุณต้องการลบพนักงานรหัส '{self.selected_emp_code}' หรือไม่?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            try:
                delete_employee(self.selected_emp_code)
                self.update_table()
                self.clear_form()
                self.accept()
            except Exception as e:
                QMessageBox.critical(self, "เกิดข้อผิดพลาด", str(e))

    def on_row_selected(self):
        selected_rows = self.table.selectionModel().selectedRows()
        if not selected_rows:
            return
        row = selected_rows[0].row()
        self.selected_emp_code = self.table.item(row, 0).text()

        # Populate form fields
        columns = [
            "รหัสพนักงาน", "ชื่อ-นามสกุล", "ตำแหน่ง", "โครงการ", "วันที่เริ่มงาน (YYYY-MM-DD)",
            "ประเภทการจ้าง (รายเดือน/รายวัน)", "เงินเดือน", "วันเกิด (YYYY-MM-DD)", 
            "เพศ (ชาย/หญิง/อื่นๆ)", "เลขที่บัญชีธนาคาร", "ชื่อธนาคาร", "วันที่ออก (YYYY-MM-DD)"
        ]
        for col_index, field_name in enumerate(columns):
            widget = self.fields.get(field_name)
            if widget:
                item = self.table.item(row, col_index)
                widget.setText(item.text() if item else "")