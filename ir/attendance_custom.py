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
from typing import Dict, Optional, Tuple, Union
import frappe
from frappe.utils import flt, add_days


@frappe.whitelist()
def absent_mail_alert_new():
    yesterday = add_days(frappe.utils.today(),-1)
    attendance = frappe.db.sql("""
        SELECT * FROM `tabAttendance` left join `tabEmployee` ON `tabAttendance`.employee = `tabEmployee`.name
        WHERE `tabAttendance`.attendance_date = %s AND `tabAttendance`.status = "Absent" AND `tabAttendance`.docstatus != "2" AND `tabEmployee`.employment_type != 'Agency'
        ORDER BY `tabAttendance`.employee
    """, (yesterday), as_dict=True)
    
    
    
    staff = """
        <div style="text-align: center;">
            <h2 style="font-size: 16px;">Absent Report</h2>
        </div>
        <table style="border-collapse: collapse; width: 100%; border: 1px solid black; font-size: 10px;">
            <tr style="border: 1px solid black;">
                <th style="padding: 4px; border: 1px solid black;">S.NO</th>
                <th style="padding: 4px; border: 1px solid black;">Employee</th>
                <th style="padding: 4px; border: 1px solid black;">Employee Name</th>
                <th style="padding: 4px; border: 1px solid black;">Department</th>
                <th style="padding: 4px; border: 1px solid black;">Attendance</th>
                <th style="padding: 4px; border: 1px solid black;">Reason</th>
            </tr>
    """

    idx = 1  
    reason=''
    for att in attendance:
        shift=frappe.db.get_value("Shift Assignment",att.shift,"name")
        
        if not att.in_time or not att.out_time:
            reason = "Absent"
        elif att.shift:
            if att.shift !=shift:
                reason = "Wrong Shift" 
            else:
                reason = "Absent"      
        staff += """
        <tr style="border: 1px solid black;">
            <td style="padding: 4px; border: 1px solid black;">{0}</td>
            <td style="padding: 4px; border: 1px solid black;">{1}</td>
            <td style="padding: 4px; border: 1px solid black;">{2}</td>
            <td style="padding: 4px; border: 1px solid black;">{3}</td>
            <td style="padding: 4px; border: 1px solid black;">{4}</td>
            <td style="padding: 4px; border: 1px solid black;">{5}</td>
        </tr>
        """.format(idx, att.employee, att.employee_name, att.department, att.name or ' ',reason)
        idx += 1  

    staff += "</table>"
    
    user = frappe.db.sql("""
        SELECT `tabUser`.name as name
        FROM `tabUser`
        LEFT JOIN `tabHas Role` ON `tabHas Role`.parent = `tabUser`.name 
        WHERE `tabHas Role`.Role = "HR User" AND `tabUser`.enabled = 1
    """, as_dict=True)
    
    if attendance:
        for i in user:
            frappe.sendmail(
                recipients=[i.name],
                subject='Absent Report',
                message="""Dear Sir/Mam,<br><br>
                    Kindly Check the Absent Employee List for yesterday ({1}):<br>{0}
                    """.format(staff, format_date(yesterday))
            )
        
@frappe.whitelist()
def od_report_new():
    yesterday = add_days(frappe.utils.today(), -1)
    employee = frappe.db.sql("""
        SELECT * FROM `tabOn Duty Application` left join `tabEmployee` ON `tabOn Duty Application`.employee = `tabEmployee`.name
        WHERE `tabOn Duty Application`.from_date = %s  AND `tabOn Duty Application`.docstatus = "1" AND `tabEmployee`.employment_type != 'Agency'
        ORDER BY `tabOn Duty Application`.employee
    """, (yesterday), as_dict=True)
    
    staff = """
        <div style="text-align: center;">
            <h2 style="font-size: 16px;">On Duty Report</h2>
        </div>
        <table style="border-collapse: collapse; width: 100%; border: 1px solid black; font-size: 10px;">
            <tr style="border: 1px solid black;">
                <th style="padding: 4px; border: 1px solid black;">S.No</th>
                <th style="padding: 4px; border: 1px solid black;">Employee</th>
                <th style="padding: 4px; border: 1px solid black;">Employee Name</th>
                <th style="padding: 4px; border: 1px solid black;">Department</th>
                <th style="padding: 4px; border: 1px solid black;">On Duty</th>
                <th style="padding: 4px; border: 1px solid black;">Session</th>
            </tr>
    """
    
    idx = 1  # Initialize the serial number
    
    for i in employee:
        staff += """
            <tr style="border: 1px solid black;">
                <td style="padding: 4px; border: 1px solid black; text-align: center;">{0}</td>
                <td style="padding: 4px; border: 1px solid black;">{1}</td>
                <td style="padding: 4px; border: 1px solid black;">{2}</td>
                <td style="padding: 4px; border: 1px solid black;">{3}</td>
                <td style="padding: 4px; border: 1px solid black;">{4}</td>
                <td style="padding: 4px; border: 1px solid black;">{5}</td>
            </tr>
        """.format(idx, i.employee, i.employee_name, i.department, i.name or ' ', i.from_date_session or '')
        
        idx += 1  # Increment the serial number
    
    staff += "</table>"
    
    user = frappe.db.sql("""
        SELECT `tabUser`.name as name
        FROM `tabUser`
        LEFT JOIN `tabHas Role` ON `tabHas Role`.parent = `tabUser`.name
        WHERE `tabHas Role`.Role = "HR User" AND `tabUser`.enabled = 1
        """, as_dict=True)
    
    if employee:
        for i in user:
            frappe.sendmail(
                recipients=[i.name],
                subject='On Duty Application Report',
                message="""Dear Sir/Madam,<br><br>
                        Kindly check the On Duty Employee List for yesterday ({1}):<br>{0}
                        """.format(staff, format_date(yesterday))
            )
        
