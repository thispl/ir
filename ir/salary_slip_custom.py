import frappe

@frappe.whitelist()
def total_fixed_value(employee, name):
    fixed_value = 0
    slip = frappe.get_doc("Salary Slip", name)
    for i in slip.earnings:
        component = frappe.db.get_value('Salary Component', {"name": i.salary_component}, 'custom_field_in_employee_mis')
        if component:
            value = frappe.db.get_value('Employee', {"name": employee}, component)
            if value:
                fixed_value += value
    return fixed_value 
