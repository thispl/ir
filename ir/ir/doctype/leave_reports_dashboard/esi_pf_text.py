from io import BytesIO
import frappe

@frappe.whitelist()
def download_esi_txt(from_date, to_date):
    filename = 'PF_Text_File'
    build_txt_response(filename, from_date, to_date)

def build_txt_response(filename, from_date, to_date):
    txt_file = make_txt(from_date, to_date)
    frappe.response['filename'] = f"{filename}.txt"
    frappe.response['filecontent'] = txt_file.getvalue()
    frappe.response['type'] = 'binary'

def make_txt(from_date, to_date):
    txt_file = BytesIO()

    # Fetch Salary Slips
    salary_slips = frappe.db.get_all(
        'Salary Slip',
        filters={
            'docstatus': ('!=', '2'),
            'custom_agency': '',
            'start_date': from_date,
            'end_date': to_date
        },
        fields=['name', 'employee_name', 'gross_pay', 'employee', 'leave_without_pay']
    )

    # Fetch Employee UANs
    employee_uans = frappe.db.get_all(
        'Employee',
        filters={
            'name': ['in', [slip.employee for slip in salary_slips]],
            'status': 'Active'
        },
        fields=['name', 'uan_no', 'custom_not_applicable_for_pension']
    )

    # Create lookup dictionary
    uan_dict = {emp['name']: emp for emp in employee_uans}

    for slip in salary_slips:
        # Get earnings from Salary Detail
        earnings = frappe.db.get_all(
            'Salary Detail',
            filters={'parent': slip.name},
            fields=['amount', 'salary_component']
        )

        # Employee data
        employee_data = uan_dict.get(slip.employee)
        uan_no = employee_data['uan_no'] if employee_data and employee_data['uan_no'] else ''
        not_applicable = employee_data['custom_not_applicable_for_pension'] if employee_data else 0

        # Basic and PF
        basic_salary = next((e['amount'] for e in earnings if e['salary_component'] == 'Basic'), 0)
        pf_deduction = next((e['amount'] for e in earnings if e['salary_component'] == 'EPF'), 0)

        # Cap Basic at 15000 if gross >= 21000
        capped_basic_salary = 15000 if slip.gross_pay >= 21000 else basic_salary

        # EPS wages and contributions
        eps_wages = 0 if not_applicable else capped_basic_salary
        eps_contribution = 0 if not_applicable else round(capped_basic_salary * 0.0833, 0)
        epf_eps_diff = 0 if not_applicable else round(capped_basic_salary * 0.0367, 0)

        # Row format
        row = f"{uan_no}#~#{slip.employee_name}#~#{round(slip.gross_pay, 0)}#~#{capped_basic_salary}#~#{eps_wages}#~#{capped_basic_salary}#~#0#~#0"

        txt_file.write((row + "\n").encode('utf-8'))

    txt_file.seek(0)
    return txt_file
