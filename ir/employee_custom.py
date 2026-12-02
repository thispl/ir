import frappe
from frappe import get_doc
from frappe.utils import getdate
from datetime import datetime
from frappe.utils import get_first_day, get_last_day, format_datetime,get_url_to_form
from frappe.utils.data import date_diff, now_datetime, nowdate, today, add_days,comma_sep
from frappe.model.naming import parse_naming_series
import re
from frappe.utils import get_url_to_form,money_in_words
from frappe.utils import money_in_words
from frappe.utils import date_diff, add_months, today,nowtime,nowdate,format_date
from datetime import date, datetime,timedelta
import math
from frappe import _
from time import strptime
from datetime import datetime,time

        
@frappe.whitelist()
def update_employee_number(doc, new_name, old_name, merge, method):
    frappe.db.set_value("Employee",doc.name,"employee_number",doc.name)
    
def validate_bank_ac_no(doc, method):
    if doc.bank_ac_no and len(str(doc.bank_ac_no)) != 15:
        frappe.throw("Only input 15 digits; less than or greater than 15 is not allowed.")
        
@frappe.whitelist()
def validate_bio_number(doc,method):
    if doc.attendance_device_id:
        if doc.name != "T0001" and doc.name != "S0001" and doc.name != "VIS0001" and doc.name != "VEN0001":
            exists = frappe.db.exists("Employee", {
                "attendance_device_id": doc.attendance_device_id,
                "name": ["!=", doc.name]
            })
            if exists:
                frappe.throw("Attendance Device ID already exists.")    
                
@frappe.whitelist()
def calculate_salary_details(doc, method=None):
    if doc.name in ("S1637", "S1638", "S1636"):
        return

    gross = frappe.utils.flt(doc.custom_gross)
    if not gross:
        return

    category = doc.custom_employee_category

    if category in ("Grey Collar", "White Collar"):
        basic = gross * 0.7
        doc.custom_basic = basic
        hra = basic * 0.35
        doc.custom_hra = hra

        if gross < 20001:
            doc.custom_conveyance = 600
        elif gross < 35001:
            doc.custom_conveyance = 800
        else:
            doc.custom_conveyance = 1600

        tot = frappe.utils.flt(doc.custom_basic) + frappe.utils.flt(doc.custom_hra) + frappe.utils.flt(doc.custom_conveyance)
        doc.custom_cca = gross - tot

        if frappe.utils.flt(doc.custom_basic) < 25000:
            doc.custom_pf = frappe.utils.flt(doc.custom_basic) * 0.13
        else:
            doc.custom_pf = 3250

        if gross < 21000:
            doc.custom_esi = gross * 0.0325
        else:
            doc.custom_esi = 0

        doc.custom_bonus = frappe.utils.flt(doc.custom_basic) * 0.0833
        doc.custom_gratuity = ((frappe.utils.flt(doc.custom_basic) / 26.0) * 15.0) / 12.0
        doc.ctc = gross + frappe.utils.flt(doc.custom_pf) + frappe.utils.flt(doc.custom_esi) + frappe.utils.flt(doc.custom_gratuity) + frappe.utils.flt(doc.custom_bonus)

    elif category == "Blue Collar":
        basic = gross * 0.7
        doc.custom_basic = basic
        hra = gross * 0.30
        doc.custom_hra = hra

        if frappe.utils.flt(doc.custom_basic) < 25000:
            doc.custom_pf = frappe.utils.flt(doc.custom_basic) * 0.13
        else:
            doc.custom_pf = 3250

        if gross < 21000:
            doc.custom_esi = gross * 0.0325
        else:
            doc.custom_esi = 0

        doc.custom_bonus = frappe.utils.flt(doc.custom_basic) * 0.0833
        doc.custom_gratuity = ((frappe.utils.flt(doc.custom_basic) / 26.0) * 15.0) / 12.0
        doc.ctc = gross + frappe.utils.flt(doc.custom_pf) + frappe.utils.flt(doc.custom_esi) + frappe.utils.flt(doc.custom_gratuity) + frappe.utils.flt(doc.custom_bonus)

