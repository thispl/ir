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
        {"label": "Attendance", "fieldname": "attendance", "fieldtype": "Link", "options": "Attendance", "width": 180},
        {"label": "Attendance Date", "fieldname": "attendance_date", "fieldtype": 'Date', "width": 180},
        {"label": "Status", "fieldname": "status", "fieldtype": 'Data', "width": 180},
    ]

def get_data(filters):
    from_date = filters.get("from_date")
    employee = filters.get("employee")
    department = filters.get("department")
    
    query = """
        SELECT 
            a.employee, 
            e.employee_name, 
            e.department, 
            a.name as attendance,
            a.attendance_date,
            CASE
                WHEN a.status = 'Absent' AND (a.in_time IS NULL AND a.out_time IS NULL) THEN 'Absent'
                WHEN a.status = 'On Leave' THEN a.leave_type
                ELSE NULL
            END AS status
        FROM 
            `tabAttendance` a
        INNER JOIN 
            `tabEmployee` e ON e.name = a.employee        
        WHERE 
            a.attendance_date = %s
            AND a.status IN ('Absent', 'On Leave')
            AND a.docstatus != 2
            AND IFNULL(a.custom_employee_category, '') != ''
    """
    
    query_conditions = [from_date]

    if employee:
        query += " AND a.employee = %s"
        query_conditions.append(employee)
    
    if department:
        query += " AND e.department = %s"
        query_conditions.append(department)

    records = frappe.db.sql(query, query_conditions, as_dict=True)

    data = []
    for record in records:
        if record.status:  
            data.append({
                "employee": record.employee,
                "employee_name": record.employee_name,
                "department": record.department,
                "attendance": record.attendance,
                "attendance_date": record.attendance_date,
                "status": record.status
            })
    
    return data
