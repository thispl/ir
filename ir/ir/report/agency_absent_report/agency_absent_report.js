// Copyright (c) 2026, TEAMPROO and contributors
// For license information, please see license.txt

frappe.query_reports["Agency Absent Report"] = {
	"filters": [
		{
			"fieldname": "from_date",
			"label": __("From Date"),
			"fieldtype": "Date",
			"reqd": 1
		},
		{
			"fieldname": "to_date",
			"label": __("To Date"),
			"fieldtype": "Date",
			"reqd": 1
		},
		{
			"fieldname": "employee",
			"label": __("Employee"),
			"fieldtype": "Link",
			"options": "Employee",
		},
		{
			"fieldname": "agency_name",
			"label": __("Agency"),
			"fieldtype": "Link",
			"options": "Agency",
		}

	]
};
