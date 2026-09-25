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

def make_xlsx(sheet_name=None, wb=None, column_widths=None):
    args = frappe.local.form_dict
    column_widths = column_widths or []
    
    if wb is None:
        wb = openpyxl.Workbook()

    ws = wb.active
    ws.title = sheet_name or "Sheet1"

    # Define border style
    thin_border = Border(left=Side(style='thin'), 
                         right=Side(style='thin'), 
                         top=Side(style='thin'), 
                         bottom=Side(style='thin'))

    from_date = datetime.strptime(args.to_date, "%Y-%m-%d")
    month_name = from_date.strftime("%B")
    year = from_date.year  # 2025
    ws.append(["INDUSTRIAS DEL RECAMBIO INDIA PRIVATE LTD"] + [""] * 41)
    ws.append([f"INVOICE DETAILS FOR THE MONTH OF {month_name} - {year}"] + [""] * 41)
    ws.append(["", "", "", "", "", "", "", "", "","","","","Fixed Salary", "", "", "", "","", "Earnings","", "", "", "","", "", "Employer Contribution","","","","","","","","","", "Deduction Part", "", "", "","",""])
    ws.append(["S.No", "Employee", "Employee Name", "Department", "Salary Category","Payroll Cost Center","Present Days","Week Off","LOP", "Paid Holiday", "Pay Days", "OT Hours", 
               "Basic", "Stipend","DA", "Special Allowance", "OT Amount", "Total Gross", "Basic","Stipend", "DA", "Special Allowance", 
               "Sub Gross", "OverTime Wages", "Earned Gross", "PF on 13%", "ESI on 3.25%", "Insurance",
               "Service Charge @8%", "Sub Total", "CTC", "Attendance Bonus","Bill Amount without GST","GST 18%","Bill Amount with GST","PF on 12%", "ESI on 0.75%", "Canteen Deduction", "Assessment Fee",
               "Total Deduction", "Net Pay"])

    for row in ws.iter_rows(min_row=3, max_row=3, min_col=1, max_col=41):
        for cell in row:
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.font = Font(bold=True)
            cell.fill = PatternFill(fgColor='D3D3D3', fill_type="solid")  # Light gray background
            cell.border = thin_border
            
    for row in ws.iter_rows(min_row=4, max_row=4, min_col=1, max_col=41):
        for cell in row:
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.font = Font(bold=True)
            cell.fill = PatternFill(fgColor='D3D3D3', fill_type="solid")
            
    for row in ws.iter_rows(min_row=1, max_row=2, min_col=1, max_col=41):
        for cell in row:
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.font = Font(bold=True)

    # Merging Cells for Titles
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=41)
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=41)
    ws.merge_cells(start_row=3, start_column=1, end_row=3, end_column=12)
    ws.merge_cells(start_row=3, start_column=13, end_row=3, end_column=18)
    ws.merge_cells(start_row=3, start_column=19, end_row=3, end_column=23)
    ws.merge_cells(start_row=3, start_column=24 , end_row=3, end_column=25)
    ws.merge_cells(start_row=3, start_column=26, end_row=3, end_column=32)
    ws.merge_cells(start_row=3, start_column=33, end_row=3, end_column=35)
    ws.merge_cells(start_row=3, start_column=36, end_row=3, end_column=41)
    # Fetch and Append Data
    data = get_data(args)
    for row in data:
        ws.append(row)
        
    num_columns = len(data[0]) if data else 0 
    totals = ["Total"] + [""] * 5

    

    if num_columns > 6:
        for col in range(6, num_columns):
            total = sum(row[col] for row in data if isinstance(row[col], (int, float)))  
            totals.append(total)

    ws.append(totals)

    total_row = ws.max_row  
    ws.merge_cells(start_row=total_row, start_column=1, end_row=total_row, end_column=6)
    # Apply borders to all cells
        # Apply formatting to the total row
    # Style only the actual columns in the totals row
    for col_idx, cell in enumerate(ws[total_row], start=1):
        if col_idx <= num_columns:  # Only format up to the number of actual data columns
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.font = Font(bold=True)
            cell.fill = PatternFill(fgColor='D3D3D3', fill_type="solid")
            cell.border = thin_border

    
    for row in ws.iter_rows(min_row=5, max_row=ws.max_row, min_col=1, max_col=41):
        for cell in row:
            cell.border = thin_border

    # Save to bytes
    xlsx_file = BytesIO()
    wb.save(xlsx_file)
    return xlsx_file

