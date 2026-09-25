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

    from_date = datetime.strptime(args.from_date, "%Y-%m-%d")
    month_name = from_date.strftime("%B")
    year = from_date.year

    # Header Rows
    ws.append(["INDUSTRIAS DEL RECAMBIO INDIA PRIVATE LTD"] + [""] * 30)
    ws.append([f"INVOICE DETAILS FOR THE MONTH OF {month_name} - {year}"] + [""] * 30)
    ws.append(["S.No", "EMP ID", "Name", "DEPARTMENT", "PRESENT DAYS", "PAID HOLIDAY", "PAYDAYS", 
            "FIXED SALARY", "", "", "", 
            "EARNINGS", "", "", "", 
            "OVER TIME", "", "", "","",
            "EMPLOYER CONTRIBUTION", "", "", "", "", "", 
            "DEDUCTION PART", "", "", "", ""])
    ws.append(["", "", "", "", "", "", "", 
            "BASIC", "DA", "OTHER ALLOWANE", "GROSS SALARY",
            "BASIC", "DA", "SPECIAL ALLOWANE", "SUB GROSS",
            "OT HOURS", "Rate Per Hour", "OVERTIME WAGES",
            "ATTENDANCE BONUS", "EARNED GROSS",
            "PF on 13%", "ESI on 3.25%", "INSURANCE", "SERVICE CHARGE @8%", "SUB TOTAL", "CTC",
            "PF on 12%", "ESI on 0.75%", "CANDEEN RS-7 AS PER MANDAYS","Assessment Fee", "Total Deduction", "Net Pay"])

    # Format header rows
    for row in ws.iter_rows(min_row=1, max_row=4, min_col=1, max_col=32):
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
    ws.merge_cells(start_row=3, start_column=19, end_row=3, end_column=19)  # ATTENDANCE BONUS
    ws.merge_cells(start_row=3, start_column=20, end_row=3, end_column=20)  # EARNED GROSS
    ws.merge_cells(start_row=3, start_column=21, end_row=3, end_column=26)  # EMPLOYER CONTRIBUTION
    ws.merge_cells(start_row=3, start_column=27, end_row=3, end_column=32)  # DEDUCTION PART

    # Merge individual headers vertically
    for col in range(1, 8):  # Columns A to G (S.No to PAYDAYS)
        ws.merge_cells(start_row=3, start_column=col, end_row=4, end_column=col)

    # Add data rows
    data = get_data(args)
    data_start_row = 5  # First row after headers
    for row in data:
        ws.append(row)
        for cell in ws[ws.max_row]:
            cell.border = thin_border

    current_row = ws.max_row
    grand_total_row = current_row + 1

    # Merge A to D for "Grand Total"
    ws.merge_cells(start_row=grand_total_row, start_column=1, end_row=grand_total_row, end_column=4)
    ws["A" + str(grand_total_row)] = "Grand Total"
    ws["A" + str(grand_total_row)].alignment = Alignment(horizontal="center", vertical="center")
    ws["A" + str(grand_total_row)].font = Font(bold=True)
    ws["A" + str(grand_total_row)].border = thin_border
    ws["A" + str(grand_total_row)].border = thin_border
    # Add SUM formulas starting from column E (col 5)
    for col_idx in range(5, 33):  # Columns E to AE
        col_letter = get_column_letter(col_idx)
        sum_formula = f"=SUM({col_letter}{data_start_row}:{col_letter}{current_row})"
        cell = ws[f"{col_letter}{grand_total_row}"]
        cell.value = sum_formula
        cell.font = Font(bold=True)
        cell.border = thin_border
        
    for col in range(1, 5):  # Columns A to D (merged)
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
                'present_days':0
            }
        # Query to sum custom_present_days and custom_agency_paid_holiday by designation
        including_holiday = frappe.db.get_value("Agency", {"name": args.agency}, ["including_holiday"])
        if including_holiday == 1:
            present_days_query = """
            SELECT SUM(custom_present_days) 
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
        paid_holiday_query = """
            SELECT SUM(custom_agency_paid_holiday) 
            FROM `tabSalary Slip` 
            WHERE start_date = %s AND end_date = %s
            AND custom_agency = %s AND custom_salary_category = %s AND docstatus != 2
        """
        basic_query= """
            SELECT SUM(e.custom_basic)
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
        da_query= """
            SELECT SUM(e.custom_dearness_allowance)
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
        other_query= """
            SELECT SUM(e.custom_other_allowance)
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
        ot_per_hr_query= """
            SELECT SUM(e.custom_overtime_amount)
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
        present_days_sum = frappe.db.sql(present_days_query, (args.from_date, args.to_date, args.agency, dept), as_list=True)
        paid_holiday_sum = frappe.db.sql(paid_holiday_query, (args.from_date, args.to_date, args.agency, dept), as_list=True)
        tot_basic=frappe.db.sql(basic_query, ( args.agency,dept,args.from_date,args.to_date,args.agency, dept), as_list=True)
        tot_insurance=frappe.db.sql(insurance_query, ( args.agency,dept,args.from_date,args.to_date,args.agency, dept), as_list=True)
        tot_assess=frappe.db.sql(assessment_query, ( args.agency,dept,args.from_date,args.to_date,args.agency, dept), as_list=True)
        tot_da=frappe.db.sql(da_query, ( args.agency,dept,args.from_date,args.to_date,args.agency, dept), as_list=True)
        tot_other=frappe.db.sql(other_query, ( args.agency,dept,args.from_date,args.to_date,args.agency, dept), as_list=True)
        tot_overtime=frappe.db.sql(overtime_query, ( args.agency,args.from_date,args.to_date,dept), as_list=True)
        tot_bonus=frappe.db.sql(attndance_bounus_query, ( args.agency,args.from_date,args.to_date,dept), as_list=True)
        tot_ot_per_hr=frappe.db.sql(ot_per_hr_query, ( args.agency,dept,args.from_date,args.to_date,args.agency, dept), as_list=True)
        present_days_sum_value = present_days_sum[0][0] if present_days_sum[0][0] is not None else 0
        paid_holiday_sum_value = paid_holiday_sum[0][0] if paid_holiday_sum[0][0] is not None else 0
        basic_sum_value=tot_basic[0][0] or 0 if tot_basic[0][0] or 0 is not None else 0
        da_sum_value=tot_da[0][0] or 0 if tot_da[0][0] or 0 is not None else 0
        other_sum_value=tot_other[0][0] or 0 if tot_other[0][0] or 0 is not None else 0
        # Add the summed values to department_map
        department_map[dept]['total_present_days'] = present_days_sum[0][0] or 0
        department_map[dept]['total_paid_holiday'] = paid_holiday_sum[0][0] or 0
        department_map[dept]['present_days'] =present_days_sum_value + paid_holiday_sum_value
        department_map[dept]['basic'] =tot_basic[0][0] or 0
        department_map[dept]['da'] =tot_da[0][0] or 0
        department_map[dept]['other'] =tot_other[0][0] or 0
        department_map[dept]['fixed_gross'] =basic_sum_value + da_sum_value + other_sum_value
        department_map[dept]['basic_earning'] =(present_days_sum_value + paid_holiday_sum_value)*(tot_basic[0][0] or 0)
        department_map[dept]['da_earning'] =(present_days_sum_value + paid_holiday_sum_value)*(tot_da[0][0] or 0)
        department_map[dept]['special_earning'] =(present_days_sum_value + paid_holiday_sum_value)*(tot_other[0][0] or 0)
        department_map[dept]['sub_gross']=((present_days_sum_value + paid_holiday_sum_value)*(tot_basic[0][0] or 0))+((present_days_sum_value + paid_holiday_sum_value)*(tot_da[0][0] or 0))+(present_days_sum_value + paid_holiday_sum_value)*(tot_other[0][0] or 0)
        department_map[dept]['over_time'] =tot_overtime[0][0] or 0
        department_map[dept]['rate_per_hr']=tot_ot_per_hr[0][0] or 0
        # department_map[dept]['rate_per_hr']=(((tot_basic[0][0] or 0)+(tot_da[0][0] or 0)+(tot_other[0][0] or 0))/8)+(((tot_basic[0][0] or 0)+(tot_da[0][0] or 0)+(tot_other[0][0] or 0))/8)*0.0325
        department_map[dept]['overtime_wages']=((((tot_basic[0][0] or 0)+(tot_da[0][0] or 0)+(tot_other[0][0] or 0))/8)+(((tot_basic[0][0] or 0)+(tot_da[0][0] or 0)+(tot_other[0][0] or 0))/8)*0.0325)*(tot_overtime[0][0] or 0)
        department_map[dept]['attendance_bonus'] =tot_bonus[0][0] or 0
        department_map[dept]['insurance'] =tot_insurance[0][0] or 0
        department_map[dept]['assess'] =tot_assess[0][0] or 0
        basic = float(tot_basic[0][0] or 0)
        da = float(tot_da[0][0] or 0)
        other = float(tot_other[0][0] or 0)
        overtime = float(tot_overtime[0][0] or 0)
        bonus = float(tot_bonus[0][0] or 0) 
        present_days_sum = float(present_days_sum_value or 0)
        paid_holiday_sum = float(paid_holiday_sum_value or 0)

        daily_wage = basic + da + other
        gross_per_day = present_days_sum + paid_holiday_sum

        department_map[dept]['earned_gross'] = (
            gross_per_day * daily_wage +
            ((daily_wage / 8) + (daily_wage / 8 * 0.0325)) * overtime +
            bonus
        )

        department_map[dept]['earned_gross'] =(((present_days_sum_value + paid_holiday_sum_value)*(tot_basic[0][0] or 0))+((present_days_sum_value + paid_holiday_sum_value)*(tot_da[0][0] or 0))+(present_days_sum_value + paid_holiday_sum_value)*(tot_other[0][0] or 0))+(((((tot_basic[0][0] or 0)+(tot_da[0][0] or 0)+(tot_other[0][0] or 0))/8)+(((tot_basic[0][0] or 0)+(tot_da[0][0] or 0)+(tot_other[0][0] or 0))/8)*0.0325)*(tot_overtime[0][0] or 0))+(tot_bonus[0][0] or 0)
        department_map[dept]['pf_on_13'] =(((present_days_sum_value + paid_holiday_sum_value)*(tot_basic[0][0] or 0))+((present_days_sum_value + paid_holiday_sum_value)*(tot_da[0][0] or 0)))* 0.13
        department_map[dept]['esi_on_3']=(((present_days_sum_value + paid_holiday_sum_value)*(tot_basic[0][0] or 0))+((present_days_sum_value + paid_holiday_sum_value)*(tot_da[0][0] or 0))+(present_days_sum_value + paid_holiday_sum_value)*(tot_other[0][0] or 0))* 0.0325
        department_map[dept]['service_charge']=(((present_days_sum_value + paid_holiday_sum_value)*(tot_basic[0][0] or 0))+((present_days_sum_value + paid_holiday_sum_value)*(tot_da[0][0] or 0))+(present_days_sum_value + paid_holiday_sum_value)*(tot_other[0][0] or 0))* 0.08
        department_map[dept]['sub_total']=((((present_days_sum_value + paid_holiday_sum_value)*(tot_basic[0][0] or 0))+((present_days_sum_value + paid_holiday_sum_value)*(tot_da[0][0] or 0)))* 0.13) +((((present_days_sum_value + paid_holiday_sum_value)*(tot_basic[0][0] or 0))+((present_days_sum_value + paid_holiday_sum_value)*(tot_da[0][0] or 0))+(present_days_sum_value + paid_holiday_sum_value)*(tot_other[0][0] or 0))* 0.0325)+((((present_days_sum_value + paid_holiday_sum_value)*(tot_basic[0][0] or 0))+((present_days_sum_value + paid_holiday_sum_value)*(tot_da[0][0] or 0))+(present_days_sum_value + paid_holiday_sum_value)*(tot_other[0][0] or 0))* 0.08)
        department_map[dept]['ctc']=(department_map[dept]['earned_gross'])+(department_map[dept]['sub_total'])
        department_map[dept]['pf_on_12']=((department_map[dept]['basic_earning'])+(department_map[dept]['da_earning']))* 0.12
        department_map[dept]['esi_on_75']=((department_map[dept]['sub_gross'])+(department_map[dept]['overtime_wages']))*0.0075
        department_map[dept]['canteen']=(department_map[dept]['present_days'])*7
        department_map[dept]['deduction']=(department_map[dept]['pf_on_12'])+(department_map[dept]['esi_on_75'])+(department_map[dept]['canteen'])+(department_map[dept]['assess'])
        department_map[dept]['net_pay']=(department_map[dept]['earned_gross'])-(department_map[dept]['deduction'])-(department_map[dept]['assess'])
    idx = 1
    for dept, dept_data in department_map.items():
        row = [
            idx,"","",dept or "",dept_data['total_present_days'], 
            dept_data['total_paid_holiday'], 
            dept_data['present_days'],
            round(department_map[dept]['basic'],2),
            round(department_map[dept]['da'],2),
            round(department_map[dept]['other'],2), 
            round(department_map[dept]['fixed_gross'],2), 
            round(department_map[dept]['basic_earning'],2), 
            round(department_map[dept]['da_earning'],2), 
            round(department_map[dept]['special_earning'],2),
            round(department_map[dept]['sub_gross'],2),
            round(department_map[dept]['over_time'],2),
            round(department_map[dept]['rate_per_hr'],2), 
            round(department_map[dept]['overtime_wages'],2),
            round(department_map[dept]['attendance_bonus'],2),
            round(department_map[dept]['earned_gross'] ,2),
            round(department_map[dept]['pf_on_13'],2), 
            round(department_map[dept]['esi_on_3'],2),
            round(department_map[dept]['insurance'],2),
            round(department_map[dept]['service_charge'],2),
            round(department_map[dept]['sub_total'],2),
            round(department_map[dept]['ctc'],2),
            round(department_map[dept]['pf_on_12'],0),
            round(department_map[dept]['esi_on_75'],0),
            round(department_map[dept]['canteen'],0),
            round(department_map[dept]['assess'],0),
            round(department_map[dept]['deduction'],0),
            round(department_map[dept]['net_pay'],0)
        ]
        data.append(row)
        idx += 1
    

    return data
