# Copyright (c) 2024, TEAMPROO and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document
import frappe
from frappe.utils import money_in_words
from frappe.utils import date_diff, add_months, today,nowtime,nowdate,format_date

class AgencyInvoice(Document):
	pass

#Total amount has been changed as words
@frappe.whitelist()
def get_total_amount_in_words(total_amount):
        total_amt = float(total_amount)
        if total_amt > 0:
            return money_in_words(total_amt)
    # except ValueError:
    #     return "Invalid amount"

    
@frappe.whitelist()
def get_md(agency, start_date, end_date, designation):
    diff = date_diff(end_date,start_date)
    gross_salary = frappe.get_value("Employee", {"custom_salary_category": designation, "custom_agency_name": agency}, "custom_gross") or 0
    mdr = frappe.get_value('Agency Wages', {'designation': designation, 'parent': agency}, 'gross')
    ctc = frappe.get_value('Agency Wages', {'designation': designation, 'parent': agency}, 'ctc')

    tar = frappe.get_value('Agency Wages', {'designation': designation, 'parent': agency}, 'travel_allowance_rate')
    
    consult = frappe.db.sql("""
        SELECT salary_structure 
        FROM `tabSalary Slip` 
        WHERE docstatus != 2 AND custom_agency = %s AND start_date = %s AND end_date = %s AND custom_salary_category = %s
    """, (agency, start_date, end_date, designation), as_dict=True)

 
    
    man_days = frappe.db.sql("""
        SELECT SUM(payment_days) AS total_payment_days 
        FROM `tabSalary Slip` 
        WHERE docstatus != 2 AND custom_agency = %s AND start_date = %s AND end_date = %s AND custom_salary_category = %s
    """, (agency, start_date, end_date, designation), as_dict=True)[0]
    
    gross_pay = frappe.db.sql("""
        SELECT SUM(gross_pay) AS gross_pay 
        FROM `tabSalary Slip` 
        WHERE docstatus != 2 AND custom_agency = %s AND start_date = %s AND end_date = %s AND custom_salary_category = %s
    """, (agency, start_date, end_date, designation), as_dict=True)[0]
    
    if consult and consult[0].get('salary_structure') == 'Consultant Structure':
        value = gross_pay.get('gross_pay', 0) or 0
    else:
        value = mdr
    lop_days=frappe.db.sql("""
        SELECT SUM(leave_without_pay) AS total_lop_days 
        FROM `tabSalary Slip` 
        WHERE docstatus != 2 AND custom_agency = %s AND start_date = %s AND end_date = %s AND custom_salary_category = %s
    """, (agency, start_date, end_date, designation), as_dict=True)[0]
    ab_days=frappe.db.sql("""
        SELECT SUM(absent_days) AS total_ab_days 
        FROM `tabSalary Slip` 
        WHERE docstatus != 2 AND custom_agency = %s AND start_date = %s AND end_date = %s AND custom_salary_category = %s
    """, (agency, start_date, end_date, designation), as_dict=True)[0]
    total_lop_ab_days = (lop_days["total_lop_days"] or 0) + (ab_days["total_ab_days"] or 0)

    overtime = frappe.db.sql("""
        SELECT SUM(custom_overtime) AS total_overtime 
        FROM `tabSalary Slip` 
        WHERE docstatus != 2 AND custom_agency = %s AND start_date = %s AND end_date = %s AND custom_salary_category = %s
    """, (agency, start_date, end_date, designation), as_dict=True)[0]
    
    total_working_days_data = frappe.db.sql("""
        SELECT SUM(total_working_days) AS total_working 
        FROM `tabSalary Slip` 
        WHERE docstatus != 2 AND custom_agency = %s AND start_date = %s AND end_date = %s AND custom_salary_category = %s
    """, (agency, start_date, end_date, designation), as_dict=True)[0]

  
    total_working_days = total_working_days_data.get("total_working", 0) or 0

    # one_hour_ot_amount = float(gross_salary / (total_working_days * 8)) if total_working_days > 0 else 0.0
    
    one_hour_ot_amount = frappe.db.sql("""
        SELECT overtime 
        FROM `tabAgency Wages` 
        WHERE parent = %s 
        AND designation = %s
    """, (agency, designation), as_dict=True)
    
    ot_amount = float(one_hour_ot_amount[0]["overtime"]) if one_hour_ot_amount else 0.0


    total_overtime = float(overtime.get("total_overtime", 0) or 0)
    earnings = total_overtime * ot_amount
    
    # earnings = frappe.db.sql("""
    #     SELECT salary_component, SUM(amount) AS total_amount
    #     FROM `tabSalary Detail` 
    #     WHERE parent IN (
    #         SELECT name FROM `tabSalary Slip` 
    #         WHERE salary_component ='OT' AND docstatus != 2 AND custom_agency = %s AND start_date = %s AND end_date = %s AND designation = %s
    #     )
    
    # """, (agency, start_date, end_date, designation), as_dict=True)[0]
    
    canteen = frappe.db.sql("""
        SELECT salary_component, SUM(amount) AS de_total_amount
        FROM `tabSalary Detail` 
        WHERE parent IN (
            SELECT name FROM `tabSalary Slip` 
            WHERE salary_component ='Canteen' AND docstatus != 2 AND custom_agency = %s AND start_date = %s AND end_date = %s AND custom_salary_category = %s
        )
        
    """, (agency, start_date, end_date, designation), as_dict=True)[0]
    
    service_charge = frappe.db.sql("""
        SELECT salary_component, SUM(amount) AS s_service_charge
        FROM `tabSalary Detail` 
        WHERE parent IN (
            SELECT name FROM `tabSalary Slip` 
            WHERE salary_component ='Service Charge' AND docstatus != 2 AND custom_agency = %s AND start_date = %s AND end_date = %s AND custom_salary_category = %s
        )
        
    """, (agency, start_date, end_date, designation), as_dict=True)[0]
    
    
    insurance = frappe.db.sql("""
        SELECT salary_component, SUM(amount) AS i_insurance
        FROM `tabSalary Detail` 
        WHERE parent IN (
            SELECT name FROM `tabSalary Slip` 
            WHERE salary_component ='WCA' AND docstatus != 2 AND custom_agency = %s AND start_date = %s AND end_date = %s AND custom_salary_category = %s
        )
        
    """, (agency, start_date, end_date, designation), as_dict=True)[0]
    # print(insurance)
    # bill_amt_without_gst = frappe.db.sql("""
    #     SELECT salary_component, SUM(amount) AS ctc_amt
    #     FROM `tabSalary Detail` 
    #     WHERE parent IN (
    #         SELECT name FROM `tabSalary Slip` 
    #         WHERE salary_component ='CTC' AND docstatus != 2 AND custom_agency = %s AND start_date = %s AND end_date = %s AND custom_salary_category = %s
    #     )
        
    # """, (agency, start_date, end_date, designation), as_dict=True)[0]
    
    # Determine which component exists for this agency/date/designation
    salary_component = frappe.db.sql("""
        SELECT salary_component
        FROM `tabSalary Detail`
        WHERE parent IN (
            SELECT name 
            FROM `tabSalary Slip`
            WHERE docstatus IN (0,1)
            AND custom_agency = %s
            AND start_date = %s
            AND end_date = %s
            AND custom_salary_category = %s
            AND salary_component IN ('CTC', 'Stipend')
        )
        LIMIT 1
    """, (agency, start_date, end_date, designation), as_dict=True)

    component_to_calculate = salary_component[0].salary_component if salary_component else 'CTC'
    # print(component_to_calculate)
    # Now calculate the sum based on the component
    bill_amt_without_gst = frappe.db.sql("""
        SELECT SUM(amount) AS ctc_amount
        FROM `tabSalary Detail`
        WHERE parent IN (
            SELECT name 
            FROM `tabSalary Slip`
            WHERE salary_component = %s
            AND docstatus IN (0,1)
            AND custom_agency = %s
            AND start_date = %s
            AND end_date = %s
            AND custom_salary_category = %s
        )
    """, (component_to_calculate, agency, start_date, end_date, designation), as_dict=True)[0]
    frappe.errprint("Check")
    frappe.errprint(bill_amt_without_gst)
    frappe.errprint(insurance)

    attndance_bounus = frappe.db.sql("""
        SELECT salary_component, SUM(amount) AS canteen_total_amount
        FROM `tabSalary Detail` 
        WHERE parent IN (
            SELECT name FROM `tabSalary Slip` 
            WHERE salary_component ='Attendance Bonus' AND docstatus != 2 AND custom_agency = %s AND start_date = %s AND end_date = %s AND custom_salary_category = %s
        )
    """, (agency, start_date, end_date, designation), as_dict=True)[0]

    attndance_bounus_count = frappe.db.sql("""
        SELECT COUNT(name) AS total_count
        FROM `tabSalary Detail` 
        WHERE parent IN (
            SELECT name FROM `tabSalary Slip` 
            WHERE salary_component = 'Attendance Bonus' 
            AND docstatus != 2 
            AND custom_agency = %s 
            AND start_date = %s 
            AND end_date = %s 
            AND custom_salary_category = %s
        )
    """, (agency, start_date, end_date, designation), as_dict=True)[0]

    # Now, get the count safely
    attendance_bonus_count_value = attndance_bounus_count.get('total_count', 0) or 0
    # amt_without_gst = ((bill_amt_without_gst.get('ctc_amt', 0) or 0)+ (attndance_bounus.get('canteen_total_amount', 0) or 0)) - (canteen.get('de_total_amount', 0) or 0)
    # Final amount calculation
    amt_without_gst = (bill_amt_without_gst.get('ctc_amount', 0) or 0) + (attndance_bounus.get('canteen_total_amount', 0) or 0) - (canteen.get('de_total_amount', 0) or 0)

    
    return (
        man_days.get('total_payment_days', 0) or 0, 
        mdr, 
        tar, 
        overtime.get('total_overtime', 0) or 0,
        earnings or 0,
        one_hour_ot_amount[0]['overtime'] if one_hour_ot_amount else 0,
        canteen.get('de_total_amount',0) or 0,
        attndance_bounus.get('canteen_total_amount',0) or 0,
        total_lop_ab_days or 0,
        consult[0].get('salary_structure') if consult else None,
        value,
        attendance_bonus_count_value,
        ctc,
        bill_amt_without_gst.get('ctc_amt',0) or 0,
        amt_without_gst,
        insurance.get('i_insurance',0)or 0 ,
        service_charge.get('s_service_charge',0) or 0
        
    )
