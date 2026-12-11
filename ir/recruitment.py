import re

import frappe
from frappe.model.mapper import get_mapped_doc
from frappe.utils import cstr, flt, getdate, today



def first_value(*values):
	for value in values:
		if value not in (None, ""):
			return value


def short_text(value, length=140):
	value = cstr(value).strip()
	return value[:length] if value else None


def first_line(value):
	return short_text(cstr(value).strip().splitlines()[0] if cstr(value).strip() else None)


def set_if_value(doc, fieldname, value):
	if value not in (None, "") and doc.meta.get_field(fieldname):
		doc.set(fieldname, value)


def valid_select_value(doc, fieldname, value):
	if value in (None, ""):
		return None

	field = doc.meta.get_field(fieldname)
	if not field or field.fieldtype != "Select":
		return None

	options = [x.strip() for x in cstr(field.options).splitlines() if x.strip()]
	return value if value in options else None



def extract_year(value):
	match = re.search(r"\b(19|20)\d{2}\b", cstr(value))
	return int(match.group(0)) if match else None


def duration_label(from_date, to_date):
	if not from_date or not to_date:
		return None

	start = getdate(from_date)
	end = getdate(to_date)
	if end < start:
		return None

	months = (end.year - start.year) * 12 + end.month - start.month
	if end.day < start.day:
		months -= 1
	months = max(months, 0)
	years, remaining_months = divmod(months, 12)

	if years and remaining_months:
		return f"{years} years {remaining_months} months"
	if years:
		return f"{years} years"
	return f"{remaining_months} months"


def append_native_education_rows(applicant, target):
	target.set("education", [])
	for row in applicant.get("applicant_education") or []:
		class_parts = []
		if row.get("class_grade_division"):
			class_parts.append(cstr(row.class_grade_division))
		if row.get("marks_aggregate_percent") not in (None, ""):
			class_parts.append(f"{flt(row.marks_aggregate_percent)}%")

		target.append(
			"education",
			{
				"school_univ": row.get("institution_with_full_address") or row.get("university_board"),
				"qualification": row.get("qualification"),
				"year_of_passing": extract_year(row.get("month_year_of_passing")),
				"class_per": " - ".join(class_parts) or None,
				"maj_opt_subj": row.get("principal_subjects"),
			},
		)


def append_native_work_history_rows(applicant, target):
	target.set("external_work_history", [])

	if applicant.get("organization_name"):
		target.append(
			"external_work_history",
			{
				"company_name": short_text(applicant.organization_name),
				"designation": short_text(applicant.present_position or applicant.joined_as),
				"salary": applicant.get("annual_salary"),
				"address": applicant.get("organization_full_address"),
				"total_experience": duration_label(applicant.get("joining_date"), today()),
			},
		)

	for row in applicant.get("applicant_previous_assignments") or []:
		target.append(
			"external_work_history",
			{
				"company_name": first_line(row.get("organisation_with_address")),
				"designation": short_text(row.get("position_held_and_brief_description_of_work")),
				"salary": row.get("annual_salary"),
				"address": row.get("organisation_with_address"),
				"total_experience": duration_label(row.get("period_from"), row.get("period_to")),
			},
		)


def address_with_pin(address, pin_code):
	address = cstr(address).strip()
	pin_code = cstr(pin_code).strip()
	if address and pin_code and pin_code not in address:
		return f"{address}\nPIN: {pin_code}"
	return address or None


def family_background_text(applicant):
	lines = []
	for label, value in (
		("Father", applicant.get("father_name")),
		("Father's Occupation", applicant.get("father_occupation")),
		("Mother", applicant.get("mother_name")),
		("Mother's Occupation", applicant.get("mother_occupation")),
		("Brother/Sister", applicant.get("brother_sister_details")),
		("Brother/Sister Occupation", applicant.get("brother_sister_occupation")),
		("Spouse", applicant.get("spouse_name")),
		("Spouse Occupation", applicant.get("spouse_occupation")),
	):
		if value not in (None, ""):
			lines.append(f"{label}: {value}")

	children = []
	for label, value in (
		("Children", applicant.get("number_of_children")),
		("Sons", applicant.get("number_of_sons")),
		("Daughters", applicant.get("number_of_daughters")),
	):
		if value not in (None, ""):
			children.append(f"{label}: {value}")
	if children:
		lines.append(", ".join(children))

	return "\n".join(lines) or None


def health_details_text(applicant):
	lines = []
	for label, value in (
		("Chronic / Major Illness", applicant.get("chronic_major_illness")),
		("Handicaps", applicant.get("handicaps")),
		("Height", applicant.get("height_cm")),
		("Weight", applicant.get("weight_kg")),
		("Eyesight Right", applicant.get("eyesight_right")),
		("Eyesight Left", applicant.get("eyesight_left")),
	):
		if value not in (None, ""):
			lines.append(f"{label}: {value}")
	return "\n".join(lines) or None


def set_employee_values_from_applicant(applicant, target):
	target.first_name = applicant.applicant_name
	target.employee_name = applicant.applicant_name
	target.job_applicant = applicant.name

	contact_number = first_value(
		applicant.get("mobile_number"),
		applicant.get("phone_number"),
		applicant.get("residence_phone_number"),
		applicant.get("office_phone_number"),
	)
	set_if_value(target, "cell_number", contact_number)
	set_if_value(target, "personal_email", applicant.get("email_id"))
	if applicant.get("email_id"):
		target.prefered_contact_email = "Personal Email"
		target.prefered_email = applicant.email_id

	for source_field, target_field in (
		("gender", "gender"),
		("date_of_birth", "date_of_birth"),
		("passport_size_photograph", "image"),
		("pan_number", "pan_number"),
		("father_name", "father_name"),
		("cover_letter", "bio"),
		("age_years", "custom_age"),
		("joining_time_required_days", "notice_number_of_days"),
		("currency", "salary_currency"),
	):
		set_if_value(target, target_field, applicant.get(source_field))

	blood_group = valid_select_value(target, "blood_group", applicant.get("blood_group"))
	set_if_value(target, "blood_group", blood_group)
	nationality = valid_select_value(target, "custom_nationality", applicant.get("nationality"))
	set_if_value(target, "custom_nationality", nationality)

	set_if_value(target, "current_address", address_with_pin(applicant.get("address_for_correspondence"), applicant.get("pin_code")))
	set_if_value(target, "permanent_address", applicant.get("permanent_address"))
	set_if_value(target, "family_background", family_background_text(applicant))
	set_if_value(target, "health_details", health_details_text(applicant))
	set_if_value(target, "custom_remarks", applicant.get("remarks"))

	append_native_education_rows(applicant, target)
	append_native_work_history_rows(applicant, target)


@frappe.whitelist()
def make_employee(source_name, target_doc=None):
	def set_missing_values(source, target):
		applicant = frappe.get_doc("Job Applicant", source.job_applicant)
		if not target.get("designation"):
			target.designation = applicant.get("designation")
		set_employee_values_from_applicant(applicant, target)

	return get_mapped_doc(
		"Job Offer",
		source_name,
		{
			"Job Offer": {
				"doctype": "Employee",
				"field_map": {
					"applicant_name": "employee_name",
					"offer_date": "scheduled_confirmation_date",
				},
			}
		},
		target_doc,
		set_missing_values,
	)