@frappe.whitelist()
def permission_request_report_new():
    yesterday = add_days(frappe.utils.today(), -1)
    permission = frappe.db.sql("""
        SELECT * FROM `tabPermission Request` left join `tabEmployee` ON `tabPermission Request`.employee = `tabEmployee`.name
        WHERE `tabPermission Request`.attendance_date = %s AND `tabPermission Request`.docstatus = 1 and `tabEmployee`.employment_type != 'Agency'
        ORDER BY `tabPermission Request`.employee
    """, (yesterday,), as_dict=True)

    if not permission:
        return "No permission requests found for yesterday."

    staff = """
        <div style="text-align: center;">
            <h2 style="font-size: 16px;">Permission Request Report</h2>
        </div>
        <table style="border-collapse: collapse; width: 100%; border: 1px solid black; font-size: 10px;">
            <tr style="border: 1px solid black;">
                <th style="padding: 4px; border: 1px solid black;">S.No</th>
                <th style="padding: 4px; border: 1px solid black;">Employee</th>
                <th style="padding: 4px; border: 1px solid black;">Employee Name</th>
                <th style="padding: 4px; border: 1px solid black;">Permission Request</th>
                <th style="padding: 4px; border: 1px solid black;">Session</th>
            </tr>
    """
    
    idx = 1  # Initialize the serial number

    for per in permission:
        staff += """
        <tr style="border: 1px solid black;">
            <td style="padding: 4px; border: 1px solid black; text-align: center;">{0}</td>
            <td style="padding: 4px; border: 1px solid black;">{1}</td>
            <td style="padding: 4px; border: 1px solid black;">{2}</td>
            <td style="padding: 4px; border: 1px solid black;">{3}</td>
            <td style="padding: 4px; border: 1px solid black;">{4}</td>
        </tr>
        """.format(idx, per.employee, per.employee_name, per.name or ' ', per.session or '')

        idx += 1  # Increment the serial number

    staff += "</table>"

    users = frappe.db.sql("""
        SELECT `tabUser`.name as name
        FROM `tabUser`
        LEFT JOIN `tabHas Role` ON `tabHas Role`.parent = `tabUser`.name
        WHERE `tabHas Role`.Role = "HR User" AND `tabUser`.enabled = 1
    """, as_dict=True)

    if permission:
        for user in users:
            frappe.sendmail(
                recipients=[user.name],
                subject='Permission Request Report',
                message="""Dear Sir/Madam,<br><br>
                    Kindly check the permission request employee list for yesterday ({1}):<br>{0}
                    """.format(staff, format_date(yesterday))
            ) 
      


@frappe.whitelist()
def permission_request_firstmanager_new():
    
    permission_requests = frappe.db.sql("""
        SELECT `tabPermission Request`.name, `tabPermission Request`.employee, 
        `tabPermission Request`.employee_name, `tabPermission Request`.session, `tabPermission Request`.custom_first_manager
        FROM `tabPermission Request`
        LEFT JOIN `tabEmployee`
        ON `tabPermission Request`.employee = `tabEmployee`.name
        WHERE `tabPermission Request`.workflow_state="FM Pending" and `tabEmployee`.employment_type != 'Agency'
        ORDER BY `tabPermission Request`.employee
    """, as_dict=True)

    if not permission_requests:
        return "No permission requests found in 'FM Pending' state."

    managers_permissions = {}
    for per in permission_requests:
        if per.custom_first_manager in managers_permissions:
            managers_permissions[per.custom_first_manager].append(per)
        else:
            managers_permissions[per.custom_first_manager] = [per]

    for manager, requests in managers_permissions.items():
        if manager:  
            staff = """
            <div style="text-align: center;">
                <h2 style="font-size: 16px;">Permission Request Report</h2>
            </div>
            <table style="border-collapse: collapse; width: 100%; border: 1px solid black; font-size: 10px;">
                <tr style="border: 1px solid black;">
                    <th style="padding: 4px; border: 1px solid black;">S.No</th>
                    <th style="padding: 4px; border: 1px solid black;">Employee</th>
                    <th style="padding: 4px; border: 1px solid black;">Employee Name</th>
                    <th style="padding: 4px; border: 1px solid black;">Permission Request</th>
                    <th style="padding: 4px; border: 1px solid black;">Session</th>
                </tr>
            """

            idx = 1  # Initialize the serial number

            for per in requests:
                staff += """
                <tr style="border: 1px solid black;">
                    <td style="padding: 4px; border: 1px solid black; text-align: center;">{0}</td>
                    <td style="padding: 4px; border: 1px solid black;">{1}</td>
                    <td style="padding: 4px; border: 1px solid black;">{2}</td>
                    <td style="padding: 4px; border: 1px solid black;">{3}</td>
                    <td style="padding: 4px; border: 1px solid black;">{4}</td>
                </tr>
                """.format(idx, per.employee, per.employee_name, per.name or ' ', per.session or '')

                idx += 1  # Increment the serial number

            staff += "</table>"

            frappe.sendmail(
                recipients=[manager],
                subject='Permission Request Report',
                message="""Dear Sir/Madam,<br><br>
                Kindly find the list of Permission Requests waiting for your approval:<br>{0}
                """.format(staff)
            )

   
    

