
import frappe

@frappe.whitelist()
def ot_agency_status(doc, method):
    if doc.agency_employee == 1:
        frappe.db.set_value("Over Time Request",doc.name,"workflow_state","HR Pending")