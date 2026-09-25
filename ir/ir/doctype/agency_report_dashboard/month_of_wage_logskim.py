import frappe
from frappe.model.document import Document
from datetime import datetime
import openpyxl
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side
from six import BytesIO
from datetime import datetime
from datetime import datetime, timedelta
from frappe.utils import (getdate, cint, add_months, date_diff, add_days, format_date,nowdate, get_datetime_str, cstr, get_datetime, now_datetime, format_datetime)
from openpyxl.styles import GradientFill, PatternFill



@frappe.whitelist()
def download():
    filename='Month of Wage'
    build_xlsx_response(filename)

def build_xlsx_response(filename):
    xlsx_file = make_xlsx(sheet_name=filename)
    frappe.response['filename'] = filename + '.xlsx'
    frappe.response['filecontent'] = xlsx_file.getvalue()
    frappe.response['type'] = 'binary'

def make_xlsx(sheet_name=None):
    args = frappe.local.form_dict
    wb = Workbook()
    ws = wb.active
    ws.title = sheet_name if sheet_name else 'Sheet1'
    data = get_data(args)
    if not data:  
        frappe.throw("No data available to generate the report.")
    for row in data:
        ws.append(row)
    

    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=3)
    ws.merge_cells(start_row=1, start_column=4, end_row=1, end_column=24)
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=24)
    ws.merge_cells(start_row=3, start_column=1, end_row=3, end_column=24)
    ws.merge_cells(start_row=4, start_column=1, end_row=4, end_column=6)
    ws.merge_cells(start_row=4, start_column=7, end_row=4, end_column=10)
    ws.merge_cells(start_row=4, start_column=11, end_row=4, end_column=12)
    ws.merge_cells(start_row=4, start_column=13, end_row=4, end_column=14)
    ws.merge_cells(start_row=4, start_column=15, end_row=4, end_column=16)
    ws.merge_cells(start_row=4, start_column=17, end_row=4, end_column=17)
    ws.merge_cells(start_row=4, start_column=18, end_row=4, end_column=19)
    ws.merge_cells(start_row=4, start_column=20, end_row=4, end_column=20)
    ws.merge_cells(start_row=4, start_column=21, end_row=4, end_column=23)
    ws.merge_cells(start_row=ws.max_row, start_column=1, end_row=ws.max_row, end_column=6)
    ws.merge_cells(start_row=4, start_column=24, end_row=4, end_column=24)

    apply_styles(ws)
    set_column_widths(ws)

    xlsx_file = BytesIO()
    wb.save(xlsx_file)
    xlsx_file.seek(0)
    return xlsx_file