@frappe.whitelist()
def permission_request_secondmanager_new():
    
    permission_requests = frappe.db.sql("""
        SELECT `tabPermission Request`.name, `tabPermission Request`.employee, 
        `tabPermission Request`.employee_name, `tabPermission Request`.session, `tabPermission Request`.custom_second_manager
        FROM `tabPermission Request` LEFT JOIN `tabEmployee`
        ON `tabPermission Request`.employee = `tabEmployee`.name
        WHERE `tabPermission Request`.workflow_state="SM Pending" and `tabEmployee`.employment_type != 'Agency'
        ORDER BY `tabPermission Request`.employee
    """, as_dict=True)

    if not permission_requests:
        return "No permission requests found in 'SM Pending' state."

    managers_permissions = {}
    for per in permission_requests:
        if per.custom_second_manager in managers_permissions:
            managers_permissions[per.custom_second_manager].append(per)
        else:
            managers_permissions[per.custom_second_manager] = [per]

    for manager, requests in managers_permissions.items():
        if manager:  
            staff = """
            <div style="text-align: center;">
                <h2 style="font-size: 16px;">Permission Request Report</h2>
            </div>
            <table style="border-collapse: collapse; width: 100%; border: 1px solid black; font-size: 10px;">
                <tr style="border: 1px solid black;">
                    <th style="padding: 4px; border: 1px solid black;">S.No</th>
                    <th style="padding: 4px; border: 1px solid black;">Employee</th>
                    <th style="padding: 4px; border: 1px solid black;">Employee Name</th>
                    <th style="padding: 4px; border: 1px solid black;">Permission Request</th>
                    <th style="padding: 4px; border: 1px solid black;">Session</th>
                </tr>
            """

            idx = 1  # Initialize the serial number

            for per in requests:
                staff += """
                <tr style="border: 1px solid black;">
                    <td style="padding: 4px; border: 1px solid black; text-align: center;">{0}</td>
                    <td style="padding: 4px; border: 1px solid black;">{1}</td>
                    <td style="padding: 4px; border: 1px solid black;">{2}</td>
                    <td style="padding: 4px; border: 1px solid black;">{3}</td>
                    <td style="padding: 4px; border: 1px solid black;">{4}</td>
                </tr>
                """.format(idx, per.employee, per.employee_name, per.name or ' ', per.session or '')

                idx += 1  # Increment the serial number

            staff += "</table>"

            frappe.sendmail(
                recipients=[manager],
                subject='Permission Request Report',
                message="""Dear Sir/Madam,<br><br>
                Kindly find the list of Permission Requests waiting for your approval:<br>{0}
                """.format(staff)
            )

   
@frappe.whitelist()
def od_hod_new():
    employee = frappe.db.sql("""
        SELECT `tabOn Duty Application`.employee, `tabOn Duty Application`.employee_name ,
        `tabOn Duty Application`.name,`tabOn Duty Application`.from_date_session,
        `tabOn Duty Application`.workflow_state
        FROM `tabOn Duty Application` 
        JOIN `tabEmployee`
        ON `tabOn Duty Application`.employee = `tabEmployee`.name 
        where `tabOn Duty Application`.Workflow_state="HR Pending" and `tabEmployee`.employment_type !='Agency'
        """,as_dict=True)
    
    staff = """
        <div style="text-align: center;">
                <h2 style="font-size: 16px;">On Duty Report</h2>
            </div>
            <table style="border-collapse: collapse; width: 100%; border: 1px solid black; font-size: 10px;">
                <tr style="border: 1px solid black;">
                    <th style="padding: 4px; border: 1px solid black;">Employee</th>
                    <th style="padding: 4px; border: 1px solid black;">Employee Name</th>
                    <th style="padding: 4px; border: 1px solid black;">On Duty</th>
                    <th style="padding: 4px; border: 1px solid black;">Session</th>

                </tr>
    """	
    
    for i in employee:
            
        staff += """
            <tr style="border: 1px solid black;">
                <td style="padding: 4px; border: 1px solid black;">{0}</td>
                <td style="padding: 4px; border: 1px solid black;">{1}</td>
                <td style="padding: 4px; border: 1px solid black;">{2}</td>
                <td style="padding: 4px; border: 1px solid black;">{3}</td>
                
            </tr>
            """.format(i.employee, i.employee_name,
                    i.name or ' ',i.from_date_session or '')
    staff += "</table>"
    user = frappe.db.sql("""
                    SELECT `tabUser`.name as name
                    FROM `tabUser`
                    LEFT JOIN `tabHas Role` ON `tabHas Role`.parent = `tabUser`.name where `tabHas Role`.Role="HOD" and `tabUser`.enabled=1
                    """,as_dict=True)
    if employee:
        for j in user:
            frappe.sendmail(
                recipients=[j.name],
                subject='On Duty Application Report',
                message="""Dear Sir/Mam,<br><br>
                        Kindly Find the list of On Duty Application waiting for your Approval:<br>{0}
                        """.format(staff)
            )
        


