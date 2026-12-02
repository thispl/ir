
# Copyright (c) 2025, TEAMPROO and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils.data import getdate
from calendar import monthrange
from hrms.hr.doctype.leave_application.leave_application import get_number_of_leave_days

def execute(filters=None):
    columns = get_columns()
    data = get_data(filters)
    return columns, data

def get_columns():
    leave_types = frappe.db.get_all("Leave Type", fields=["name"])
    columns = [
        _("Employee") + ":Data:100",
        _("Employee Name") + ":Data:200",
        _("Department") + ":Data:150",
    ]
    for leave in leave_types:
        columns.append(_(leave.name) + ":Float:140")
    columns.append(_("Total") + ":Float:120")
    return columns

def get_data(filters):
    if not filters.get("month") or not filters.get("year"):
        return []

    month = int(filters.get("month"))
    year = int(filters.get("year"))
    month_start = getdate(f"{year}-{month:02d}-01")
    month_end = getdate(f"{year}-{month:02d}-{monthrange(year, month)[1]}")

    leave_types = frappe.db.get_all("Leave Type", fields=["name"])

    employee_filter = {"employment_type":["not in","Agency"]}
    or_filters = [{"status": "Active"}, {"relieving_date": (">=", month_start)}]
    if filters.get("employee"):
        employee_filter["employee"] = filters.get("employee")

    employees = frappe.db.get_all(
        "Employee",
        filters=employee_filter,
        or_filters=or_filters,
        fields=["employee", "employee_name", "department"],
    )
    data = []

    for emp in employees:
        row = [emp.employee, emp.employee_name, emp.department]
        total_leave = 0.0

        for leave in leave_types:
            leave_apps = frappe.db.get_all(
                "Leave Application",
                filters={
                    "employee": emp.employee,
                    "leave_type": leave.name,
                    "status": "Approved",
                    "from_date": ("<=", month_end),
                    "to_date": (">=", month_start),
                },
                fields=["from_date", "to_date", "employee", "leave_type", "half_day", "half_day_date"]
            )

            leave_days = 0
            for app in leave_apps:
                start = max(getdate(app.from_date), month_start)
                end = min(getdate(app.to_date), month_end)
                leave_days += get_number_of_leave_days(
                    app.employee, app.leave_type, start, end, app.half_day, app.half_day_date
                )

            row.append(leave_days)
            total_leave += leave_days

        row.append(total_leave)
        data.append(row)

    return data