def apply_styles(ws):
    align_center = Alignment(horizontal='center', vertical='center', wrap_text=True)
    align_right = Alignment(horizontal='right', vertical='top', wrap_text=True)
    align_left = Alignment(horizontal='left', vertical='top', wrap_text=True)
    header_font = Font(bold=True, size=14)
    header_font1 = Font(bold=False,size=14)
    text_font = Font(bold=False, size=12)
    text_font1 = Font(bold=True,size=13)
    border = Border(
        left=Side(border_style='thin'),
        right=Side(border_style='thin'),
        top=Side(border_style='thin'),
        bottom=Side(border_style='thin')
    )
    for rows in ws.iter_rows(min_row=1, max_row=1, min_col=1, max_col=3):
        for cell in rows:
            cell.font = header_font
            cell.alignment = align_left
    for rows in ws.iter_rows(min_row=1, max_row=1, min_col=4, max_col=24):
        for cell in rows:
            cell.font = header_font
            cell.alignment = align_center
    for rows in ws.iter_rows(min_row=2, max_row=2, min_col=1, max_col=24):
        for cell in rows:
            cell.font = header_font
            cell.alignment = align_left
    for rows in ws.iter_rows(min_row=3, max_row=3, min_col=1, max_col=24):
        for cell in rows:
            cell.font = header_font
            cell.alignment = align_left
    for rows in ws.iter_rows(min_row=4, max_row=4, min_col=1, max_col=24):
        for cell in rows:
            cell.fill = PatternFill(fgColor="E7E6E6", fill_type = "solid")
            cell.font = header_font1
            cell.alignment = align_center
            cell.border = border
    for rows in ws.iter_rows(min_row=5, max_row=5, min_col=1, max_col=24):
        for cell in rows:
            cell.font = text_font1
            cell.alignment = align_center
            cell.border = border
    for rows in ws.iter_rows(min_row=6, max_row=ws.max_row, min_col=1, max_col=6):
        for cell in rows:
            cell.font = text_font
            cell.alignment = align_left
            cell.border = border
    for rows in ws.iter_rows(min_row=6, max_row=ws.max_row, min_col=7, max_col=24):
        for cell in rows:
            cell.font = text_font
            cell.alignment = align_right
            cell.border = border
    for rows in ws.iter_rows(min_row=ws.max_row, max_row=ws.max_row, min_col=7, max_col=24):
        for cell in rows:
            cell.font = text_font1
            cell.alignment = align_right
            cell.border = border
    for rows in ws.iter_rows(min_row=ws.max_row, max_row=ws.max_row, min_col=1, max_col=6):
        for cell in rows:
            cell.font = text_font1
            cell.alignment = align_center
            cell.border = border
    decimal_columns1 = [19,22]  
    for col in decimal_columns1:
        for row in ws.iter_rows(min_row=ws.max_row, max_row=ws.max_row, min_col=col, max_col=col):
            for cell in row:
                cell.number_format = "0.00"
    decimal_columns2 = [21]  
    for col in decimal_columns2:
        for row in ws.iter_rows(min_row=ws.max_row, max_row=ws.max_row, min_col=col, max_col=col):
            for cell in row:
                cell.number_format = "0.0"
    decimal_columns3 = [23]  
    for col in decimal_columns3:
        for row in ws.iter_rows(min_row=ws.max_row, max_row=ws.max_row, min_col=col, max_col=col):
            for cell in row:
                cell.number_format = "0.000"