@frappe.whitelist()
def od_firstmanager_format_new():
    try:
        # Fetch On Duty applications pending for the first manager's approval
        employees = frappe.db.sql("""
        SELECT `tabOn Duty Application`.employee, `tabOn Duty Application`.employee_name , `tabOn Duty Application`.name,`tabOn Duty Application`.from_date_session,`tabOn Duty Application`.workflow_state
        FROM `tabOn Duty Application` 
        RIGHT JOIN `tabEmployee`
        ON `tabOn Duty Application`.employee = `tabEmployee`.name where `tabOn Duty Application`.Workflow_state="FM Pending" and `tabEmployee`.employment_type !='Agency'
        """,as_dict=True)


        if employees:
            # Organize On Duty applications by manager
            managers_reports = {}
            for emp in employees:
                if emp.custom_first_manager:
                    if emp.custom_first_manager not in managers_reports:
                        managers_reports[emp.custom_first_manager] = []
                    managers_reports[emp.custom_first_manager].append(emp)

            # Send emails to each manager
            for manager, reports in managers_reports.items():
                staff_report = """
                <div style="text-align: center;">
                    <h2 style="font-size: 16px;">On Duty Report</h2>
                </div>
                <table style="border-collapse: collapse; width: 100%; border: 1px solid black; font-size: 10px;">
                    <tr>
                        <th style="padding: 4px; border: 1px solid black;">Employee</th>
                        <th style="padding: 4px; border: 1px solid black;">Employee Name</th>
                        <th style="padding: 4px; border: 1px solid black;">On Duty</th>
                        <th style="padding: 4px; border: 1px solid black;">Session</th>
                    </tr>
                """
                
                for report in reports:
                    staff_report += """
                    <tr>
                        <td style="padding: 4px; border: 1px solid black;">{0}</td>
                        <td style="padding: 4px; border: 1px solid black;">{1}</td>
                        <td style="padding: 4px; border: 1px solid black;">{2}</td>
                        <td style="padding: 4px; border: 1px solid black;">{3}</td>
                    </tr>
                    """.format(report.employee, report.employee_name, report.name or ' ', report.from_date_session or '')

                staff_report += "</table>"

                frappe.sendmail(
                    recipients=[manager],
                    subject='On Duty Application Report',
                    message="""Dear Sir/Madam,<br><br>
                    Kindly find the list of On Duty Applications waiting for your approval:<br>{0}
                    """.format(staff_report)
                )

            

    except Exception as e:
        # Log any exceptions that occur
        frappe.log_error(f"Error in od_firstmanager: {str(e)}", "On Duty Application Report Error")

@frappe.whitelist()
def od_secondmanager_new():
    employee = frappe.db.sql("""
        SELECT `tabOn Duty Application`.employee, `tabOn Duty Application`.employee_name , `tabOn Duty Application`.name,`tabOn Duty Application`.from_date_session,`tabOn Duty Application`.workflow_state
        FROM `tabOn Duty Application` 
        RIGHT JOIN `tabEmployee`
        ON `tabOn Duty Application`.employee = `tabEmployee`.name where `tabOn Duty Application`.Workflow_state="Pending for Second Manager" and `tabEmployee`.employment_type !='Agency'
        """,as_dict=True)
    staff = """
        <div style="text-align: center;">
                <h2 style="font-size: 16px;">On Duty Report</h2>
            </div>
            <table style="border-collapse: collapse; width: 100%; border: 1px solid black; font-size: 10px;">
                <tr style="border: 1px solid black;">
                    <th style="padding: 4px; border: 1px solid black;">Employee</th>
                    <th style="padding: 4px; border: 1px solid black;">Employee Name</th>
                    <th style="padding: 4px; border: 1px solid black;">On Duty</th>
                    <th style="padding: 4px; border: 1px solid black;">Session</th>

                </tr>
    """	
    
    for i in employee:
            
        staff += """
            <tr style="border: 1px solid black;">
                <td style="padding: 4px; border: 1px solid black;">{0}</td>
                <td style="padding: 4px; border: 1px solid black;">{1}</td>
                <td style="padding: 4px; border: 1px solid black;">{2}</td>
                <td style="padding: 4px; border: 1px solid black;">{3}</td>
                
            </tr>
            """.format(i.employee_id, i.employee_name,
                    i.name or ' ',i.from_date_session or '')
    staff += "</table>"
    
    if employee:
        for i in employee:
            frappe.sendmail(
                recipients=[i.second_manager],
                subject='On Duty Application Report',
                message="""Dear Sir/Mam,<br><br>
                        Kindly Find the list of On Duty Application waiting for your Approval:<br>{0}
                        """.format(staff)
            )
        


