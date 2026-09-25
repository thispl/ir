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
from openpyxl.utils import get_column_letter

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

    thin_border = Border(left=Side(style='thin'), 
                         right=Side(style='thin'), 
                         top=Side(style='thin'), 
                         bottom=Side(style='thin'))

    from_date = datetime.strptime(args.to_date, "%Y-%m-%d")
    month_name = from_date.strftime("%B")
    year = from_date.year

    # Header Rows
    ws.append(["INDUSTRIAS DEL RECAMBIO INDIA PRIVATE LTD"] + [""] * 30)
    ws.append([f"INVOICE DETAILS FOR THE MONTH OF {month_name} - {year}"] + [""] * 30)
    ws.append(["S.No","DEPARTMENT", "PRESENT DAYS", "PAID HOLIDAY", "PAYDAYS","Week Off","LOP" ,
            "FIXED SALARY", "", "", "", 
            "EARNINGS", "", "", "", 
            "OVER TIME", "", "", "",
            "EMPLOYER CONTRIBUTION", "", "", "", "", "", "","","","",
            "DEDUCTION PART", "", "", "", ""])
    ws.append(["", "", "", "", "", "","",
            "BASIC", "DA", "SPECIAL ALLOWANE", "GROSS SALARY",
            "BASIC", "DA", "SPECIAL ALLOWANE", "SUB GROSS",
            "OT HOURS", "Rate Per Hour", "OVERTIME WAGES",
             "EARNED GROSS",
            "PF on 13%", "ESI on 3.25%", "INSURANCE", "SERVICE CHARGE @8%", "SUB TOTAL", "CTC","ATTENDANCE BONUS","Bill Amount without GST","GST 18%","Bill Amount with GST",
            "PF on 12%", "ESI on 0.75%", "CANDEEN RS-7 AS PER MANDAYS","Assessment Fee", "Total Deduction", "Net Pay"])

    # Format header rows
    for row in ws.iter_rows(min_row=1, max_row=4, min_col=1, max_col=35):
        for cell in row:
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.font = Font(bold=True)
            cell.border = thin_border
            if cell.row == 3 or cell.row == 4:
                cell.fill = PatternFill(fgColor='D3D3D3', fill_type="solid")

    # Merging headers
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=32)
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=32)
    ws.merge_cells(start_row=3, start_column=8, end_row=3, end_column=11)   # FIXED SALARY
    ws.merge_cells(start_row=3, start_column=12, end_row=3, end_column=15)  # EARNINGS
    ws.merge_cells(start_row=3, start_column=16, end_row=3, end_column=18)  # OVER TIME
    # ws.merge_cells(start_row=3, start_column=19, end_row=3, end_column=19)  # ATTENDANCE BONUS
    
    ws.merge_cells(start_row=3, start_column=19, end_row=3, end_column=19)  # EARNED GROSS
    ws.merge_cells(start_row=3, start_column=20, end_row=3, end_column=29)  # EMPLOYER CONTRIBUTION
    ws.merge_cells(start_row=3, start_column=30, end_row=3, end_column=35)  # DEDUCTION PART

    # Merge individual headers vertically
    for col in range(1, 8):  # Columns A to G (S.No to PAYDAYS)
        ws.merge_cells(start_row=3, start_column=col, end_row=4, end_column=col)

    # Add data rows
    data = get_data(args)
    data_start_row = 5  # First row after headers
    for row in data:
        ws.append(row)
        for col_idx in range(1, len(row) + 1):  # Only apply to actual data columns
            ws.cell(row=ws.max_row, column=col_idx).border = thin_border

    current_row = ws.max_row
    grand_total_row = current_row + 1

    # Merge A to D for "Grand Total"
    ws.merge_cells(start_row=grand_total_row, start_column=1, end_row=grand_total_row, end_column=2)
    ws["A" + str(grand_total_row)] = "Grand Total"
    ws["A" + str(grand_total_row)].alignment = Alignment(horizontal="center", vertical="center")
    ws["A" + str(grand_total_row)].font = Font(bold=True)
    ws["A" + str(grand_total_row)].border = thin_border
    ws["A" + str(grand_total_row)].border = thin_border
    # Add SUM formulas starting from column E (col 5)
    for col_idx in range(3, 36):  # Columns E to AE
        col_letter = get_column_letter(col_idx)
        sum_formula = f"=SUM({col_letter}{data_start_row}:{col_letter}{current_row})"
        cell = ws[f"{col_letter}{grand_total_row}"]
        cell.value = sum_formula
        cell.font = Font(bold=True)
        cell.border = thin_border
        
    for col in range(1, 3):  # Columns A to D (merged)
        cell = ws.cell(row=grand_total_row, column=col)
        cell.border = thin_border
    # Adjust column widths
    for i, col_cells in enumerate(ws.columns, 1):
        max_length = max((len(str(cell.value)) if cell.value else 0 for cell in col_cells), default=0)
        ws.column_dimensions[get_column_letter(i)].width = max(max_length + 2, 10)
    ws.column_dimensions['A'].width = 8

    # Save to BytesIO
    xlsx_file = BytesIO()
    wb.save(xlsx_file)
    return xlsx_file

