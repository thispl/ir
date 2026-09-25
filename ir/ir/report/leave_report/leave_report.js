
// Copyright (c) 2025, TEAMPROO and contributors
// For license information, please see license.txt

frappe.query_reports["Leave Report"] = {
	"filters": [
		{
			"fieldname": "employee",
			"label": __("Employee"),
			"fieldtype": "Link",
			"options": "Employee",
			"get_query": function() {
                return {
                    filters: {
                        status: "Active",
						employment_type: ["not in","Agency"]
                    }
                };
            }
		},
		{
			"fieldname": "month",
			"label": __("Month"),
			"fieldtype": "Select",
			"options": [
				{ "label": "January", "value": "1" },
				{ "label": "February", "value": "2" },
				{ "label": "March", "value": "3" },
				{ "label": "April", "value": "4" },
				{ "label": "May", "value": "5" },
				{ "label": "June", "value": "6" },
				{ "label": "July", "value": "7" },
				{ "label": "August", "value": "8" },
				{ "label": "September", "value": "9" },
				{ "label": "October", "value": "10" },
				{ "label": "November", "value": "11" },
				{ "label": "December", "value": "12" }
			],
			"reqd":1
		},
		{
			"fieldname": "year",
			"label": __("Year"),
			"fieldtype": "Link",
			"options":"Year",
			"reqd":1
		}
	]
};


