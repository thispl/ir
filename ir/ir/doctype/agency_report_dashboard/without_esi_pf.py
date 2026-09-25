from __future__ import unicode_literals
import frappe
from frappe.utils import cstr, getdate
from frappe import _
from frappe.utils.file_manager import get_file
from frappe.utils.background_jobs import enqueue

from datetime import datetime
import openpyxl
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from six import BytesIO
import math

@frappe.whitelist()
def download():
    filename = 'Agency Salary Register'
    build_xlsx_response(filename)

from datetime import datetime
from io import BytesIO
import openpyxl
from openpyxl.styles import Border, Side, PatternFill, Alignment, Font
from openpyxl.utils import get_column_letter
# from openpyxl.styles import Alignment, Font
def make_xlsx(sheet_name=None, wb=None, column_widths=None):
    args = frappe.local.form_dict
    column_widths = column_widths or []

    if wb is None:
        wb = openpyxl.Workbook()

    ws = wb.active
    ws.title = sheet_name or "Sheet1"

    align_center = Alignment(horizontal="center", vertical="center", wrap_text=True)
    bold_font = Font(bold=True)

    from_date = datetime.strptime(args.to_date, "%Y-%m-%d")
    month_name = from_date.strftime("%B")
    year = from_date.year
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=32)
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=32)
    ws.merge_cells(start_row=3, start_column=1, end_row=3, end_column=32)

    ws["A1"] = "WITHOUT ESI&PF HOUSEKEEPING"
    ws["A2"] = "INDUSTRIAS DEL RECAMBIO INDIA PRIVATE LTD"
    ws["A3"] = f"INVOICE DETAILS FOR THE MONTH OF {month_name} - {year}"

    for row in [1, 2, 3]:
        cell = ws[f"A{row}"]
        cell.alignment = align_center
        cell.font = bold_font
    header_row_1 = [
        'S.No', 'EMP ID', 'Name', 'COST CENTER', 'DISCRIPTION', 'PARTMENT',
        'PRESENT DAY\'S', 'PAID HOLIDAY', 'PAYDAYS',
        'FIXED SALARY', '', '','',
        'EARNINGS', '', '', '',
        'OVER TIME', '', '',
        "EARNED GROSS",'EMPLOYER CONTRIBUTION', '', '',
        'ATTENDANCE BONUS', 'INCENTIVE',
        'Billing Amount Without GST', 'GST 18 %', 'Billing Amount With GST',
        'CANTEEN','Total Deduction', 'Net Pay'
    ]
    header_row_2 = [
        '', '', '', '', '', '',
        '', '', '',
        'BASIC', 'DA', 'OTHER ALLOWANCE',
        'GROSS SALARY', 'BASIC', 'DA', 'SPECIAL ALLOWANCE','SUB GROSS',
        'OT HOURS', 'Rate per Hour', 'OVERTIME WAGES',
        'EARNED GROSS', 'SERVICE CHARGE @8%', 'SUB TOTAL','CTC'
        '', '', '',
        '', '', '',
        '', ''
    ]

    ws.append(header_row_1)
    ws.append(header_row_2)
    data = get_data(args)
    for row in data:
        ws.append(row)
    ws.merge_cells(start_row=4, start_column=10, end_row=4, end_column=13)  
    ws.merge_cells(start_row=4, start_column=14, end_row=4, end_column=17) 
    ws.merge_cells(start_row=4, start_column=18, end_row=4, end_column=20) 
    ws.merge_cells(start_row=4, start_column=22, end_row=4, end_column=24)
    ws.merge_cells(start_row=4, start_column=21, end_row=5, end_column=21) 
    ws.merge_cells(start_row=4, start_column=25, end_row=5, end_column=25)
    ws.merge_cells(start_row=4, start_column=26, end_row=5, end_column=26)
    ws.merge_cells(start_row=4, start_column=27, end_row=5, end_column=27)
    ws.merge_cells(start_row=4, start_column=28, end_row=5, end_column=28)
    ws.merge_cells(start_row=4, start_column=29, end_row=5, end_column=29)
    ws.merge_cells(start_row=4, start_column=30, end_row=5, end_column=30) 
    ws.merge_cells(start_row=4, start_column=31, end_row=5, end_column=31)
    ws.merge_cells(start_row=4, start_column=32, end_row=5, end_column=32)

    for i in range(1, 10): 
        ws.merge_cells(start_row=4, start_column=i, end_row=5, end_column=i)
    thin_border = Border(
        left=Side(border_style="thin", color="000000"),
        right=Side(border_style="thin", color="000000"),
        top=Side(border_style="thin", color="000000"),
        bottom=Side(border_style="thin", color="000000")
    )
    max_row = ws.max_row
    max_col = ws.max_column
    

    for row in ws.iter_rows(min_row=1, max_row=max_row, min_col=1, max_col=max_col):
        for cell in row:
            cell.border = thin_border
    blue_fill = PatternFill(start_color="B7CCE0", end_color="B7CCE0", fill_type="solid")
    pink_fill = PatternFill(start_color="EBC2C3", end_color="EBC2C3", fill_type="solid")
    beige_fill = PatternFill(start_color="CFC6A1", end_color="CFC6A1", fill_type="solid")

    fill_earned_gross = PatternFill(start_color="E38B34", end_color="E38B34", fill_type="solid")
    fill_light_orange = PatternFill(start_color="F6CBA3", end_color="F6CBA3", fill_type="solid")
    fill_light_blue = PatternFill(start_color="D3EAF4", end_color="D3EAF4", fill_type="solid")
    fill_light_red = PatternFill(start_color="F6C7C5", end_color="F6C7C5", fill_type="solid")
    fill_lavender = PatternFill(start_color="E1D9ED", end_color="E1D9ED", fill_type="solid")
    fill_yellow = PatternFill(start_color="FFF000", end_color="FFF000", fill_type="solid")

    for row in range(4, max_row):  # exclude last row (total)
        for col in range(10, 14):  # columns 10 to 13 inclusive
            cell = ws.cell(row=row, column=col)
            cell.fill = blue_fill
    for row in range(4, max_row):
        for col in range(14, 18):
            ws.cell(row=row, column=col).fill = pink_fill
    for row in range(4, max_row): 
        for col in range(18, 21):
            ws.cell(row=row, column=col).fill = beige_fill
    for row in range(4, max_row): 
        for col in range(22, 25):
            ws.cell(row=row, column=col).fill = fill_light_orange
    for row in range(4, max_row): 
        for col in range(25, 27):
            ws.cell(row=row, column=col).fill = fill_light_blue
    for row in range(4, max_row): 
        for col in range(27, 30):
            ws.cell(row=row, column=col).fill = fill_light_red
    for row in range(4, max_row): 
        for col in range(30, 32):
            ws.cell(row=row, column=col).fill = fill_lavender
    for row in range(4, max_row): 
        for col in range(32, 33):
            ws.cell(row=row, column=col).fill = fill_yellow
    for row in range(4, max_row): 
        for col in range(21, 22):
            ws.cell(row=row, column=col).fill = fill_earned_gross
    for row in ws.iter_rows(min_row=4, max_row=5, min_col=1, max_col=32):
        for cell in row:
            cell.alignment = align_center
            cell.font = bold_font
    

    
    ws.row_dimensions[4].height = 30
    ws.row_dimensions[5].height = 30
        
    xlsx_file = BytesIO()
    wb.save(xlsx_file)
    return xlsx_file