def get_data(args):

    data = []

    filters = {
        "start_date": args.from_date,
        "end_date": args.to_date
    }

    if args.agency:
        filters["custom_agency"] = frappe.db.get_single_value("Agency Report Dashboard","agency")
    else:
        filters["custom_agency"] = ["!=", ""]

    salary_slips = frappe.get_all(
        "Salary Slip",
        filters=filters,
        fields=["employee", "employee_name", "department", "custom_present_days_holiday","custom_agency","custom_present_days","custom_holidays",
                "custom_overtime", "total_working_days","payment_days","salary_structure","custom_agency_paid_holiday","absent_days","leave_without_pay","custom_salary_category"], 
        order_by="employee"
    )
    i = 0
    for slip in salary_slips:
        payroll=frappe.db.get_value("Employee",{'name':slip.employee},'payroll_cost_center')
        paid_holiday = slip.custom_agency_paid_holiday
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
        pay_days = float(pays) + float(paid_holiday)
        basic = frappe.db.get_value("Employee", {"name": slip.employee}, ["custom_basic"])
        insurance=frappe.db.get_value("Employee", {"name": slip.employee}, ["custom_insurance"])
        assessment=frappe.db.get_value("Employee", {"name": slip.employee}, ["custom_assessment_fee"])
        da = frappe.db.get_value("Employee", {"name": slip.employee}, ["custom_dearness_allowance"])
        spl = frappe.db.get_value("Employee", {"name": slip.employee}, ["custom_other_allowance"])
        ot = frappe.db.get_value("Employee", {"name": slip.employee}, ["custom_overtime_amount"])
        can_amount = frappe.db.get_value("Employee", {"name": slip.employee}, ["custom_canteen"])
        monthly_gross = frappe.db.get_value("Employee", {"name": slip.employee}, ["custom_gross"])
        custom_wfh_employee = frappe.db.get_value ("Employee",{"name":slip.employee},["custom_wfh_employee"])
        ot_amount = ot *slip.custom_overtime
        gross = basic + da + spl + monthly_gross
        ear_basic = float(pay_days) * basic
        if slip.salary_structure == "Consultant":
      
            Stipend = monthly_gross
        else:
            Stipend  = 0
        ear_da = pay_days * da
        ear_spl = pay_days * spl
        sub_gross = ear_basic + ear_da + ear_spl
        if slip.custom_agency=="RAVI CONSULTANT" or slip.custom_agency=="KUMAR CONSULTANT":
            ear_Stipend=Stipend/ slip.total_working_days * slip.payment_days
        else:
            ear_Stipend=pay_days*Stipend
        ot_wages = ot * slip.custom_overtime
        attndance_bounus_query="""
            SELECT SUM(amount) AS canteen_total_amount
            FROM `tabSalary Detail` 
            WHERE parent IN (
                SELECT name FROM `tabSalary Slip` 
                WHERE salary_component ='Attendance Bonus' AND docstatus != 2 AND custom_agency = %s AND start_date = %s AND end_date = %s AND employee=%s
            )
        """
        bonus_result = frappe.db.sql(attndance_bounus_query, (args.agency, args.from_date, args.to_date,slip.employee), as_list=True)
        bonus = bonus_result[0][0] if bonus_result and bonus_result[0][0] else 0.0

        # bonus = 500 if pay_days == slip.total_working_days else 0
        earn_gross = sub_gross + ot_wages + round(ear_Stipend)
        pf = (ear_basic + ear_da) * 13 / 100
        esi = (sub_gross + ot_wages)* (3.25 / 100)
        # insurance = 0
        service = sub_gross * (8 / 100)
        sub_total = pf + esi + insurance + service
        # ctc = earn_gross + sub_total+bonus
        ctc = earn_gross + sub_total
        pf_de = math.ceil((ear_basic + ear_da) * (12 / 100))
        esi_de = math.ceil((sub_gross + ot_wages) * (0.75 / 100))
        if slip.salary_structure == 'Consultant':
            if slip.custom_present_days_holiday>0 and custom_wfh_employee == 0:
                canteen = can_amount
            else:
                canteen = 0
        else:
            canteen = float(pay) * can_amount
        bill_amt_without_gst=(ctc + bonus)-canteen
        gst=bill_amt_without_gst*(18 / 100)
        bill_with_gst=bill_amt_without_gst+gst
        total_de = pf_de + esi_de + canteen +assessment
        net_pay = (earn_gross+bonus) - total_de
        i += 1

        data.append([i, slip.employee, slip.employee_name, slip.department, slip.custom_salary_category, payroll,
             pay,
             week_off,
             lpo, 
             paid_holiday, 
             pay_days,
             slip.custom_overtime, 
             round(basic, 2),
             round(Stipend), 
             round(da, 2), 
             round(spl, 2), 
             round(ot_amount, 2),
             round(monthly_gross,2), 
            #  round(gross, 2), 
             round(ear_basic, 2),
             round(ear_Stipend,2),
             round(ear_da, 2), 
             round(ear_spl, 2), 
             round(sub_gross, 2), 
             round(ot_wages, 2), 
             round(earn_gross, 2), 
             round(pf, 2), 
             round(esi, 2), 
             round(insurance, 2),
             round(service, 2), 
             round(sub_total, 2), 
             round(ctc, 2), 
             round(bonus, 2), 
             round(bill_amt_without_gst,2),
             round(gst,2),
             round(bill_with_gst,2),
             round(pf_de, 2), 
             round(esi_de, 2), 
             round(canteen, 2), 
             round(assessment,2),
             round(total_de, 2), 
             round(net_pay, 2)
        ])

    return data

def build_xlsx_response(filename):
    xlsx_file = make_xlsx(filename)
    frappe.response['filename'] = filename + '.xlsx'
    frappe.response['filecontent'] = xlsx_file.getvalue()
    frappe.response['type'] = 'binary'