@frappe.whitelist()
def ot_hours_mail_alert_new():
    yesterday = frappe.utils.add_days(frappe.utils.today(), -1)

    # Initialize the HTML content for the OT report
    staff = """
        <div style="text-align: center;">
            <h2 style="font-size: 16px;">OT Hours Report</h2>
        </div>
        <table style="border-collapse: collapse; width: 100%; border: 1px solid black; font-size: 10px;">
            <tr style="border: 1px solid black;">
                <th style="padding: 4px; border: 1px solid black;">S.No</th>
                <th style="padding: 4px; border: 1px solid black;">Employee</th>
                <th style="padding: 4px; border: 1px solid black;">Employee Name</th>
                <th style="padding: 4px; border: 1px solid black;">Department</th>
                <th style="padding: 4px; border: 1px solid black;">Attendance Date</th>
                <th style="padding: 4px; border: 1px solid black;">OT Hours</th>
                <th style="padding: 4px; border: 1px solid black;">Shift</th>
            </tr>
    """
    
    idx = 1
    no_ot = True

    # Fetching attendance records for yesterday
    attendance = frappe.get_all(
    "Attendance",
        filters={
            "attendance_date": yesterday,
            "docstatus": ("!=", 2),
            "custom_ot_hours": ("!=", "00:00:00"),
            "custom_employee_category": ["is", "set"]
        },
        fields=[
            "name", "employee", "employee_name", "department", 
            "custom_ot_hours", "status", "custom_employee_category", 
            "attendance_date", "shift"
        ]
    )


    for att in attendance:
        ot_applicable = frappe.db.get_value("Employee", {"name": att.employee}, "custom_ot_applicable")       
        if att.custom_employee_category == "White Collar" and ot_applicable == 1:
            no_ot = False
            staff += """
            <tr style="border: 1px solid black;">
                <td style="padding: 4px; border: 1px solid black; text-align: center;">{0}</td>
                <td style="padding: 4px; border: 1px solid black;">{1}</td>
                <td style="padding: 4px; border: 1px solid black;">{2}</td>
                <td style="padding: 4px; border: 1px solid black;">{3}</td>
                <td style="padding: 4px; border: 1px solid black; text-align: center;">{4}</td>
                <td style="padding: 4px; border: 1px solid black; text-align: center;">{5}</td>
                <td style="padding: 4px; border: 1px solid black; text-align: center;">{6}</td>
            </tr>
            """.format(idx, att.employee, att.employee_name, att.department,
                        format_date(att.attendance_date) or ' ', att.custom_ot_hours or ' ',
                        att.shift or ' ')
            idx += 1
        elif not att.custom_employee_category == "White Collar":
            no_ot = False
            staff += """
            <tr style="border: 1px solid black;">
                <td style="padding: 4px; border: 1px solid black; text-align: center;">{0}</td>
                <td style="padding: 4px; border: 1px solid black;">{1}</td>
                <td style="padding: 4px; border: 1px solid black;">{2}</td>
                <td style="padding: 4px; border: 1px solid black;">{3}</td>
                <td style="padding: 4px; border: 1px solid black; text-align: center;">{4}</td>
                <td style="padding: 4px; border: 1px solid black; text-align: center;">{5}</td>
                <td style="padding: 4px; border: 1px solid black; text-align: center;">{6}</td>
            </tr>
            """.format(idx, att.employee, att.employee_name, att.department,
                        format_date(att.attendance_date) or ' ', att.custom_ot_hours or ' ',
                        att.shift or ' ')
            idx += 1
    if no_ot:
        staff = """
        <div style="text-align: center;">
            <h2 style="font-size: 16px;">No OT hours for yesterday.</h2>
        </div>
        """
    else:
        staff += "</table>"

    # Fetching HOD users to send the email to
    users = frappe.db.sql("""
        SELECT `tabUser`.name as name
        FROM `tabUser`
        LEFT JOIN `tabHas Role` ON `tabHas Role`.parent = `tabUser`.name
        WHERE `tabHas Role`.role = "HOD" AND `tabUser`.enabled = 1
    """, as_dict=True)

    # if not no_ot:
    for user in users:
        frappe.sendmail(
            recipients=[user.name],
            subject='OT Hours Report',
            message="""Dear Sir,<br><br>
                Kindly find the attached Employee OT Hours List for yesterday:<br>{0}
            """.format(staff)
        )
        
    