@frappe.whitelist()
def add_salary_history(doc, method):

    if doc.is_new():
        return

    salary_fields = [
        "custom_gross","ctc","custom_basic","custom_hra","custom_cca",
        "custom_conveyance","custom_dearness_allowance",
        "custom_special_allowance","custom_other_allowance",
        "custom_pf","custom_esi","custom_gratuity",
        "custom_bonus","custom_service_charges","custom_canteen",
        "custom_overtime_amount","custom_insurance","custom_assessment_fee"
    ]

    old_doc = doc.get_doc_before_save()  

    if not old_doc:
        return

    updated = False

    for f in salary_fields:
        old_value = old_doc.get(f) or 0
        new_value = doc.get(f) or 0

        if old_value != new_value:
            updated = True
            break

    if updated:
        row = doc.append("custom_salary_history", {})
        row.date = frappe.utils.nowdate()

        for f in salary_fields:
            row.set(f, old_doc.get(f) or 0)
            
@frappe.whitelist()
def emp_details_history(doc, method):

    if doc.is_new():
        return

    emp_fields = ["department","designation","custom_employee_category","employment_type", "employee_number"]

    old_doc = doc.get_doc_before_save()

    if not old_doc:
        return

    updated = False

    for f in emp_fields:
        if old_doc.get(f) != doc.get(f):
            updated = True
            break

    if updated:
        row = doc.append("custom_employee_details_history", {})
        row.date = frappe.utils.nowdate()

        for f in emp_fields:
            value = old_doc.get(f)

            if value not in [None, ""]:
                row.set(f, value)
                
@frappe.whitelist()             
def education_experience_update(doc, method):

    doc.set("custom_education", [])
    doc.set("custom_previous_experience", [])

    for edu in doc.education:
        doc.append("custom_education", {
            "school_univ": edu.school_univ,
            "qualification": edu.qualification,
            "level": edu.level,
            "year_of_passing": edu.year_of_passing,
            "class_per":edu.class_per,
            "maj_opt_subj":edu.maj_opt_subj
        })

    for exp in doc.external_work_history:
        doc.append("custom_previous_experience", {
            "company_name": exp.company_name,
            "designation": exp.designation,
            "salary": exp.salary,
            "address": exp.address,
            "contact":exp.contact,
            "total_experience":exp.total_experience
        })



def create_curent_experience():
	job = frappe.db.exists('Scheduled Job Type', 'comp_req')
	if not job:
		sjt = frappe.new_doc("Scheduled Job Type")
		sjt.update({
			"method": 'ir.comp_off_custom.comp_req',
			"frequency": 'Cron',
			"cron_format": '00 00 * * *'
		})
		sjt.save(ignore_permissions=True)     
        

@frappe.whitelist()
def update_emp_current_exp_new():
    today_date = getdate(today())

    employees = frappe.db.sql("""
        SELECT name, date_of_joining 
        FROM `tabEmployee`
        WHERE date_of_joining IS NOT NULL
    """, as_dict=True)
    
    # employees = frappe.db.sql("""
    #     SELECT name, date_of_joining 
    #     FROM `tabEmployee`
    #     WHERE name = %s
    # """, ("S1554",), as_dict=True)


    for emp in employees:
        doj = getdate(emp.date_of_joining)

        years = today_date.year - doj.year
        months = today_date.month - doj.month
        days = today_date.day - doj.day

        if days < 0:
            months -= 1
            
        if months < 0:
            years -= 1
            months += 12

        experience = f"{years} year{'s' if years != 1 else ''} {months} month{'s' if months != 1 else ''}"

        frappe.db.set_value('Employee', emp.name, 'custom_current_experience', experience)
        
@frappe.whitelist()
def update_new_salary(category,agency):
    name = frappe.get_doc("Agency",agency)
    for i in name.agency_wages:
        if i.designation == category:
            return i.basic,i.special_allowance,i.dearness_allowance , i.travel_allowance_amount,i.gross,i.ctc,i.earning_provident_fund_13,i.earning_esi_325 , i.service_charge,i.canteen,i.overtime,i.other_allowance,i.insurance,i.assessment_fee

@frappe.whitelist()
def get_designation(name):
    doc = frappe.get_doc("Agency", name)
    states = [state.designation for state in doc.agency_wages]
    return states

