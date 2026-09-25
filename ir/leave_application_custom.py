import frappe

# @frappe.whitelist()
# def restrict_for_zero_balance(doc, method):
#     if doc.is_new(): 
#         if not doc.leave_type == 'Leave Without Pay':
#             total_leave_days_present=0
#             total_lbalance=doc.leave_balance
#             draft_leave_applications = frappe.get_all("Leave Application", {"employee": doc.employee,"docstatus":0 ,"leave_type": doc.leave_type,"workflow_state":("!=","Rejected")},["*"])
#             for i in draft_leave_applications:
#                 total_leave_days_present+=i.total_leave_days
#             total_leave_days_present += doc.total_leave_days
#             available=total_lbalance-total_leave_days_present
#             if available < 0 :
#                 frappe.throw("Insufficient leave balance for this leave type")

import frappe

@frappe.whitelist()
def restrict_for_zero_balance(doc, method):
    if doc.is_new():
        if doc.leave_type != "Leave Without Pay":

            total_leave_days_present = 0
            total_lbalance = doc.leave_balance

            # Get current leave allocation
            allocation = frappe.get_value(
                "Leave Allocation",
                {
                    "employee": doc.employee,
                    "leave_type": doc.leave_type,
                    "docstatus": 1,
                    "from_date": ("<=", doc.from_date),
                    "to_date": (">=", doc.from_date)
                },
                ["from_date", "to_date"],
                as_dict=True
            )

            draft_leave_applications = frappe.get_all(
                "Leave Application",
                filters={
                    "employee": doc.employee,
                    "docstatus": 0,
                    "leave_type": doc.leave_type,
                    "workflow_state": ("!=", "Rejected"),
                    "from_date": (">=", allocation.from_date),
                    "to_date": ("<=", allocation.to_date),
                    "name": ("!=", doc.name)
                },
                fields=["total_leave_days"]
            )

            for i in draft_leave_applications:
                total_leave_days_present += i.total_leave_days

            total_leave_days_present += doc.total_leave_days

            available = total_lbalance - total_leave_days_present

            if available < 0:
                frappe.throw("Insufficient leave balance for this leave type")

def check_on_duty(doc, method):
    value = frappe.db.sql("""
        SELECT `tabOn Duty Application`.name FROM `tabOn Duty Application` 
        LEFT JOIN `tabEmployee`
        ON `tabOn Duty Application` .employee = `tabEmployee`.name
        WHERE `tabOn Duty Application`.employee = %s 
        AND `tabOn Duty Application` .docstatus != 2 
        AND (`tabOn Duty Application`.from_date BETWEEN %s AND %s OR `tabOn Duty Application` .from_date BETWEEN %s AND %s 
             OR (`tabOn Duty Application` .from_date <= %s AND `tabOn Duty Application` .from_date >= %s))
        AND `tabOn Duty Application` .from_date_session = 'Full Day' and `tabEmployee`.employment_type!='Agency'
    """, (doc.employee, doc.from_date, doc.to_date, doc.from_date, doc.to_date, doc.from_date, doc.to_date))

    if value:
        frappe.throw("You have already applied for an On Duty Application for the same or overlapping date range.")
      
    