@frappe.whitelist()
def head_count_mail_alert_new():
    args = frappe.local.form_dict
    yesterday = add_days(frappe.utils.today(), -1)
    data = get_data(yesterday)
    html_report = generate_html_report(data)

    recipients = ['dilek.ulu@irecambioindia.com', 'hr@irecambioindia.com',
    'prabakar@irecambioindia.com', 'deepak.krishnamoorthy@irecambioindia.com']
    
    frappe.sendmail(
        recipients=recipients,
        subject='Head Count Report',
        message=f"""Dear Sir,<br><br>
                    Kindly find the attached Employee's Head Count List for yesterday :<br>{html_report}
                """
    )

def generate_html_report(data):
    html = """
    <div style="text-align: center;">
        <h2 style="font-size: 16px;">Head Count Report</h2>
    </div>
    <table style="border-collapse: collapse; width: 100%; border: 1px solid black; font-size: 10px;">
        <tr style="border: 1px solid black;">
            <th style="padding: 4px; border: 1px solid black;">S.NO</th>
            <th style="padding: 4px; border: 1px solid black;">DEPARTMENT</th>
            <th style="padding: 4px; border: 1px solid black;">SHIFT 1 HEAD COUNT</th>
            <th style="padding: 4px; border: 1px solid black;">SHIFT 2 HEAD COUNT</th>
            <th style="padding: 4px; border: 1px solid black;">SHIFT G HEAD COUNT</th>
            <th style="padding: 4px; border: 1px solid black;">TOTAL</th>
            <th style="padding: 4px; border: 1px solid black;">SHIFT 1 OVERTIME HRS</th>
            <th style="padding: 4px; border: 1px solid black;">SHIFT 2 OVERTIME HRS</th>
            <th style="padding: 4px; border: 1px solid black;">SHIFT G OVERTIME HRS</th>
            <th style="padding: 4px; border: 1px solid black;">TOTAL</th>
        </tr>
    """
    for row in data:
        html += "<tr>"
        for cell in row:
            html += f"<td style='padding: 4px; border: 1px solid black;'>{cell}</td>"
        html += "</tr>"

    html += "</table>"
    return html