@frappe.whitelist()
def set_naming(employee_category):
    if frappe.db.exists("Employee", {'custom_employee_category': employee_category}):
        if employee_category in ('Blue Collar'):
            query = frappe.db.sql("""
                    SELECT name FROM `tabEmployee`
                    WHERE custom_employee_category = '%s'
                    ORDER BY name DESC
                    """ % (employee_category), as_dict=1)[0]
            input_string = query['name']
            match = re.search(r'(\d+)$', input_string)
            if match:
                number = match.group(1)
                leng = int(number) + 1
                str_len = str(leng)
                lengt = len(str_len)
                ty = str(lengt)

                if ty == "3":
                    code = "W" + "0" + str(leng)
                elif ty == "2":
                    code = "W" + "00" + str(leng)
                elif ty == "1":
                    code = "W" + "000" + str(leng)
                else:
                    code = "W" + str(leng)
        
        else:
            query = frappe.db.sql("""
                SELECT name FROM `tabEmployee`
                WHERE custom_employee_category in ('White Collar','Grey Collar')
                ORDER BY name DESC
                """, as_dict=1)[0]

            input_string = query['name']
            match = re.search(r'(\d+)$', input_string)

            if match:
                number = match.group(1)
                leng = int(number) + 1
                str_len = str(leng)
                lengt = len(str_len)
                ty = str(lengt)

                if ty == "3":
                    code = "S" + "0" + str(leng)
                elif ty == "2":
                    code = "S" + "00" + str(leng)
                elif ty == "1":
                    code = "S" + "000" + str(leng)
                else:
                    code = "S" + str(leng)

        return code


from datetime import timedelta, time
@frappe.whitelist()
def check_holiday(date, emp):
    holiday_list = frappe.db.get_value('Employee', {'name': emp}, 'holiday_list')
    holiday = frappe.db.sql("""SELECT `tabHoliday`.holiday_date, `tabHoliday`.weekly_off
                             FROM `tabHoliday List`
                             LEFT JOIN `tabHoliday` ON `tabHoliday`.parent = `tabHoliday List`.name
                             WHERE `tabHoliday List`.name = %s AND holiday_date = %s""",
                            (holiday_list, date), as_dict=True)
    doj = frappe.db.get_value("Employee", {'name': emp}, "date_of_joining")
    status = ''
    if holiday:
        return holiday

