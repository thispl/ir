import calendar
from datetime import date, datetime
import frappe
from frappe import _
from frappe.utils import flt, getdate


def ensure_salary_components():
    """Ensure that required earning salary components exist."""
    if not frappe.db.exists("Salary Component", "Arrear Salary"):
        comp = frappe.new_doc("Salary Component")
        comp.name = "Arrear Salary"
        comp.salary_component = "Arrear Salary"
        comp.salary_component_abbr = "AS"
        comp.type = "Earning"
        comp.description = "Arrear Salary Increment"
        comp.is_tax_applicable = 1
        comp.depends_on_payment_days = 0
        comp.save(ignore_permissions=True)
        frappe.db.commit()

    if not frappe.db.exists("Salary Component", "OT Arrear"):
        comp = frappe.new_doc("Salary Component")
        comp.name = "OT Arrear"
        comp.salary_component = "OT Arrear"
        comp.salary_component_abbr = "OTA"
        comp.type = "Earning"
        comp.description = "Overtime Arrear Amount"
        comp.is_tax_applicable = 1
        comp.depends_on_payment_days = 0
        comp.save(ignore_permissions=True)
        frappe.db.commit()


# Backward compatibility
ensure_arrear_salary_component = ensure_salary_components


# ==============================================================================
# 1. ARREAR SALARY CALCULATION
# ==============================================================================

def calculate_arrear_for_employee(employee, payroll_year, payroll_month):
    """
    Calculate the total arrear salary for an employee from January up to (payroll_month - 1).

    1. Get Draft and Submitted Salary Slips for calculation.
       If a month has both Draft and Submitted Salary Slips, prioritize the Submitted one (docstatus = 1).
    2. Increment = Current Gross Salary (custom_gross) - Previous Gross Salary (last row in custom_salary_history)
    3. Monthly Arrear = (Increment / Total Working Days) * Payment Days
    4. Total Arrear = Sum of Monthly Arrear amounts
    """
    emp = frappe.get_doc("Employee", employee)
    current_gross = flt(emp.custom_gross)

    salary_history = emp.get("custom_salary_history") or []
    if not salary_history:
        return {
            "total_arrear": 0.0,
            "increment": 0.0,
            "current_gross": current_gross,
            "previous_gross": 0.0,
            "reason": "No Salary History found",
            "monthly_breakup": []
        }

    # Previous gross is the last row's custom_gross in Salary History
    previous_gross = flt(salary_history[-1].custom_gross)
    increment = current_gross - previous_gross

    if increment <= 0:
        return {
            "total_arrear": 0.0,
            "increment": increment,
            "current_gross": current_gross,
            "previous_gross": previous_gross,
            "reason": "No positive increment",
            "monthly_breakup": []
        }

    if payroll_month <= 1:
        return {
            "total_arrear": 0.0,
            "increment": increment,
            "current_gross": current_gross,
            "previous_gross": previous_gross,
            "reason": "January has no previous months",
            "monthly_breakup": []
        }

    doj = getdate(emp.date_of_joining) if emp.date_of_joining else None
    monthly_breakup = []

    for m in range(1, payroll_month):
        month_start = date(payroll_year, m, 1)
        last_day = calendar.monthrange(payroll_year, m)[1]
        month_end = date(payroll_year, m, last_day)

        # Skip months before Date of Joining
        if doj and doj > month_end:
            continue

        working_days = 0.0
        payment_days = 0.0

        # Fetch Salary Slips (Draft docstatus=0 or Submitted docstatus=1)
        # Prioritize Submitted (docstatus=1) over Draft (docstatus=0) using ORDER BY docstatus DESC
        past_slips = frappe.db.sql("""
            SELECT name, total_working_days, payment_days, docstatus
            FROM `tabSalary Slip`
            WHERE employee = %s
              AND docstatus IN (0, 1)
              AND (
                (start_date <= %s AND end_date >= %s)
                OR (MONTH(start_date) = %s AND YEAR(start_date) = %s)
              )
            ORDER BY docstatus DESC, creation DESC
            LIMIT 1
        """, (employee, month_end, month_start, m, payroll_year), as_dict=True)

        if past_slips:
            working_days = flt(past_slips[0].total_working_days)
            payment_days = flt(past_slips[0].payment_days)
        else:
            # Fallback to calendar days and attendance if no Salary Slip exists
            working_days = float(last_day)
            att_records = frappe.db.sql("""
                SELECT status, leave_type
                FROM `tabAttendance`
                WHERE employee = %s
                  AND docstatus != 2
                  AND attendance_date BETWEEN %s AND %s
            """, (employee, month_start, month_end), as_dict=True)

            if att_records:
                for att in att_records:
                    if att.status == "Present":
                        payment_days += 1.0
                    elif att.status == "Half Day":
                        payment_days += 0.5
                    elif att.status == "On Leave" and att.leave_type != "Leave Without Pay":
                        payment_days += 1.0
                    elif att.status == "Holiday":
                        payment_days += 1.0

        monthly_arrear = 0.0
        if working_days > 0:
            monthly_arrear = round((increment / working_days) * payment_days, 2)

        monthly_breakup.append({
            "month": m,
            "working_days": working_days,
            "payment_days": payment_days,
            "monthly_arrear": monthly_arrear
        })

    total_arrear = round(sum(b["monthly_arrear"] for b in monthly_breakup), 2)

    return {
        "total_arrear": total_arrear,
        "increment": increment,
        "current_gross": current_gross,
        "previous_gross": previous_gross,
        "monthly_breakup": monthly_breakup
    }