@frappe.whitelist()
def leave_application_secondmanager_test_new():
    
    leave_applications = frappe.db.sql("""
        SELECT `tabLeave Application`.name, `tabLeave Application`.employee, `tabLeave Application`.employee_name, `tabLeave Application`.leave_type, `tabLeave Application`.custom_second_manager
        FROM `tabLeave Application` LEFT JOIN  `tabEmployee`
        ON `tabLeave Application`.employee = `tabEmployee`.name
        WHERE `tabLeave Application`.workflow_state="SM Pending" and `tabEmployee`.employment_type != 'Agency'
        ORDER BY `tabLeave Application`.employee
    """, as_dict=True)

    if leave_applications:
        managers_leaves = {}
        for lve in leave_applications:
            if lve.custom_second_manager in managers_leaves:
                managers_leaves[lve.custom_second_manager].append(lve)
            else:
                managers_leaves[lve.custom_second_manager] = [lve]

        for manager, applications in managers_leaves.items():
            if manager:
                idx = 1  # Initialize the serial number before the loop
                staff = """
                <div style="text-align: center;">
                    <h2 style="font-size: 16px;">Leave Application Report</h2>
                </div>
                <table style="border-collapse: collapse; width: 100%; border: 1px solid black; font-size: 10px;">
                    <tr style="border: 1px solid black;">
                        <th style="padding: 4px; border: 1px solid black;">S.No</th>
                        <th style="padding: 4px; border: 1px solid black;">Employee</th>
                        <th style="padding: 4px; border: 1px solid black;">Employee Name</th>
                        <th style="padding: 4px; border: 1px solid black;">Leave</th>
                        <th style="padding: 4px; border: 1px solid black;">Leave Type</th>
                    </tr>
                """

                for lve in applications:
                    staff += """
                    <tr style="border: 1px solid black;">
                        <td style="padding: 4px; border: 1px solid black;">{0}</td>
                        <td style="padding: 4px; border: 1px solid black;">{1}</td>
                        <td style="padding: 4px; border: 1px solid black;">{2}</td>
                        <td style="padding: 4px; border: 1px solid black;">{3}</td>
                        <td style="padding: 4px; border: 1px solid black;">{4}</td>
                    </tr>
                    """.format(idx, lve.employee, lve.employee_name, lve.name or ' ', lve.leave_type or '')
                    idx += 1  # Increment the serial number after each iteration

                staff += "</table>"

                frappe.sendmail(
                    recipients=[manager],
                    subject='Leave Application Report',
                    message="""Dear Sir/Madam,<br><br>
                    Kindly find the list of Leave Applications waiting for your approval:<br>{0}
                    """.format(staff)
                )

       


@frappe.whitelist()
def leave_application_firstmanager_test_new():
    
    leave_applications = frappe.db.sql("""
        SELECT `tabLeave Application`.name, `tabLeave Application`.employee, `tabLeave Application`.employee_name, `tabLeave Application`.leave_type, `tabLeave Application`.custom_first_manager
        FROM `tabLeave Application` LEFT JOIN `tabEmployee`
        ON `tabLeave Application`.employee = `tabEmployee`.name
        WHERE `tabLeave Application`.workflow_state="FM Pending" and `tabEmployee`.employment_type !='Agency'
        ORDER BY `tabLeave Application`.employee
    """, as_dict=True)

    if leave_applications:
        managers_leaves = {}
        for lve in leave_applications:
            if lve.custom_first_manager in managers_leaves:
                managers_leaves[lve.custom_first_manager].append(lve)
            else:
                managers_leaves[lve.custom_first_manager] = [lve]

        idx = 1  # Initialize the serial number before the loop
        for manager, applications in managers_leaves.items():
            if manager:
                staff = """
                <div style="text-align: center;">
                    <h2 style="font-size: 16px;">Leave Application Report</h2>
                </div>
                <table style="border-collapse: collapse; width: 100%; border: 1px solid black; font-size: 10px;">
                    <tr style="border: 1px solid black;">
                        <th style="padding: 4px; border: 1px solid black;">S.No</th>
                        <th style="padding: 4px; border: 1px solid black;">Employee</th>
                        <th style="padding: 4px; border: 1px solid black;">Employee Name</th>
                        <th style="padding: 4px; border: 1px solid black;">Leave</th>
                        <th style="padding: 4px; border: 1px solid black;">Leave Type</th>
                    </tr>
                """

                for lve in applications:
                    staff += """
                    <tr style="border: 1px solid black;">
                        <td style="padding: 4px; border: 1px solid black;">{0}</td>
                        <td style="padding: 4px; border: 1px solid black;">{1}</td>
                        <td style="padding: 4px; border: 1px solid black;">{2}</td>
                        <td style="padding: 4px; border: 1px solid black;">{3}</td>
                        <td style="padding: 4px; border: 1px solid black;">{4}</td>
                    </tr>
                    """.format(idx, lve.employee, lve.employee_name, lve.name or ' ', lve.leave_type or '')
                    idx += 1  # Increment the serial number after each iteration

                staff += "</table>"

                frappe.sendmail(
                    recipients=[manager],
                    subject='Leave Application Report',
                    message="""Dear Sir/Madam,<br><br>
                    Kindly find the list of Leave Applications waiting for your approval:<br>{0}
                    """.format(staff)
                )

       