#Create OT Request check with below conditions
@frappe.whitelist()
def update_ot_request(from_date,to_date):
    attendance = frappe.get_all("Attendance", {"attendance_date":("between",(from_date,to_date))}, ["*"])
    for i in attendance:
        doc = frappe.get_doc("Attendance",i.name)
        date = doc.attendance_date
        hh= check_holiday(date,doc.employee)
        # shift = attendance.get("shift")
        employement_type = frappe.db.get_value("Employee",{"name":doc.employee},["employment_type"])
        if not employement_type =="Agency":
            if not hh:
                if doc.custom_employee_category =="White Collar":
                    applicable = frappe.db.get_value("Employee",{"name":doc.employee},["custom_ot_applicable"])
                    if applicable ==1:
                        if doc.shift and doc.in_time and doc.out_time:
                            if doc.status == "Half Day" or doc.status == "Present":
                                if isinstance(doc.custom_ot_hours, str):
                                    custom_ot_hours = datetime.strptime(doc.custom_ot_hours, '%H:%M:%S')
                                    ot_timedelta = timedelta(hours=custom_ot_hours.hour, minutes=custom_ot_hours.minute, seconds=custom_ot_hours.second)
                                else:
                                    ot_timedelta = doc.custom_ot_hours
                                if ot_timedelta and ot_timedelta > timedelta(hours=0, minutes=0, seconds=0):
                                    
                                    if not frappe.db.exists("Over Time Request", {'employee': doc.employee, 'ot_date': date}):
                                        req = frappe.new_doc("Over Time Request")
                                        req.employee = doc.employee
                                        req.normal_employee = 1
                                        req.ot_date = date
                                        req.ot_hour = doc.custom_ot_hours
                                        req.planned_hour = time(0, 0, 0)
                                        req.shift = doc.shift
                                        req.save(ignore_permissions=True)
                                        frappe.db.commit()
                                        print(req.name)
                                            
                                    else:
                                        value =frappe.db.get_value("Over Time Request", {'employee': doc.employee, 'ot_date': date,"docstatus":("!=",2)},["name"])
                                        if value:
                                            document = frappe.get_doc("Over Time Request",value)
                                            document.ot_hour = doc.custom_ot_hours
                                            document.save(ignore_permissions=True)
                                            frappe.db.commit()

                elif not doc.custom_employee_category =="White Collar":
                    if doc.shift and doc.in_time and doc.out_time:
                        if doc.status == "Half Day" or doc.status == "Present":
                            if isinstance(doc.custom_ot_hours, str):
                                custom_ot_hours = datetime.strptime(doc.custom_ot_hours, '%H:%M:%S')
                                ot_timedelta = timedelta(hours=custom_ot_hours.hour, minutes=custom_ot_hours.minute, seconds=custom_ot_hours.second)
                            else:
                                ot_timedelta = doc.custom_ot_hours
                            if ot_timedelta and ot_timedelta > timedelta(hours=0, minutes=0, seconds=0):                            
                                if not frappe.db.exists("Over Time Request", {'employee': doc.employee, 'ot_date': date}):
                                    req = frappe.new_doc("Over Time Request")
                                    req.employee = doc.employee
                                    req.normal_employee = 1
                                    req.ot_date = date
                                    req.ot_hour = doc.custom_ot_hours
                                    req.planned_hour = time(0, 0, 0)
                                    req.shift = doc.shift
                                    req.save(ignore_permissions=True)
                                    frappe.db.commit()
                                    print(req.name)
                                
                                else:
                                    value =frappe.db.get_value("Over Time Request", {'employee': doc.employee, 'ot_date': date,"docstatus":("!=",2)},["name"])
                                    if value:
                                        document = frappe.get_doc("Over Time Request",value)
                                        document.ot_hour = doc.custom_ot_hours
                                        document.save(ignore_permissions=True)
                                        frappe.db.commit()    
            else:
                if doc.custom_employee_category =="White Collar":
                    applicable = frappe.db.get_value("Employee",{"name":doc.employee},["custom_ot_applicable"])
                    if applicable ==1:
                        if doc.shift and doc.in_time and doc.out_time:
                            if isinstance(doc.custom_ot_hours, str):
                                custom_ot_hours = datetime.strptime(doc.custom_ot_hours, '%H:%M:%S')
                                ot_timedelta = timedelta(hours=custom_ot_hours.hour, minutes=custom_ot_hours.minute, seconds=custom_ot_hours.second)
                            else:
                                ot_timedelta = doc.custom_ot_hours
                            if ot_timedelta and ot_timedelta > timedelta(hours=0, minutes=0, seconds=0):
                                
                                if not frappe.db.exists("Over Time Request", {'employee': doc.employee, 'ot_date': date}):
                                    req = frappe.new_doc("Over Time Request")
                                    req.employee = doc.employee
                                    req.normal_employee = 1
                                    req.ot_date = date
                                    req.ot_hour = doc.custom_ot_hours
                                    req.planned_hour = time(0, 0, 0)
                                    req.shift = doc.shift
                                    req.save(ignore_permissions=True)
                                    frappe.db.commit()
                                    print(req.name)
                                else:
                                    value =frappe.db.get_value("Over Time Request", {'employee': doc.employee, 'ot_date': date,"docstatus":("!=",2)},["name"])
                                    if value:
                                        document = frappe.get_doc("Over Time Request",value)
                                        document.ot_hour = doc.custom_ot_hours
                                        document.save(ignore_permissions=True)
                                        frappe.db.commit()
                elif not doc.custom_employee_category =="White Collar":
                    if doc.shift and doc.in_time and doc.out_time:
                        if isinstance(doc.custom_ot_hours, str):
                            custom_ot_hours = datetime.strptime(doc.custom_ot_hours, '%H:%M:%S')
                            ot_timedelta = timedelta(hours=custom_ot_hours.hour, minutes=custom_ot_hours.minute, seconds=custom_ot_hours.second)
                        else:
                            ot_timedelta = doc.custom_ot_hours
                        if ot_timedelta and ot_timedelta > timedelta(hours=0, minutes=0, seconds=0):
                            if not frappe.db.exists("Over Time Request", {'employee': doc.employee, 'ot_date': date}):
                                req = frappe.new_doc("Over Time Request")
                                req.employee = doc.employee
                                req.normal_employee = 1
                                req.ot_date = date
                                req.ot_hour = doc.custom_ot_hours
                                req.planned_hour = time(0, 0, 0)
                                req.shift = doc.shift
                                req.save(ignore_permissions=True)
                                frappe.db.commit()
                                print(req.name)    

                            else:
                                value =frappe.db.get_value("Over Time Request", {'employee': doc.employee, 'ot_date': date,"docstatus":("!=",2)},["name"])
                                if value:
                                    document = frappe.get_doc("Over Time Request",value)
                                    document.ot_hour = doc.custom_ot_hours
                                    document.save(ignore_permissions=True)
                                    frappe.db.commit()
                                
        elif employement_type =="Agency":
            if hh:
                if doc.shift and doc.in_time and doc.out_time:
                    if doc.status == "Half Day" or doc.status == "Present":
                        if isinstance(doc.custom_ot_hours, str):
                            custom_ot_hours = datetime.strptime(doc.custom_ot_hours, '%H:%M:%S')
                            ot_timedelta = timedelta(hours=custom_ot_hours.hour, minutes=custom_ot_hours.minute, seconds=custom_ot_hours.second)
                        else:
                            ot_timedelta = doc.custom_ot_hours
                        if ot_timedelta and ot_timedelta > timedelta(hours=0, minutes=0, seconds=0):                            
                            if not frappe.db.exists("Over Time Request", {'employee': doc.employee, 'ot_date': date}):
                                req = frappe.new_doc("Over Time Request")
                                req.employee = doc.employee
                                req.agency_employee = 1
                                # req.workflow_state="HR Pending"
                                req.ot_date = date
                                req.ot_hour = doc.custom_ot_hours
                                req.planned_hour = time(0, 0, 0)
                                req.shift = doc.shift
                                req.save(ignore_permissions=True)
                                frappe.db.commit()
                                print(req.name)
                            
                            else:
                                value =frappe.db.get_value("Over Time Request", {'employee': doc.employee, 'ot_date': date,"docstatus":("!=",2)},["name"])
                                if value:
                                    document = frappe.get_doc("Over Time Request",value)
                                    document.ot_hour = doc.custom_ot_hours
                                    document.save(ignore_permissions=True)
                                    frappe.db.commit()    
            else:
                if doc.shift and doc.in_time and doc.out_time:
                    if isinstance(doc.custom_ot_hours, str):
                        custom_ot_hours = datetime.strptime(doc.custom_ot_hours, '%H:%M:%S')
                        ot_timedelta = timedelta(hours=custom_ot_hours.hour, minutes=custom_ot_hours.minute, seconds=custom_ot_hours.second)
                    else:
                        ot_timedelta = doc.custom_ot_hours
                    if ot_timedelta and ot_timedelta > timedelta(hours=0, minutes=0, seconds=0):
                        if not frappe.db.exists("Over Time Request", {'employee': doc.employee, 'ot_date': date}):
                            req = frappe.new_doc("Over Time Request")
                            req.employee = doc.employee
                            req.agency_employee = 1
                            # req.workflow_state = "HR Pending"
                            req.ot_date = date
                            req.ot_hour = doc.custom_ot_hours
                            req.planned_hour = time(0, 0, 0)
                            req.shift = doc.shift
                            req.save(ignore_permissions=True)
                            frappe.db.commit()
                            print(req.name)    

                        else:
                            value =frappe.db.get_value("Over Time Request", {'employee': doc.employee, 'ot_date': date,"docstatus":("!=",2)},["name"])
                            if value:
                                document = frappe.get_doc("Over Time Request",value)
                                document.ot_hour = doc.custom_ot_hours
                                document.save(ignore_permissions=True)
                                frappe.db.commit()