def create_or_update_additional_salary(employee, company, payroll_date, payroll_entry_name, arrear_amount, component_name="Arrear Salary"):
    """
    Create or update an Additional Salary record for 'Arrear Salary' or 'OT Arrear'.
    Prevents duplicates when clicked multiple times.
    """
    ensure_salary_components()

    # Find existing Additional Salary for this employee, component, and payroll entry / payroll date
    existing_records = frappe.db.sql("""
        SELECT name, docstatus, amount
        FROM `tabAdditional Salary`
        WHERE employee = %s
          AND salary_component = %s
          AND docstatus != 2
          AND (
            ref_docname = %s
            OR (payroll_date = %s AND (ref_docname IS NULL OR ref_docname = ''))
          )
        ORDER BY creation DESC
    """, (employee, component_name, payroll_entry_name, payroll_date), as_dict=True)

    if arrear_amount > 0:
        if existing_records:
            record = existing_records[0]
            if record.docstatus == 0:
                ads = frappe.get_doc("Additional Salary", record.name)
                ads.amount = arrear_amount
                ads.payroll_date = payroll_date
                ads.company = company
                ads.ref_doctype = "Payroll Entry"
                ads.ref_docname = payroll_entry_name
                ads.save(ignore_permissions=True)
                ads.submit()
                return ads.name
            elif record.docstatus == 1:
                if flt(record.amount) != flt(arrear_amount):
                    # Cancel existing and create new
                    old_ads = frappe.get_doc("Additional Salary", record.name)
                    old_ads.cancel()
                else:
                    return record.name

        # Create new Additional Salary
        ads = frappe.new_doc("Additional Salary")
        ads.employee = employee
        ads.company = company
        ads.salary_component = component_name
        ads.payroll_date = payroll_date
        ads.amount = arrear_amount
        ads.overwrite_salary_structure_amount = 0
        ads.ref_doctype = "Payroll Entry"
        ads.ref_docname = payroll_entry_name
        ads.save(ignore_permissions=True)
        ads.submit()
        return ads.name
    else:
        # If arrear is 0 or negative, cancel/delete existing records if any
        for record in existing_records:
            if record.docstatus == 0:
                frappe.delete_doc("Additional Salary", record.name, ignore_permissions=True)
            elif record.docstatus == 1:
                frappe.get_doc("Additional Salary", record.name).cancel()
        return None


