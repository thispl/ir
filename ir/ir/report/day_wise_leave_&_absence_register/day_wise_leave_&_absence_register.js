// Copyright (c) 2024, TEAMPROO and contributors
// For license information, please see license.txt

frappe.query_reports["Day-wise Leave & Absence Register"] = {
	"filters": [
		{
			"fieldname": "from_date",
			"label": __("From Date"),
			"fieldtype": "Date",
			"reqd": 1
		},	
		{
		"fieldname": "employee",
		"label": __("Employee"),
		"fieldtype": "Link",
		"options": "Employee",
		"on_change": function() {
			let emp = frappe.query_report.get_filter_value("employee");
			if (emp) {
				frappe.db.get_value("Employee", emp, "employee_name", (r) => {
					if (r && r.employee_name) {
						frappe.query_report.set_filter_value("employee_name", r.employee_name);
					}
				});
			} else {
				frappe.query_report.set_filter_value("employee_name", "");
			}
		}
	},
	{
		"fieldname": "employee_name",
		"label": __("Employee Name"),
		"fieldtype": "Data",
		"read_only": 1
	},
	{
		"fieldname": "department",
		"label": __("Department"),
		"fieldtype": "Link",
		"options": "Department"
	}	



	]
};