def update_emp_document_history(doc, method):
    old_doc = doc.get_doc_before_save()
    old_rows = {row.name: row for row in (old_doc.get("custom_documents") or [])} if old_doc else {}

    for row in doc.get("custom_documents") or []:
        old_row = old_rows.get(row.name)
        if old_row and old_row.file and old_row.file != row.file:
            doc.append("custom_documents_history", {
                "document_type": old_row.document_type,
                "date": old_row.date,
                "file": old_row.file
            })
        if (old_row and row.file and old_row.file != row.file) or (not old_row and row.file):
            row.date = today()

DEFAULT_DOCUMENT_TYPES = [
    "KYC Updation",
    "Improvement and Suggestion Form",
    "Warning Letter",
    "Performance Appraisal Form",
    "Salary Increment and Promotion Letter",
    "Company Appointment Order",
    "Education & Qualification",
    "Job Application"
]

def add_default_document_rows(doc, method):
    if doc.get("custom_documents"):
        return
    for dt in DEFAULT_DOCUMENT_TYPES:
        doc.append("custom_documents", {"document_type": dt})

@frappe.whitelist()
def disable_user_employee_status_change(doc, method):
    if not doc.user_id:
        return

    user = frappe.db.get_value("User", doc.user_id, "enabled")

    if doc.status in ["Left", "Inactive"]:
        if user == 1:
            frappe.db.set_value("User", doc.user_id, "enabled", 0)
            frappe.msgprint(f"User {doc.user_id} disabled automatically since Employee status is {doc.status}.")