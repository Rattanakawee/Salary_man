import os
import datetime
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from models.salary_model import get_salary_records_by_payment_date


def generate_payroll_report(payment_date):
    """
    Generate payroll report PDF from salary_records
    using payment_date as filter and auto-generate filename
    like payroll_YYYY_MM_DD.pdf
    """

    # ดึงข้อมูลจาก DB
    records = get_salary_records_by_payment_date(payment_date)
    if not records:
        print("No records found for this payment date")
        return
    else:
        print(f"record found {len(records)}")
        

    # ตั้งชื่อไฟล์จาก payment_date
    try:
        dt = datetime.datetime.strptime(payment_date, "%Y-%m-%d")
        filename = f"payroll_{dt.strftime('%Y_%m_%d')}.pdf"
    except ValueError:
        # fallback ถ้า format ไม่ตรง
        filename = f"payroll_{payment_date}.pdf"

    # เก็บไฟล์ลงโฟลเดอร์ reports/output
    output_dir = os.path.join("reports", "output")
    os.makedirs(output_dir, exist_ok=True)
    filepath = os.path.join(output_dir, filename)

    # เตรียมไฟล์ PDF
    doc = SimpleDocTemplate(filepath, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()

    # หัวรายงาน
    elements.append(Paragraph("Payroll Report", styles['Title']))
    elements.append(Paragraph(f"Payment Date: {payment_date}", styles['Normal']))
    elements.append(Spacer(1, 12))

    # Header ของตาราง
    data = [["Emp Code", "Payment Date", "Basic", "OT Amt", "Allowance", 
             "Deductions", "Net Salary"]]

    # เติมข้อมูลในตาราง
    total_net = 0
    for row in records:
        emp_code = row[1]
        pDate = row[4]
        basic = row[5]
        ot_amt = row[8]
        allowance = row[9]
        deductions =  row[11] + row[12] + row[13] #+ row[10] social security exempt for now
        net = row[14]

        total_net += net
        data.append([
            emp_code, pDate, f"{basic:,.2f}", f"{ot_amt:,.2f}", 
            f"{allowance:,.2f}", f"{deductions:,.2f}", f"{net:,.2f}"
        ])

    # รวมยอดท้ายตาราง
    data.append(["", "", "", "", "Total Net", "", f"{total_net:,.2f}"])

    # สร้างตาราง
    table = Table(data, hAlign="LEFT")
    table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.grey),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('ALIGN', (2,1), (-1,-1), 'RIGHT'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
    ]))

    elements.append(table)

    # สร้าง PDF
    doc.build(elements)
    print(f"Report generated: {filepath}")
