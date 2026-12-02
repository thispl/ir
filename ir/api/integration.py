import frappe
from frappe.permissions import add_permission
from frappe.utils import cint

API_ROLE = "API Integration"
API_USER = "api.integration@irecambioindia.com"

EMPLOYEE_FIELDS = [
	"name", "employee_number", "employee_name", "department", "designation",
	"reports_to", "company_email", "prefered_email", "personal_email",
	"employment_type", "payroll_cost_center", "custom_employee_category", "custom_group",
	"date_of_joining", "relieving_date", "status",
]

ATTENDANCE_FIELDS = [
	"name", "employee", "employee_name", "attendance_date", "status",
	"department", "shift", "custom_assigned_shift", "working_hours",
	"custom_over_time_hours", "custom_employee_category", "in_time", "out_time",
	"docstatus",
]


def _employee_payload(emp, superior_name=None):
	return {
		"employee_id": emp.get("name"),
		"employee_number": emp.get("employee_number"),
		"employee_name": emp.get("employee_name"),
		"department": emp.get("department"),
		"designation": emp.get("designation"),
		"superior_id": emp.get("reports_to"),
		"superior_name": superior_name,
		"email": emp.get("company_email") or emp.get("prefered_email") or emp.get("personal_email"),
		"collar_type": emp.get("custom_employee_category"),
		"employee_category": emp.get("custom_group"),
		"employment_type": emp.get("employment_type"),
		"cost_center": emp.get("payroll_cost_center"),
		"date_of_employment": emp.get("date_of_joining"),
		"end_of_employment": emp.get("relieving_date"),
		"status": emp.get("status"),
	}


def _paging(limit_start=0, limit_page_length=100):
	limit_start = max(cint(limit_start), 0)
	limit_page_length = min(max(cint(limit_page_length), 1), 1000)
	return limit_start, limit_page_length


@frappe.whitelist()
def get_employee(employee_id):
	if not employee_id:
		frappe.throw("employee_id is required", frappe.MandatoryError)
	emp = frappe.get_doc("Employee", employee_id)
	superior_name = frappe.db.get_value("Employee", emp.reports_to, "employee_name") if emp.reports_to else None
	return {"data": _employee_payload(emp.as_dict(), superior_name)}


@frappe.whitelist()
def get_employees(status="Active", department=None, designation=None, collar_type=None,
		employee_category=None, employment_type=None, superior_id=None,
		limit_start=0, limit_page_length=100):
	filters = {}
	if status and status != "All":
		filters["status"] = status
		if status == "Active":
			filters["relieving_date"] = ["is", "not set"]
		elif status in ("Left", "Abscond", "Retired"):
			filters["relieving_date"] = ["is", "set"]
	if department:
		filters["department"] = department
	if designation:
		filters["designation"] = designation
	if collar_type:
		filters["custom_employee_category"] = collar_type
	if employee_category:
		filters["custom_group"] = employee_category
	if employment_type:
		filters["employment_type"] = employment_type
	if superior_id:
		filters["reports_to"] = superior_id

	limit_start, limit_page_length = _paging(limit_start, limit_page_length)
	rows = frappe.get_list(
		"Employee", filters=filters, fields=EMPLOYEE_FIELDS,
		order_by="name asc", limit_start=limit_start, limit_page_length=limit_page_length,
	)

	superior_ids = list({r["reports_to"] for r in rows if r.get("reports_to")})
	superior_names = {}
	if superior_ids:
		for s in frappe.get_list("Employee", filters={"name": ["in", superior_ids]}, fields=["name", "employee_name"]):
			superior_names[s["name"]] = s["employee_name"]

	data = [_employee_payload(r, superior_names.get(r.get("reports_to"))) for r in rows]
	return {
		"data": data,
		"total_count": frappe.db.count("Employee", filters=filters),
		"limit_start": limit_start,
		"limit_page_length": limit_page_length,
	}