def build_xlsx_response(filename):
    xlsx_file = make_xlsx(filename)
    frappe.response['filename'] = filename + '.xlsx'
    frappe.response['filecontent'] = xlsx_file.getvalue()
    frappe.response['type'] = 'binary'

def get_data(args):
    data = []
    ret_data=[]
    filters = {
        "start_date": args.from_date,
        "end_date": args.to_date
    }
    if args.agency:
        filters["custom_agency"] = args.agency
    else:
        filters["custom_agency"] = ["!=", ""]
    salary_slips = frappe.get_all(
        "Salary Slip",
        filters=filters,
        fields=["custom_present_days_holiday","custom_agency","custom_present_days",
                "custom_overtime", "total_working_days","payment_days","salary_structure","custom_agency_paid_holiday","custom_salary_category"], 
        group_by="custom_salary_category"
    )
    department_map = {}
    for slip in salary_slips:
        frappe.log_error("Agency",slip.custom_salary_category)
        dept = slip.custom_salary_category
        if dept not in department_map:
            department_map[dept] = {
                'total_present_days': 0,
                'total_paid_holiday': 0,
                'present_days':0,
                'absent_days':0
            }
        absent_days_query = """
            SELECT SUM(absent_days) 
                FROM `tabSalary Slip` 
                WHERE start_date = %s AND end_date = %s
                AND custom_agency = %s AND custom_salary_category = %s AND docstatus != 2
            """
        lop = """
            SELECT SUM(leave_without_pay) 
                FROM `tabSalary Slip` 
                WHERE start_date = %s AND end_date = %s
                AND custom_agency = %s AND custom_salary_category = %s AND docstatus != 2
            """
        # Query to sum custom_present_days and custom_agency_paid_holiday by designation
        including_holiday = frappe.db.get_value("Agency", {"name": args.agency}, ["including_holiday"])
        if including_holiday == 1:
            present_days_query = """
            SELECT SUM(custom_present_days) 
                FROM `tabSalary Slip` 
                WHERE start_date = %s AND end_date = %s
                AND custom_agency = %s AND custom_salary_category = %s AND docstatus != 2
            """
            week_off = """
            SELECT SUM(custom_holidays) 
                FROM `tabSalary Slip` 
                WHERE start_date = %s AND end_date = %s
                AND custom_agency = %s AND custom_salary_category = %s AND docstatus != 2
            """
        else:
            present_days_query = """
                SELECT SUM(custom_present_days_holiday) 
                FROM `tabSalary Slip` 
                WHERE start_date = %s AND end_date = %s
                AND custom_agency = %s AND custom_salary_category = %s AND docstatus != 2
            """
            week_off= 0
        
        paid_holiday_query = """
            SELECT SUM(custom_agency_paid_holiday) 
            FROM `tabSalary Slip` 
            WHERE start_date = %s AND end_date = %s
            AND custom_agency = %s AND custom_salary_category = %s AND docstatus != 2
        """
        overtime_query="""
            SELECT SUM(custom_overtime) AS total_overtime 
            FROM `tabSalary Slip` 
            WHERE docstatus != 2 AND custom_agency = %s AND start_date = %s AND end_date = %s AND custom_salary_category = %s
        """
        attndance_bounus_query="""
            SELECT SUM(amount) AS canteen_total_amount
            FROM `tabSalary Detail` 
            WHERE parent IN (
                SELECT name FROM `tabSalary Slip` 
                WHERE salary_component ='Attendance Bonus' AND docstatus != 2 AND custom_agency = %s AND start_date = %s AND end_date = %s AND custom_salary_category = %s
            )
        """
        insurance_query= """
            SELECT SUM(e.custom_insurance)
                FROM `tabEmployee` e
                JOIN `tabSalary Slip` s ON s.employee = e.name
                WHERE e.custom_agency_name = %s
                AND e.custom_salary_category = %s
                AND s.start_date = %s
                AND s.end_date = %s
                AND s.custom_agency = %s
                AND s.custom_salary_category = %s
                AND s.docstatus != 2
        """
        assessment_query= """
            SELECT SUM(e.custom_insurance)
                FROM `tabEmployee` e
                JOIN `tabSalary Slip` s ON s.employee = e.name
                WHERE e.custom_agency_name = %s
                AND e.custom_salary_category = %s
                AND s.start_date = %s
                AND s.end_date = %s
                AND s.custom_agency = %s
                AND s.custom_salary_category = %s
                AND s.docstatus != 2
        """
        wage_row = frappe.db.get_value("Agency Wages", {
            "parent": args.agency,
            "designation": dept
        }, ["basic", "dearness_allowance", "other_allowance","overtime","earning_provident_fund_13","earning_esi_325",
            "insurance","service_charge","ctc"], as_dict=True)
        if wage_row:
            department_map[dept]['wage_info'] = wage_row
        present_days_sum = frappe.db.sql(present_days_query, (args.from_date, args.to_date, args.agency, dept), as_list=True)
        if week_off !=0:
            week_off_sum = frappe.db.sql(week_off, (args.from_date, args.to_date, args.agency, dept), as_list=True)
            week_off_sum_value = week_off_sum[0][0] if week_off_sum[0][0] is not None else 0
        else:
            week_off_sum = 0
            week_off_sum_value =0
        absent_days_sum = frappe.db.sql(absent_days_query, (args.from_date, args.to_date, args.agency, dept), as_list=True)
        lop_sum = frappe.db.sql(lop, (args.from_date, args.to_date, args.agency, dept), as_list=True)
        paid_holiday_sum = frappe.db.sql(paid_holiday_query, (args.from_date, args.to_date, args.agency, dept), as_list=True)
        tot_overtime=frappe.db.sql(overtime_query, ( args.agency,args.from_date,args.to_date,dept), as_list=True)
        tot_insurance=frappe.db.sql(insurance_query, ( args.agency,dept,args.from_date,args.to_date,args.agency, dept), as_list=True)
        tot_assess=frappe.db.sql(assessment_query, ( args.agency,dept,args.from_date,args.to_date,args.agency, dept), as_list=True)
        tot_bonus=frappe.db.sql(attndance_bounus_query, ( args.agency,args.from_date,args.to_date,dept), as_list=True)
        present_days_sum_value = present_days_sum[0][0] if present_days_sum[0][0] is not None else 0
        absent_days_sum_value = absent_days_sum[0][0] if absent_days_sum[0][0] is not None else 0
        lop_sum_value = lop_sum[0][0] if lop_sum[0][0] is not None else 0
        lop_count = absent_days_sum_value + lop_sum_value

        paid_holiday_sum_value = paid_holiday_sum[0][0] if paid_holiday_sum[0][0] is not None else 0
        department_map[dept]['total_present_days'] = present_days_sum[0][0] or 0
        department_map[dept]['total_paid_holiday'] = paid_holiday_sum[0][0] or 0
        department_map[dept]['present_days'] =present_days_sum_value + paid_holiday_sum_value
        department_map[dept]['absent_days'] =lop_count
        department_map[dept]['week_off'] =week_off_sum_value
        department_map[dept]['over_time'] =tot_overtime[0][0] or 0
        department_map[dept]['attendance_bonus'] =tot_bonus[0][0] or 0
        department_map[dept]['insurance'] =tot_insurance[0][0] or 0
        department_map[dept]['assess'] =tot_assess[0][0] or 0
        
    idx = 1
    for dept, dept_data in department_map.items():
        wage = dept_data['wage_info'] or {}
        basic = wage.get("basic", 0)
        da = wage.get("dearness_allowance", 0)
        other = wage.get("other_allowance", 0)
        ot=wage.get("overtime", 0)
        earn_basic=basic*(dept_data['present_days'])
        earn_da=da*(dept_data['present_days'])
        earn_other=other*(dept_data['present_days'])
        gross_salary = basic + da + other
        sub_gross=earn_basic+earn_da+earn_other
        ot_wages=ot*(department_map[dept]['over_time'])
        eraned_gross=sub_gross+ot_wages
        pf_on_13=(earn_basic+earn_da)*0.13
        esi=(sub_gross+ot_wages)*0.0325
        service_charge=sub_gross* 0.08
        sub_total=pf_on_13+esi+(department_map[dept]['insurance'])+service_charge
        ctc=eraned_gross+sub_total+department_map[dept]['attendance_bonus']
        pf_on_12=(earn_basic+earn_da)*0.12
        esi_on_13=(sub_gross+ot_wages)*0.0075
        canteen=(dept_data['present_days'])*7
        total_deduction=pf_on_12+esi_on_13+canteen
        net_pay=(eraned_gross+department_map[dept]['attendance_bonus'])-total_deduction
        bill_amt_without_gst=ctc-canteen
        gst=bill_amt_without_gst*(18 / 100)
        bill_with_gst=bill_amt_without_gst+gst
        row = [
            idx,dept or "",dept_data['total_present_days'],
            dept_data['total_paid_holiday'], 
            dept_data['present_days'],
            dept_data['week_off'],
            dept_data['absent_days'],
            round(wage.get("basic", 0),2),
            round(wage.get("dearness_allowance", 0),2),
            round(wage.get("other_allowance", 0),2),
            round(gross_salary,2),round(earn_basic,2),round(earn_da,2),round(earn_other,2),round(sub_gross,2),round(department_map[dept]['over_time'],2) ,
            round(wage.get("overtime", 0),2),round(ot_wages,2) ,round(eraned_gross,2),
            round(pf_on_13),round(esi,2),round(department_map[dept]['insurance'],2),round(service_charge,2),
            round(sub_total,2),round(ctc,2),round(department_map[dept]['attendance_bonus'],2),round(bill_amt_without_gst,2),round(gst,2),round(bill_with_gst,2),round(pf_on_12,0),round(esi_on_13,0),round(canteen,0),round(department_map[dept]['assess'],0) ,round(total_deduction,0),
            round(net_pay,0)
        ]
        data.append(row)
        idx += 1
    

    return data