@frappe.whitelist()
def calculate_arrear_salary_for_payroll_entry(payroll_entry_name):
    """
    Calculate Arrear Salary for all employees in Payroll Entry and create Additional Salary records.
    """
    ensure_salary_components()

    pe = frappe.get_doc("Payroll Entry", payroll_entry_name)
    if pe.get("custom_agency_name") or pe.get("custom_agency_employee"):
        frappe.throw(_("Arrear calculation is not applicable for Agency Payroll Entry."))

    start_date = getdate(pe.start_date)
    payroll_year = start_date.year
    payroll_month = start_date.month
    payroll_date = pe.posting_date or pe.end_date or pe.start_date

    if payroll_month == 1:
        frappe.msgprint(_("Payroll Entry is for January. Arrear calculation is not applicable as there are no preceding months in the year."))
        return {"created_count": 0, "message": "January has no arrears."}

    employees = [d.employee for d in pe.employees] if pe.employees else []

    if not employees:
        frappe.throw(_("No employees found in this Payroll Entry. Please click 'Get Employees' first."))

    created_count = 0
    calculated_employees = []

    for emp_id in employees:
        res = calculate_arrear_for_employee(emp_id, payroll_year, payroll_month)
        arrear_amt = res["total_arrear"]
        if arrear_amt > 0:
            ads_name = create_or_update_additional_salary(
                employee=emp_id,
                company=pe.company,
                payroll_date=payroll_date,
                payroll_entry_name=payroll_entry_name,
                arrear_amount=arrear_amt,
                component_name="Arrear Salary"
            )
            if ads_name:
                created_count += 1
                calculated_employees.append(f"{emp_id}: ₹{arrear_amt:,.2f} (Increment: ₹{res['increment']:,.2f})")
        else:
            create_or_update_additional_salary(
                employee=emp_id,
                company=pe.company,
                payroll_date=payroll_date,
                payroll_entry_name=payroll_entry_name,
                arrear_amount=0,
                component_name="Arrear Salary"
            )

    frappe.db.commit()

    if created_count > 0:
        details = "<br>".join(calculated_employees[:10])
        if len(calculated_employees) > 10:
            details += f"<br>... and {len(calculated_employees) - 10} more."
        frappe.msgprint(_("Created Additional Salary (Arrear Salary) for {0} Employees:<br><br>{1}").format(created_count, details))
    else:
        frappe.msgprint(_("Arrear calculation completed. No employees had a positive increment with arrear days."))

    return {
        "created_count": created_count,
        "total_employees": len(employees)
    }


# ==============================================================================
# 2. OT ARREAR CALCULATION
# ==============================================================================

def calculate_ot_arrear_for_employee(employee, payroll_year, payroll_month):
    """
    Calculate the total OT Arrear for an employee from January up to (payroll_month - 1).

    Formula:
      OT Increment = [(Basic & DA / 26 / 8) * Custom Overtime * 2]
      Additional OT Amount = OT Increment - Already Paid OT Amount
      Total OT Arrear = Sum of Additional OT Amounts
    """
    emp = frappe.get_doc("Employee", employee)
    basic_and_da = flt(emp.custom_basic) + flt(emp.get("custom_dearness_allowance") or 0)

    if basic_and_da <= 0:
        return {
            "total_ot_arrear": 0.0,
            "basic_and_da": 0.0,
            "reason": "No Basic/DA amount found",
            "monthly_breakup": []
        }

    if payroll_month <= 1:
        return {
            "total_ot_arrear": 0.0,
            "basic_and_da": basic_and_da,
            "reason": "January has no previous months",
            "monthly_breakup": []
        }

    doj = getdate(emp.date_of_joining) if emp.date_of_joining else None
    monthly_breakup = []

    for m in range(1, payroll_month):
        month_start = date(payroll_year, m, 1)
        last_day = calendar.monthrange(payroll_year, m)[1]
        month_end = date(payroll_year, m, last_day)

        # Skip months before Date of Joining
        if doj and doj > month_end:
            continue

        # Fetch Salary Slips (Draft docstatus=0 or Submitted docstatus=1)
        # Prioritize Submitted (docstatus=1) over Draft (docstatus=0)
        past_slips = frappe.db.sql("""
            SELECT name, docstatus, custom_overtime
            FROM `tabSalary Slip`
            WHERE employee = %s
              AND docstatus IN (0, 1)
              AND (
                (start_date <= %s AND end_date >= %s)
                OR (MONTH(start_date) = %s AND YEAR(start_date) = %s)
              )
            ORDER BY docstatus DESC, creation DESC
            LIMIT 1
        """, (employee, month_end, month_start, m, payroll_year), as_dict=True)

        if not past_slips:
            continue

        slip_doc = frappe.get_doc("Salary Slip", past_slips[0].name)
        custom_ot_hours = flt(slip_doc.get("custom_overtime") or 0)

        if custom_ot_hours <= 0:
            continue

        # OT Increment = [(Basic & DA / 26 / 8) * Custom Overtime * 2]
        ot_increment = (basic_and_da / 26.0 / 8.0) * custom_ot_hours * 2.0

        # Fetch already paid Overtime from earnings
        already_paid_ot = 0.0
        for e in slip_doc.get("earnings") or []:
            comp_name = (e.salary_component or "").lower()
            if comp_name in ["over time", "overtime", "holiday ot"] or "overtime" in comp_name or "over time" in comp_name:
                already_paid_ot += flt(e.amount)

        additional_ot = ot_increment - already_paid_ot

        if additional_ot > 0:
            monthly_ot_arrear = round(additional_ot, 2)
        else:
            monthly_ot_arrear = 0.0

        monthly_breakup.append({
            "month": m,
            "salary_slip": slip_doc.name,
            "custom_overtime": custom_ot_hours,
            "ot_increment": round(ot_increment, 2),
            "already_paid_ot": round(already_paid_ot, 2),
            "additional_ot": monthly_ot_arrear
        })

    total_ot_arrear = round(sum(b["additional_ot"] for b in monthly_breakup), 2)

    return {
        "total_ot_arrear": total_ot_arrear,
        "basic_and_da": basic_and_da,
        "monthly_breakup": monthly_breakup
    }