@frappe.whitelist()
def get_attendance(from_date=None, to_date=None, employee_id=None, department=None,
		collar_type=None, employee_category=None, status=None, shift=None, docstatus=None,
		limit_start=0, limit_page_length=100):
	filters = {}
	if from_date and to_date:
		filters["attendance_date"] = ["between", [from_date, to_date]]
	elif from_date:
		filters["attendance_date"] = [">=", from_date]
	elif to_date:
		filters["attendance_date"] = ["<=", to_date]
	if employee_id:
		filters["employee"] = employee_id
	if department:
		filters["department"] = department
	if collar_type:
		filters["custom_employee_category"] = collar_type
	if employee_category:
		group_emp_ids = frappe.get_list("Employee", filters={"custom_group": employee_category}, pluck="name")
		if employee_id:
			if employee_id not in group_emp_ids:
				return {"data": [], "total_count": 0, "limit_start": 0, "limit_page_length": limit_page_length}
		elif group_emp_ids:
			filters["employee"] = ["in", group_emp_ids]
		else:
			return {"data": [], "total_count": 0, "limit_start": 0, "limit_page_length": limit_page_length}
	if status:
		if "," in status:
			filters["status"] = ["in", [s.strip() for s in status.split(",")]]
		else:
			filters["status"] = status
	if shift:
		filters["shift"] = shift
	if docstatus not in (None, ""):
		filters["docstatus"] = cint(docstatus)
	else:
		filters["docstatus"] = ["!=", 2]

	limit_start, limit_page_length = _paging(limit_start, limit_page_length)
	rows = frappe.get_list(
		"Attendance", filters=filters, fields=ATTENDANCE_FIELDS,
		order_by="attendance_date asc, employee asc",
		limit_start=limit_start, limit_page_length=limit_page_length,
	)

	emp_ids = list({r["employee"] for r in rows if r.get("employee")})
	emp_map = {}
	if emp_ids:
		for e in frappe.get_list("Employee", filters={"name": ["in", emp_ids]},
				fields=["name", "payroll_cost_center", "employment_type", "custom_group"]):
			emp_map[e["name"]] = e

	shift_names = list({r["shift"] for r in rows if r.get("shift")})
	shift_map = {}
	if shift_names:
		for s in frappe.get_list("Shift Type", filters={"name": ["in", shift_names]},
				fields=["name", "start_time", "end_time"]):
			shift_map[s["name"]] = s

	data = []
	for r in rows:
		emp = emp_map.get(r.get("employee"), {})
		shift = shift_map.get(r.get("shift"), {})
		data.append({
			"attendance_id": r.get("name"),
			"employee_id": r.get("employee"),
			"employee_name": r.get("employee_name"),
			"attendance_date": r.get("attendance_date"),
			"attendance_status": r.get("status"),
			"employee_category": emp.get("custom_group"),
			"collar_type": r.get("custom_employee_category"),
			"cost_center": emp.get("payroll_cost_center"),
			"department": r.get("department"),
			"shift": r.get("shift"),
			"assigned_shift": r.get("custom_assigned_shift"),
			"shift_start_time": shift.get("start_time"),
			"shift_end_time": shift.get("end_time"),
			"total_working_hours": r.get("working_hours"),
			"ot_hours": r.get("custom_over_time_hours"),
			"in_time": r.get("in_time"),
			"out_time": r.get("out_time"),
			"docstatus": r.get("docstatus"),
		})

	return {
		"data": data,
		"total_count": frappe.db.count("Attendance", filters=filters),
		"limit_start": limit_start,
		"limit_page_length": limit_page_length,
	}


def setup_api_user(email=API_USER):
	"""One-time setup, run via: bench --site <site> execute ir.api.integration.setup_api_user

	Creates a read-only 'API Integration' role (Employee / Attendance / Shift Type),
	the integration user, and generates API key/secret. Not whitelisted - cannot be
	called over HTTP.
	"""
	frappe.set_user("Administrator")

	if not frappe.db.exists("Role", API_ROLE):
		frappe.get_doc({"doctype": "Role", "role_name": API_ROLE, "desk_access": 0}).insert(ignore_permissions=True)

	for doctype in ("Employee", "Attendance", "Shift Type"):
		if not frappe.db.exists("Custom DocPerm", {"parent": doctype, "role": API_ROLE, "permlevel": 0}):
			add_permission(doctype, API_ROLE)

	if frappe.db.exists("User", email):
		user = frappe.get_doc("User", email)
	else:
		user = frappe.get_doc({
			"doctype": "User",
			"email": email,
			"first_name": "API Integration",
			"enabled": 1,
			"user_type": "System User",
			"send_welcome_email": 0,
			"roles": [{"role": API_ROLE}],
		}).insert(ignore_permissions=True)
		user = frappe.get_doc("User", email)

	if not any(r.role == API_ROLE for r in user.roles):
		user.append("roles", {"role": API_ROLE})

	api_key = user.api_key or frappe.generate_hash(length=15)
	api_secret = frappe.generate_hash(length=15)
	user.api_key = api_key
	user.api_secret = api_secret
	user.save(ignore_permissions=True)
	frappe.db.commit()

	return {"user": email, "role": API_ROLE, "api_key": api_key, "api_secret": api_secret}