def get_data(yesterday):
    data = []
    row = []
    tot1 = tot2 = tot3 = tot4 = tot5 = tot6 = tot7 = tot8 = 0
    s_no = 1
    departments = frappe.db.sql("""
        SELECT DISTINCT department
        FROM `tabAttendance`
        WHERE attendance_date = %s
        AND docstatus != 2
    """, (yesterday), as_dict=True)

    for dept in departments:
        department = dept.department

        shift1_data = frappe.db.sql("""
			SELECT COUNT(`tabAttendance`.status) AS shift1_count, SUM(`tabAttendance`.custom_ot_hours) AS shift1_overtime
			FROM `tabAttendance` LEFT JOIN `tabEmployee` ON `tabAttendance`.employee = `tabEmployee`.name
			WHERE `tabAttendance`.attendance_date = %s
			AND `tabAttendance`.docstatus != 2
			AND `tabAttendance`.in_time IS NOT NULL
			AND `tabAttendance`.department = %s 
			AND `tabAttendance`.shift = '1' AND `tabEmployee`.employment_type !='Agency'
		""", (yesterday, department), as_dict=True)

        shift1_count = shift1_data[0].shift1_count if shift1_data and shift1_data[0].shift1_count is not None else 0
        shift1_overtime = shift1_data[0].shift1_overtime if shift1_data and shift1_data[0].shift1_overtime is not None else 0.0
        shift1_overtime_hours = flt(shift1_overtime) / 10000

        shift2_data = frappe.db.sql("""
			SELECT COUNT(`tabAttendance`.status) AS shift2_count, SUM(`tabAttendance`.custom_ot_hours) AS shift2_overtime
			FROM `tabAttendance` LEFT JOIN `tabEmployee` ON `tabAttendance`.employee = `tabEmployee`.name
			WHERE `tabAttendance`.attendance_date =%s
			AND `tabAttendance`.docstatus != 2
			AND `tabAttendance`.in_time IS NOT NULL
			AND `tabAttendance`.department = %s 
			AND `tabAttendance`.shift = '2' AND `tabEmployee`.employment_type !='Agency'
		""", (yesterday, department), as_dict=True)


        shift2_count = shift2_data[0].shift2_count if shift2_data and shift2_data[0].shift2_count is not None else 0
        shift2_overtime = shift2_data[0].shift2_overtime if shift2_data and shift2_data[0].shift2_overtime is not None else 0.0
        shift2_overtime_hours = flt(shift2_overtime) / 10000
        
        shiftg_data = frappe.db.sql("""
			SELECT COUNT(`tabAttendance`.status) AS shiftg_count, SUM(`tabAttendance`.custom_ot_hours) AS shiftg_overtime
			FROM `tabAttendance` LEFT JOIN `tabEmployee` ON `tabAttendance`.employee = `tabEmployee`.name
			WHERE `tabAttendance`.attendance_date = %s
			AND `tabAttendance`.docstatus != 2
			AND `tabAttendance`.in_time IS NOT NULL
			AND `tabAttendance`.department = %s 
			AND `tabAttendance`.shift = 'G' AND `tabEmployee`.employment_type !='Agency'
		""", (yesterday, department), as_dict=True)


        shiftg_count = shiftg_data[0].shiftg_count if shiftg_data and shiftg_data[0].shiftg_count is not None else 0
        shiftg_overtime = shiftg_data[0].shiftg_overtime if shiftg_data and shiftg_data[0].shiftg_overtime is not None else 0.0
        shiftg_overtime_hours = flt(shiftg_overtime) / 10000

        shift3_data = frappe.db.sql("""
			SELECT COUNT(`tabAttendance`.status) AS shift3_count, SUM(`tabAttendance`.custom_ot_hours) AS shift3_overtime
			FROM `tabAttendance` LEFT JOIN `tabEmployee` ON `tabAttendance`.employee = `tabEmployee`.name
			WHERE `tabAttendance`.attendance_date = %s
			AND `tabAttendance`.docstatus != 2
			AND `tabAttendance`.in_time IS NOT NULL
			AND `tabAttendance`.department = %s 
			AND `tabAttendance`.shift = '3' AND `tabEmployee`.employment_type !='Agency'
		""", (yesterday, department), as_dict=True)

        shift3_count = shift3_data[0].shift3_count if shift3_data and shift3_data[0].shift3_count is not None else 0
        shift3_overtime = shift3_data[0].shift3_overtime if shift3_data and shift3_data[0].shift3_overtime is not None else 0.0
        shift3_overtime_hours = flt(shift3_overtime) / 10000
        
        total_over_time = flt(shift1_overtime_hours) + flt(shift2_overtime_hours)+flt(shiftg_overtime_hours)+flt(shift3_overtime_hours)
        total_count = shift1_count + shift2_count +shiftg_count+shift3_count
        
        if flt(shift1_count) or flt(shift2_count) or flt(shiftg_count) or flt(shift3_count):
            data.append([
                s_no,
                department,
                flt(shift1_count),
                flt(shift2_count),
                flt(shiftg_count),
                total_count,
                flt(shift1_overtime_hours),
                flt(shift2_overtime_hours),
                flt(shiftg_overtime_hours),
                total_over_time
            ])
            s_no += 1

        tot1 += shift1_count
        tot2 += shift2_count
        tot3 += shiftg_count
        tot4 += total_count
        tot5 += shift1_overtime_hours
        tot6 += shift2_overtime_hours
        tot7 += shiftg_overtime_hours
        tot8 += total_over_time

    row += ['Total', '', tot1, tot2, tot3, tot4, tot5, tot6, tot7, tot8]
    data.append(row)
    return data

@frappe.whitelist()
def late_entry_mail_alert_for_G_shift_new():
    today = frappe.utils.today()
    attendance = frappe.db.sql("""
        SELECT * FROM `tabAttendance` LEFT JOIN `tabEmployee` 
        ON `tabAttendance`.employee = `tabEmployee`.name
        WHERE `tabAttendance`.attendance_date = %s AND `tabAttendance`.docstatus != 2 and `tabEmployee`.employment_type!='Agency'
        order by `tabAttendance`.employee
    """, (today,), as_dict=True)
    staff = """
        <div style="text-align: center;">
            <h2 style="font-size: 16px;">Late Entry Report</h2>
        </div>
        <table style="border-collapse: collapse; width: 100%; border: 1px solid black; font-size: 10px;">
            <tr style="border: 1px solid black;">
                <th style="padding: 4px; border: 1px solid black;">Employee</th>
                <th style="padding: 4px; border: 1px solid black;">Employee Name</th>
                <th style="padding: 4px; border: 1px solid black;">Department</th>
                <th style="padding: 4px; border: 1px solid black;">Attendance Date</th>
                <th style="padding: 4px; border: 1px solid black;">Late Entry Time</th>
                <th style="padding: 4px; border: 1px solid black;">Shift</th>
            </tr>
    """
    no_ot = True
    for att in attendance:
        if att.late_entry and att.shift == 'G':
            if att.custom_late_entry_time:
                dt = datetime.strptime(str(att.custom_late_entry_time), "%H:%M:%S.%f")
                time_string_no_ms = dt.strftime("%H:%M:%S")
                no_ot = False
                staff += """
                <tr style="border: 1px solid black;">
                    <td style="padding: 4px; border: 1px solid black;">{0}</td>
                    <td style="padding: 4px; border: 1px solid black;">{1}</td>
                    <td style="padding: 4px; border: 1px solid black;">{2}</td>
                    <td style="padding: 4px; border: 1px solid black;text-align: center;">{3}</td>
                    <td style="padding: 4px; border: 1px solid black;text-align: center;">{4}</td>
                    <td style="padding: 4px; border: 1px solid black;text-align: center;">{5}</td>
                </tr>
                """.format(att.employee, att.employee_name, att.department,
                        format_date(att.attendance_date) or ' ',time_string_no_ms or ' ',
                            att.shift or ' ')
    if no_ot:
        staff = """
        <div style="text-align: center;">
            <h2 style="font-size: 16px;">No Late Entry for today.</h2>
        </div>
        """
    else:
        staff += "</table>"
    if attendance:	
        frappe.sendmail(
                recipients=['dilek.ulu@irecambioindia.com', 'hr@irecambioindia.com', 'prabakar@irecambioindia.com', 'deepak.krishnamoorthy@irecambioindia.com'],
                subject='Late Entry Report',
                message="""Dear Sir,<br><br>
                        Kindly find the attached Employee Late Entry List for today:<br>{0}
                        """.format(staff)
            )
  