@frappe.whitelist()
def create_ot_arrear_for_payroll_entry(payroll_entry_name):
    """
    Calculate OT Arrear for all employees in Payroll Entry and create Additional Salary records with 'OT Arrear'.
    """
    ensure_salary_components()

    pe = frappe.get_doc("Payroll Entry", payroll_entry_name)
    if pe.get("custom_agency_name") or pe.get("custom_agency_employee"):
        frappe.throw(_("OT Arrear calculation is not applicable for Agency Payroll Entry."))

    start_date = getdate(pe.start_date)
    payroll_year = start_date.year
    payroll_month = start_date.month
    payroll_date = pe.posting_date or pe.end_date or pe.start_date

    if payroll_month == 1:
        frappe.msgprint(_("Payroll Entry is for January. OT Arrear calculation is not applicable as there are no preceding months in the year."))
        return {"created_count": 0, "message": "January has no arrears."}

    employees = [d.employee for d in pe.employees] if pe.employees else []

    if not employees:
        frappe.throw(_("No employees found in this Payroll Entry. Please click 'Get Employees' first."))

    created_count = 0
    calculated_employees = []

    for emp_id in employees:
        res = calculate_ot_arrear_for_employee(emp_id, payroll_year, payroll_month)
        ot_arrear_amt = res["total_ot_arrear"]
        if ot_arrear_amt > 0:
            ads_name = create_or_update_additional_salary(
                employee=emp_id,
                company=pe.company,
                payroll_date=payroll_date,
                payroll_entry_name=payroll_entry_name,
                arrear_amount=ot_arrear_amt,
                component_name="OT Arrear"
            )
            if ads_name:
                created_count += 1
                calculated_employees.append(f"{emp_id}: ₹{ot_arrear_amt:,.2f}")
        else:
            # Clean up if 0
            create_or_update_additional_salary(
                employee=emp_id,
                company=pe.company,
                payroll_date=payroll_date,
                payroll_entry_name=payroll_entry_name,
                arrear_amount=0,
                component_name="OT Arrear"
            )

    frappe.db.commit()

    if created_count > 0:
        details = "<br>".join(calculated_employees[:10])
        if len(calculated_employees) > 10:
            details += f"<br>... and {len(calculated_employees) - 10} more."
        frappe.msgprint(_("Created Additional Salary (OT Arrear) for {0} Employees:<br><br>{1}").format(created_count, details))
    else:
        frappe.msgprint(_("OT Arrear calculation completed. No employees had an additional OT amount payable."))

    return {
        "created_count": created_count,
        "total_employees": len(employees)
    }