def set_column_widths(ws):
    column_widths = [7,10,25,20,10,25,10,10,10,10,10,10,10,10,10,10,15,10,12,15,10,10,15,10] 
    for i, width in enumerate(column_widths, start=1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = width


def get_data(args):
    filters = {
        "start_date": args.from_date,
        "end_date": args.to_date
    }
    filters["custom_agency"] = 'LOGSKIM SOLUTIONS PRIVATE LIMITED'
    month_year = datetime.strptime(args.from_date, "%Y-%m-%d").strftime("%B'%Y")
    row=[]
    data=[
        ["Vendor Name : LOGSKIM SOLUTIONS PRIVATE LIMITED","","","INDUSTRIAS DEL RECAMBIO INDIA PVT LTD"],
        [f"Month of Wage {month_year}"],
        ["Calculation Days 30"],
        ["TRAINEE'S DETAIL","","","","","","ATTENDANCE","","","","FIXED EARNING","","EARNING","","TOTAL DEDUCTIONS","","Net Earning","EMPLOYER CONTRIBUTION","","","TOTAL BILLING AMOUNT","","",""],
        ["Sr-No-","Trainee Code","Trainee Name-","Department","Cost Centre","Date of Joining","Actual Present Days","WEEK OFF"," Payable Days ","Extra Training Hours","Extra Training Hours Rate","Fixed Stipend Per Month","Actual Earning","Earnings of OT","Canteen Deduction","Assesment Fee","Net Earning","WCA","Service Charges @8%","Attendance Bonus","Billing Amount With out GST","GST @18%","Billing Amount With GST","NET PAY "],
    ] 

    reports = frappe.get_all("Salary Slip", filters=filters, fields=["employee","employee_name","department","custom_present_days_holiday","custom_holidays","payment_days","net_pay","name"])
    
    index=1
    totals = [0]*18  

    for re in reports:
        costcenter=frappe.db.get_value("Employee",{"name":re.employee},"payroll_cost_center")
        doj=frappe.db.get_value("Employee",{"name":re.employee},"date_of_joining")
        if doj:
            doj = doj.strftime("%-d-%b-%y") if hasattr(doj, "strftime") else datetime.strptime(doj, "%Y-%m-%d").strftime("%-d-%b-%y")
        stipend=frappe.db.get_value("Employee",{"name":re.employee},"custom_gross")
        wca=frappe.db.get_value("Employee",{"name":re.employee},"custom_insurance")
        ethoursrate=round(stipend/26/8,0)
        # if stipend != 0 and re.payment_days and re.total_working_days:
        #     actualearnings = round((stipend / re.total_working_days) * re.payment_days, 0)
        # else:
        #     actualearnings = 0

        actualearnings=frappe.db.get_value('Salary Detail', {'parent': re.name, 'salary_component': 'Stipend'}, ['amount']) or 0 
        canteen = frappe.db.get_value('Salary Detail', {'parent': re.name, 'salary_component': 'Canteen'}, ['amount']) or 0 

        deductions = frappe.get_all(
            "Salary Detail",
            filters={"parent": re.name, "parentfield": "deductions"},
            fields=["salary_component", "amount"]
        )
        # other_deductions = sum(d.amount for d in deductions if d.salary_component != "Canteen")
        # assesment_fee=frappe.db.get_value('Salary Detail', {'parent': re.name, 'salary_component': 'Assessment Fee'}, ['amount']) or 0 
        assesment_fee=frappe.db.get_value("Employee",{"name":re.employee},"custom_assessment_fee")
        netearnings=actualearnings - canteen
        servicecharge=actualearnings*(8/100)
        attendancebonus = frappe.db.get_value("Salary Detail",{"parent":re.name,"salary_component" : "Attendance Bonus"},["amount"]) or 0
        withoutgst=netearnings+wca+servicecharge+attendancebonus
        gst=withoutgst*(18/100)
        withgst=withoutgst+gst
        net_pay=(netearnings+attendancebonus)-assesment_fee
        tot_ot = frappe.db.get_all(
            'Over Time Request',
            {
                "ot_date": ('between', (args.from_date, args.to_date)),
                "employee": re.employee,
                "docstatus": 1,
                "workflow_state": "Approved"
            },
            ['ot_hour']
        )
        ot = 0
        for t in tot_ot:
            if isinstance(t.ot_hour, str):
                time_obj = datetime.strptime(t.ot_hour, "%H:%M:%S")
                hours = time_obj.hour + time_obj.minute / 60 + time_obj.second / 3600
            elif isinstance(t.ot_hour, timedelta):
                hours = t.ot_hour.total_seconds() / 3600
            else:
                time_obj = t.ot_hour
                hours = time_obj.hour + time_obj.minute / 60 + time_obj.second / 3600
            ot += round(hours, 2)

        eot=round(ot*ethoursrate)

        row=[
            index,
            re.employee,
            re.employee_name,
            re.department,
            costcenter,
            doj,
            re.custom_present_days_holiday,
            re.custom_holidays,
            re.payment_days,
            ot,
            ethoursrate,
            stipend, 
            actualearnings,
            eot,
            canteen,
            assesment_fee,
            netearnings,
            150,
            servicecharge,
            attendancebonus,
            withoutgst,
            gst,
            withgst,
            re.net_pay
        ]
        data.append(row)
        

        numeric = row[6:]
        for i,val in enumerate(numeric):
            if isinstance(val,(int,float)):
                totals[i] += val

        index+=1

    total_row = ["TOTAL","","","","",""] + totals
    data.append(total_row)

    return data