@frappe.whitelist()
def late_entry_mail_alert_for_2_shift_new():
    today = frappe.utils.today()
    attendance = frappe.db.sql("""
        SELECT * FROM `tabAttendance` LEFT JOIN `tabEmployee` 
        ON `tabAttendance`.employee = `tabEmployee`.name
        WHERE `tabAttendance`.attendance_date = %s AND `tabAttendance`.docstatus != 2 and `tabEmployee`.employment_type!='Agency'
        order by `tabAttendance`.employee
    """, (today,), as_dict=True)
    staff = """
        <div style="text-align: center;">
            <h2 style="font-size: 16px;">Late Entry Report</h2>
        </div>
        <table style="border-collapse: collapse; width: 100%; border: 1px solid black; font-size: 10px;">
            <tr style="border: 1px solid black;">
                <th style="padding: 4px; border: 1px solid black;">Employee</th>
                <th style="padding: 4px; border: 1px solid black;">Employee Name</th>
                <th style="padding: 4px; border: 1px solid black;">Department</th>
                <th style="padding: 4px; border: 1px solid black;">Attendance Date</th>
                <th style="padding: 4px; border: 1px solid black;">Late Entry Time</th>
                <th style="padding: 4px; border: 1px solid black;">Shift</th>
            </tr>
    """
    no_ot = True
    for att in attendance:
        if att.late_entry and att.shift == '2':
            if att.custom_late_entry_time:
                dt = datetime.strptime(str(att.custom_late_entry_time), "%H:%M:%S.%f")
                time_string_no_ms = dt.strftime("%H:%M:%S")
                no_ot = False
                staff += """
                <tr style="border: 1px solid black;">
                    <td style="padding: 4px; border: 1px solid black;">{0}</td>
                    <td style="padding: 4px; border: 1px solid black;">{1}</td>
                    <td style="padding: 4px; border: 1px solid black;">{2}</td>
                    <td style="padding: 4px; border: 1px solid black;text-align: center;">{3}</td>
                    <td style="padding: 4px; border: 1px solid black;text-align: center;">{4}</td>
                    <td style="padding: 4px; border: 1px solid black;text-align: center;">{5}</td>
                </tr>
                """.format(att.employee, att.employee_name, att.department,
                        format_date(att.attendance_date) or ' ',time_string_no_ms or ' ',
                            att.shift or ' ')
    if no_ot:
        staff = """
        <div style="text-align: center;">
            <h2 style="font-size: 16px;">No Late Entry for today.</h2>
        </div>
        """
    else:
        staff += "</table>"
    if attendance:	
        frappe.sendmail(
                recipients=['dilek.ulu@irecambioindia.com', 'hr@irecambioindia.com', 'prabakar@irecambioindia.com', 'deepak.krishnamoorthy@irecambioindia.com'],
                subject='Late Entry Report',
                message="""Dear Sir,<br><br>
                        Kindly find the attached Employee Late Entry List for today:<br>{0}
                        """.format(staff)
            )


def create_absent_mail():
    job = frappe.db.exists('Scheduled Job Type', 'late_entry_mail_alert_for_2_shift_new')
    if not job:
        sjt = frappe.new_doc("Scheduled Job Type")
        sjt.update({
            "method": 'ir.attendance_custom.late_entry_mail_alert_for_2_shift_new',
            "frequency": 'Cron',
            "cron_format": "0 18 * * *"
        })
        sjt.save(ignore_permissions=True)
        
@frappe.whitelist()
#send a mail alert if any scheduled job failed
def schedule_log_fail_new(doc,method):
    if doc.status=='Failed':
        message = """
        The schedule Job type <b>{}</b> is failed.<br> Kindly check the log <b>{}</b>""".format(doc.scheduled_job_type,doc.name)
        frappe.sendmail(
                recipients=["erp@groupteampro.com"],
                subject='Scheduled Job type failed(IR)',
                message=message
            )
        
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
