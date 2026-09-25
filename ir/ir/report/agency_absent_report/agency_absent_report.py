import frappe
from frappe.utils import add_days

def execute(filters=None):
    columns = get_columns()
    data = get_data(filters)
    return columns, data

def get_columns():
    return [
        {"label": "Employee ID", "fieldname": "employee", "fieldtype": "Link", "options": "Employee", "width": 200},
        {"label": "Employee Name", "fieldname": "employee_name", "fieldtype": "Data", "width": 180},
        {"label": "Department", "fieldname": "department", "fieldtype": "Data", "width": 180},
        {"label": "Agency", "fieldname": "custom_agency_name", "fieldtype": "Data", "width": 180},
        {"label": "Attendance", "fieldname": "attendance", "fieldtype": "Link", "options": "Attendance", "width": 180},
        {"label": "Attendance Date", "fieldname": "attendance_date", "fieldtype": "Date", "width": 180},
        {"label": "Reason", "fieldname": "reason", "fieldtype": "Data", "width": 180},
    ]
def get_data(filters):
    from_date = filters.get("from_date") or add_days(frappe.utils.today(), -7)
    to_date = filters.get("to_date") or frappe.utils.today()
    employee = filters.get("employee")
    agency = filters.get("agency_name") 

    query = """
        SELECT 
            a.employee, 
            a.employee_name, 
            a.department, 
            e.custom_agency_name AS custom_agency_name, 
            a.name as attendance,
            a.attendance_date,
            'Absent' AS reason
        FROM 
            `tabAttendance` a
        JOIN 
            `tabEmployee` e ON a.employee = e.name
        WHERE 
            a.attendance_date BETWEEN %s AND %s
            AND a.status = 'Absent'
            AND e.employment_type = 'Agency'
    """

    query_conditions = [from_date, to_date]

    if employee:
        query += " AND a.employee = %s"
        query_conditions.append(employee)

    if agency: 
        query += " AND e.custom_agency_name = %s"
        query_conditions.append(agency)

    query += " ORDER BY a.attendance_date"

    return frappe.db.sql(query, query_conditions, as_dict=True)