def get_data(args):
    data = []

    filters = {
        "start_date": args.from_date,
        "end_date": args.to_date
    }

    filters["custom_agency"] = 'ANBU ASSOCIATES WITH OUT PF & ESI'
    salary_slips = frappe.get_all(
        "Salary Slip",
        filters=filters,
        fields=["employee", "employee_name", "total_deduction","department", "custom_present_days_holiday","custom_agency","custom_present_days","custom_holidays","name",
                "custom_overtime", "total_working_days","payment_days","salary_structure","custom_agency_paid_holiday","absent_days","leave_without_pay","custom_salary_category"], 
        order_by="employee"
    )
    total_pay = total_week_off = total_pay_days = 0
    total_basic = total_da = total_spl = total_monthly_gross = 0
    total_ear_basic = total_ear_da = total_ear_spl = 0
    total_subgross = total_ot_amount = total_earned_gross = 0
    total_service_charge = total_subtotal = total_bonus = 0
    total_without_gst = total_gst = total_with_gst = total_ded = total_net_pay = 0
    i = 0
    for slip in salary_slips:
        payroll=frappe.db.get_value("Employee",{'name':slip.employee},'payroll_cost_center')
        basic = frappe.db.get_value("Employee", {"name": slip.employee}, ["custom_basic"])
        da = frappe.db.get_value("Employee", {"name": slip.employee}, ["custom_dearness_allowance"])
        spl = frappe.db.get_value("Employee", {"name": slip.employee}, ["custom_other_allowance"])
        monthly_gross = frappe.db.get_value("Employee", {"name": slip.employee}, ["custom_gross"])
        # paid_holiday = slip.custom_agency_paid_holiday
        lpo = slip.leave_without_pay + slip.absent_days
        including_holiday = frappe.db.get_value ("Agency",{"name":slip.custom_agency},["including_holiday"])
        if including_holiday == 1:
            pays = slip.custom_present_days
            pay=slip.custom_present_days_holiday
            week_off = slip.custom_holidays
        else:
            pays = slip.custom_present_days_holiday
            pay = slip.custom_present_days_holiday
            week_off = 0
        pay_days = pay+week_off
        ear_basic = frappe.db.get_value('Salary Detail', {'parent': slip.name, 'salary_component': 'Agency Basic'}, ['amount']) or 0
        ear_da = frappe.db.get_value('Salary Detail', {'parent': slip.name, 'salary_component': 'Agency DA'}, ['amount']) or 0
        ear_spl = frappe.db.get_value('Salary Detail', {'parent': slip.name, 'salary_component': 'Other Earn'}, ['amount']) or 0
        subgross=ear_basic+ear_da+ear_spl
        ot = 0
        tot_ot=frappe.db.get_all('Over Time Request',{"ot_date":('between',(args.from_date,args.to_date)),'employee':slip.employee,'docstatus':1,'workflow_state':'Approved'},['ot_hour'])
        for t in tot_ot:
            if isinstance(t.ot_hour, str):
                time_obj = datetime.strptime(t.ot_hour, "%H:%M:%S").time()
            else:
                time_obj = t.ot_hour
            hours = time_obj.hour + time_obj.minute / 60 + time_obj.second / 3600
            ot += hours
        ot_amount = ot *slip.custom_overtime
        earned_gross=ot_amount+subgross
        service_charge=subgross*0.08
        subtotal=service_charge+earned_gross
        attndance_bounus_query="""
            SELECT SUM(amount) AS canteen_total_amount
            FROM `tabSalary Detail` 
            WHERE parent IN (
                SELECT name FROM `tabSalary Slip` 
                WHERE salary_component ='Attendance Bonus' AND docstatus != 2 AND custom_agency = %s AND start_date = %s AND end_date = %s AND employee=%s
            )
        """
        bonus_result = frappe.db.sql(attndance_bounus_query, ('ANBU ASSOCIATES WITH OUT PF & ESI', args.from_date, args.to_date,slip.employee), as_list=True)
        bonus = bonus_result[0][0] or 0
        ded=pay*7
        without_gst=(bonus+subtotal)-(ded)
        gst=without_gst*0.18
        with_gst=without_gst+gst
        netpay=(earned_gross+bonus)-ded
        i += 1

        data.append([
            i, slip.employee, slip.employee_name, payroll, slip.custom_salary_category, slip.department,
            round(pay, 2), round(week_off, 2), round(pay_days, 2),
            round(basic or 0, 2), round(da or 0, 2), round(spl or 0, 2), round(monthly_gross or 0, 2),
            round(ear_basic or 0, 2), round(ear_da or 0, 2), round(ear_spl or 0, 2), round(subgross, 2),
            round(ot, 2), round(slip.custom_overtime or 0, 2), round(ot_amount, 2), round(earned_gross, 2),
            round(service_charge, 2), round(service_charge, 2), round(subtotal, 2), round(bonus, 2), 0,
            round(without_gst, 2), round(gst, 2), round(with_gst, 2),
            round(ded, 2), round(ded, 2), round(netpay, 2)
        ])

        total_pay += pay
        total_week_off += week_off
        total_pay_days += pay_days
        total_basic += basic or 0
        total_da += da or 0
        total_spl += spl or 0
        total_monthly_gross += monthly_gross or 0
        total_ear_basic += ear_basic or 0
        total_ear_da += ear_da or 0
        total_ear_spl += ear_spl or 0
        total_subgross += subgross
        total_ot_amount += ot_amount
        total_earned_gross += earned_gross
        total_service_charge += service_charge
        total_subtotal += subtotal
        total_bonus += bonus
        total_without_gst += without_gst
        total_gst += gst
        total_with_gst += with_gst
        total_ded += ded
        total_net_pay += netpay

    data.append([
        '', 'TOTAL', '', '', '', '',
        round(total_pay, 2), round(total_week_off, 2), round(total_pay_days, 2),
        round(total_basic, 2), round(total_da, 2), round(total_spl, 2), round(total_monthly_gross, 2),
        round(total_ear_basic, 2), round(total_ear_da, 2), round(total_ear_spl, 2), round(total_subgross, 2),
        '', '', round(total_ot_amount, 2), round(total_earned_gross, 2),
        round(total_service_charge, 2), round(total_service_charge, 2), round(total_subtotal, 2),
        round(total_bonus, 2), 0, round(total_without_gst, 2), round(total_gst, 2), round(total_with_gst, 2),
        round(total_ded, 2), round(total_ded, 2), round(total_net_pay, 2)
    ])


    return data
        

def build_xlsx_response(filename):
    xlsx_file = make_xlsx(filename)
    frappe.response['filename'] = filename + '.xlsx'
    frappe.response['filecontent'] = xlsx_file.getvalue()
    frappe.response['type'] = 'binary'
