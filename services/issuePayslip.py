from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm

from models.employee_model import get_all_employees
from models.salary_model import get_salary_record_by_emp_and_payment

# ------------------------------
# Company Info (Fixed Header)
# ------------------------------
COMPANY_NAME = "บริษัท วีว่า เวนทูร่า จำกัด"
COMPANY_ADDRESS = "130/292 หมู่ที่ 9 ตำบลทุ่งสุขลา อำเภอศรีราชา จังหวัดชลบุรี 20230"
COMPANY_EMAIL = "info.vivarventura@gmail.com"
PROJECT_NAME = "CMG-Birla J72"
COMPANY_LOGO = "rsc/img/Vivar_logo2_no_bg.png"   # โลโก้บริษัท

def draw_payslip_header(c):
    """วาด Header ของบริษัท"""
    try:
        c.drawImage(COMPANY_LOGO, 20*mm, 265*mm, width=25*mm, height=25*mm,
                    preserveAspectRatio=True, mask='auto')
    except:
        pass  # ถ้าโลโก้ไม่มี ให้ข้ามไป

    # ข้อมูลบริษัท
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50*mm, 280*mm, COMPANY_NAME)

    c.setFont("Helvetica", 10)
    c.drawString(50*mm, 274*mm, COMPANY_ADDRESS)
    c.drawString(50*mm, 268*mm, f"Email: {COMPANY_EMAIL}")
    c.drawString(50*mm, 262*mm, f"โครงการ: {PROJECT_NAME}")

def create_payslip_pdf(filename, employee, salary_data):
    """สร้าง PDF สลิปเงินเดือน สำหรับพนักงาน 1 คน"""
    c = canvas.Canvas(filename, pagesize=A4)

    # Header
    draw_payslip_header(c)

    # Payslip Title
    c.setFont("Helvetica-Bold", 12)
    c.drawCentredString(105*mm, 250*mm, "สลิปเงินเดือน (Payslip)")

    # Employee Info
    c.setFont("Helvetica", 10)
    c.drawString(20*mm, 240*mm, f"รหัสพนักงาน: {employee['รหัสพนักงาน']}")
    c.drawString(20*mm, 234*mm, f"ชื่อ-นามสกุล: {employee['ชื่อ-นามสกุล']}")
    c.drawString(20*mm, 228*mm, f"ตำแหน่ง: {employee['ตำแหน่ง']}")
    c.drawString(20*mm, 222*mm, f"ประเภทการจ้าง: {employee['ประเภทการจ้าง']}")

    # Salary Info
    c.setFont("Helvetica", 10)
    c.drawString(20*mm, 210*mm, f"ค่าจ้างปกติ: {salary_data['normal_amount']:.2f} บาท")
    c.drawString(20*mm, 204*mm, f"OT ({salary_data['ot_hours']} ชั่วโมง): {salary_data['ot_amount']:.2f} บาท")
    c.drawString(20*mm, 198*mm, f"ค่าตอบแทนอื่น ๆ: {salary_data['allowance']:.2f} บาท")
    c.drawString(20*mm, 192*mm, f"ประกันสังคม: {salary_data['social_security']:.2f} บาท")
    c.drawString(20*mm, 186*mm, f"หักอื่น ๆ: {salary_data['other_deduction']:.2f} บาท")

    # Net Salary
    c.setFont("Helvetica-Bold", 12)
    c.drawString(20*mm, 172*mm, f"เงินสุทธิ: {salary_data['net_salary']:.2f} บาท")

    # Footer (ลายเซ็น)
    c.setFont("Helvetica", 10)
    c.drawString(20*mm, 50*mm, "....................................................")
    c.drawString(20*mm, 44*mm, "ผู้รับเงิน")

    c.showPage()
    c.save()

def export_all_payslips(payment_month):
    """
    สร้างสลิปสำหรับพนักงานทุกคน ตามเดือนที่กำหนด
    เช่น export_all_payslips("2025-07")
    """
    employees = get_all_employees()
    for emp in employees:
        salary = get_salary_record_by_emp_and_payment(emp["รหัสพนักงาน"], payment_month)
        if not salary:
            continue  # ไม่มีข้อมูลเงินเดือน ข้าม

        filename = f"payslip_{emp['รหัสพนักงาน']}_{payment_month}.pdf"
        create_payslip_pdf(filename, emp, salary)
        print(f"✅ สร้างสลิป: {filename}")