@frappe.whitelist()
def leave_application_hod_format_new():
    
    leave = frappe.db.sql("""
        SELECT `tabLeave Application`.name, `tabLeave Application`.employee, `tabLeave Application`.employee_name, `tabLeave Application`.department, `tabLeave Application`.leave_type, `tabLeave Application`.from_date, `tabLeave Application`.to_date
        FROM `tabLeave Application` LEFT JOIN `tabEmployee`
        ON `tabLeave Application`.employee = `tabEmployee`.name
        WHERE workflow_state = 'HR Pending' and `tabEmployee`.employment_type !='Agency'
        ORDER BY name
    """, as_dict=True)
    
    if not leave:
        return "No leave applications are currently pending approval."

    # Initialize idx manually
    idx = 1
    
    # HTML template for the report
    staff = """
        <div style="text-align: center;">
            <h2 style="font-size: 16px;">Leave Application Report</h2>
        </div>
        <table style="border-collapse: collapse; width: 100%; border: 1px solid black; font-size: 10px;">
            <tr style="border: 1px solid black;">
                <th style="padding: 4px; border: 1px solid black;">S.No</th>
                <th style="padding: 4px; border: 1px solid black;">Employee</th>
                <th style="padding: 4px; border: 1px solid black;">Employee Name</th>
                <th style="padding: 4px; border: 1px solid black;">Department</th>
                <th style="padding: 4px; border: 1px solid black;">Document ID</th>
                <th style="padding: 4px; border: 1px solid black;">From date</th>
                <th style="padding: 4px; border: 1px solid black;">To Date</th>
                <th style="padding: 4px; border: 1px solid black;">Leave Type</th>
            </tr>
    """

    # Loop through the leave applications and add them to the table
    for lve in leave:
        staff += """
            <tr style="border: 1px solid black;">
                <td style="padding: 4px; border: 1px solid black;">{0}</td>
                <td style="padding: 4px; border: 1px solid black;">{1}</td>
                <td style="padding: 4px; border: 1px solid black;">{2}</td>
                <td style="padding: 4px; border: 1px solid black;">{3}</td>
                <td style="padding: 4px; border: 1px solid black;">{4}</td>
                <td style="padding: 4px; border: 1px solid black;">{5}</td>
                <td style="padding: 4px; border: 1px solid black;">{6}</td>
                <td style="padding: 4px; border: 1px solid black;">{7}</td>
            </tr>
        """.format(idx, lve.employee, lve.employee_name, lve.department, lve.name or ' ',format_date(lve.from_date),format_date(lve.to_date), lve.leave_type or '')
        
        # Increment idx after adding each row
        idx += 1

    staff += "</table>"

    # Get HR users
    hr_users = frappe.db.sql("""
        SELECT `tabUser`.name as name
        FROM `tabUser`
        LEFT JOIN `tabHas Role` ON `tabHas Role`.parent = `tabUser`.name
        WHERE `tabHas Role`.role = 'HR User' AND `tabUser`.enabled = 1
    """, as_dict=True)

    # Send emails to HR users
    for user in hr_users:
        frappe.sendmail(
            recipients=[user.name],
            subject='Leave Application Report - HR Pending',
            message="""Dear Sir/Madam,<br><br>
                Kindly find the list of leave applications waiting for your approval:<br>{0}
            """.format(staff)
        )
    
   