# import frappe
# from frappe.utils import getdate, add_days, date_diff

# # @frappe.whitelist()
# # def get_attendance_events(start, end):

# #     employee = frappe.db.get_value("Employee", {"user_id": frappe.session.user}, "name")

# #     if not employee:
# #         return []

# #     records = frappe.get_all(
# #         "Attendance",
# #         filters={
# #             "employee": employee,
# #             "attendance_date": ["between", [start, end]]
# #         },
# #         fields=["name", "attendance_date", "status",
# #                 "in_time", "out_time",
# #                 "custom_on_duty_application",
# #                 "custom_attendance_permission"]
# #     )

# #     events = []

# #     for att in records:

# #         event = get_event_style(att)
# #         event.update({
# #             "start": att.attendance_date,
# #             "id": att.name
# #         })

# #         events.append(event)

# #     return events




# @frappe.whitelist()
# def get_attendance_events(start, end):

#     employee = frappe.db.get_value("Employee", {"user_id": frappe.session.user}, "name")

#     if not employee:
#         return []

#     no_of_days = date_diff(end, start) + 1
#     dates = [add_days(start, i) for i in range(no_of_days)]

#     events = []

#     for d in dates:

#         att = frappe.db.get_value(
#             "Attendance",
#             {"employee": employee, "attendance_date": d},
#             ["name", "status", "in_time", "out_time",
#              "custom_on_duty_application", "custom_attendance_permission"],
#             as_dict=True
#         )

#         # ✅ IF Attendance موجود
#         if att:
#             event = get_event_style(att)
#             event.update({
#                 "start": d,
#                 "id": att.name
#             })
#             events.append(event)

#         # ❗ NO Attendance → check Holiday
#         else:
#             holiday = check_holiday(d, employee)

#             if holiday[0] == "WW":
#                 events.append({
#                     "title": "WW",
#                     "start": d,
#                     "backgroundColor": "#de87c4"  # blue
#                 })

#             elif holiday[0] == "HH":
#                 events.append({
#                     "title": holiday[1] or "Holiday",
#                     "start": d,
#                     "backgroundColor": "#6f42c1"  # violet
#                 })

#     return events

# def get_event_style(att):

#     status = att.status

#     # 🔵 LEAVE (HIGH PRIORITY)
#     if att.leave_application:
#         if att.in_time:
#             return {
#                 "title": "L/P",
#                 "backgroundColor": "linear-gradient(to right, #ffc107 50%, #28a745 50%)"
#             }
#         else:
#             return {
#                 "title": "L/A",
#                 "backgroundColor": "linear-gradient(to right, #ffc107 50%, #dc3545 50%)"
#             }

#     # 🟠 ON DUTY (NEXT PRIORITY)
#     if att.custom_on_duty_application:
#         if att.in_time:
#             return {
#                 "title": "OD/P",
#                 "backgroundColor": "linear-gradient(to right, #fd7e14 50%, #28a745 50%)"
#             }
#         else:
#             return {
#                 "title": "OD/A",
#                 "backgroundColor": "linear-gradient(to right, #fd7e14 50%, #dc3545 50%)"
#             }

#     # 🟣 PERMISSION
#     if att.custom_attendance_permission:
#         return {
#             "title": "PR",
#             "backgroundColor": "#6f42c1"
#         }

#     # 🟩🟥 HALF DAY
#     if status == "Half Day":
#         if att.in_time:
#             return {
#                 "title": "P/L",
#                 "backgroundColor": "linear-gradient(to right, #28a745 50%, #ffc107 50%)"
#             }
#         else:
#             return {
#                 "title": "P/A",
#                 "backgroundColor": "linear-gradient(to right, #28a745 50%, #dc3545 50%)"
#             }

#     # 🟩 PRESENT
#     if status == "Present":
#         return {
#             "title": "P",
#             "backgroundColor": "#28a745"
#         }

#     # 🟥 ABSENT
#     if status == "Absent":
#         return {
#             "title": "A",
#             "backgroundColor": "#dc3545"
#         }

#     # Default
#     return {
#         "title": status or "NA",
#         "backgroundColor": "#6c757d"
#     }
# def get_color(status):
#     return {
#         "Present": "#28a745",   # green
#         "Absent": "#dc3545",    # red
#         "On Leave": "#ffc107",  # yellow
#         "Half Day": "#17a2b8"   # blue
#     }.get(status, "#6c757d")
    
    
# def check_holiday(date,emp):
#     holiday_list = frappe.db.get_value('Employee',{'name':emp},'holiday_list')
#     holiday = frappe.db.sql("""select `tabHoliday`.holiday_date,`tabHoliday`.weekly_off, `tabHoliday`.description from `tabHoliday List` 
#     left join `tabHoliday` on `tabHoliday`.parent = `tabHoliday List`.name where `tabHoliday List`.name = '%s' and holiday_date = '%s' """%(holiday_list,date),as_dict=True)
#     doj= frappe.db.get_value("Employee",{'name':emp},"date_of_joining")
#     status = ''
#     desc = ''
#     week=''
#     relieving_date = frappe.db.get_value('Employee',{'name':emp},'relieving_date')
#     if holiday :
#         if relieving_date and holiday[0].holiday_date >= relieving_date:
#             status ="L"
#             desc="Left"
#         elif doj <= holiday[0].holiday_date:
#             if holiday[0].weekly_off == 1:
#                 status = "WW"
#                 desc = "Weekly Off"
#             else:
#                 status = "HH"
#                 desc = holiday[0].description
#         else:
#             status = 'NJ'
#             desc = "Not Joined"
#     return status,desc
       
       
import frappe
from frappe.utils import getdate, add_days, date_diff


def get_attendance_status_label(att):

    status = att.get("status")
    leave_type = att.get("leave_type")
    in_time = att.get("in_time")

    #  LEAVE
    if leave_type:
        leave_map = {
            "Bereavement leave": "BL",
            "Casual Leave": "CL",
            "Compensatory Off": "COFF",
            "Earned Leave": "EL",
            "Leave Without Pay": "LOP",
            "Marriage leave": "MAL",
            "Maternity leave": "MTL",
            "Medical Leave": "MDL",
            "Menstruation Leave": "MSL",
            "Paternity leaves": "PL",
            "Privilege Leave": "PVL",
            "Sick Leave": "SL",
            "Sabbatical Leave": "SBL"
        }

        leave = leave_map.get(leave_type, leave_type)

        if status == "Half Day":
            if in_time:
                return "P/" + leave
            else:
                return "A/" + leave

        return leave

    #  ON DUTY
    if att.get("custom_on_duty_application"):
        if in_time:
            return "P/OD"
        else:
            return "A/OD"

    #  PERMISSION
    if att.get("custom_attendance_permission"):
        frappe.errprint("PErmison")
        if status == 'Present':
            pr = frappe.db.get_value(
                "Permission Request",
                {
                    'docstatus': ('!=', '2'),
                    "name": att.get("custom_attendance_permission")
                },
                'session' 
            )
            frappe.errprint(f"Permission Session: {pr}")
            if pr == 'Second Half':
                return "P/PR"
            elif pr == 'First Half':
                return "PR/P"
        else:
            return "PR/A"
            
#  HALF DAY
    if status == "Half Day":
        if in_time:
            return "P/A"
        else:
            return "A/P"

    # PRESENT
    if status == "Present":
        return "P"

    # ABSENT
    if status == "Absent":
        return "A"

    return status or "NA"


# def get_color_from_label(label):

#     if label == "P":
#         return "#28a745"  # Green

#     if label == "A":
#         return "#dc3545"  # Red

#     if "OD" in label:
#         return "#fd7e14"  # Orange

#     if "PR" in label:
#         return "#6f42c1"  # Purple

#     if any(x in label for x in ["CL", "SL", "EL", "LOP", "ML", "BL"]):
#         return "#ffc107"  # Yellow

#     if "/" in label:
#         return "linear-gradient(to right, #28a745 50%, #dc3545 50%)"

#     return "#6c757d"
def get_color_from_label(label):

    if label == "P":
        return "#28a745"  # Green

    if label == "A":
        return "#dc3545"  # Red

    # 🔴 LOP → RED (High Priority)
    if "LOP" in label:
        return "#dc3545"

    if "OD" in label:
        return "#fd7e14"  # Orange

    if "PR" in label:
        return "#6f42c1"  # Purple

    # 🟡 Other Leaves
    if any(x in label for x in ["CL", "SL", "EL", "ML", "BL"]):
        return "#ffc107"  # Yellow

    # 🔀 Mixed (Half Day etc.)
    if "/" in label:
        return "linear-gradient(to right, #28a745 50%, #dc3545 50%)"

    return "#6c757d"

def check_holiday(date, emp):
    holiday_list = frappe.db.get_value('Employee', emp, 'holiday_list')

    holiday = frappe.db.sql("""
        SELECT holiday_date, weekly_off, description
        FROM `tabHoliday`
        WHERE parent = %s AND holiday_date = %s
    """, (holiday_list, date), as_dict=True)

    if holiday:
        if holiday[0].weekly_off:
            return "WW", "Weekly Off"
        else:
            return "HH", holiday[0].description

    return "", ""


@frappe.whitelist()
def get_attendance_events(start, end):

    employee = frappe.db.get_value(
        "Employee",
        {"user_id": frappe.session.user},
        "name"
    )

    if not employee:
        return []

    no_of_days = date_diff(end, start) + 1
    dates = [add_days(start, i) for i in range(no_of_days)]

    events = []

    # for d in dates:

    #     att = frappe.db.get_value(
    #         "Attendance",
    #         {"employee": employee, "attendance_date": d},
    #         [
    #             "name",
    #             "status",
    #             "leave_type",
    #             "in_time",
    #             "custom_on_duty_application",
    #             "custom_attendance_permission"
    #         ],
    #         as_dict=True
    #     )

    #     #  IF ATTENDANCE EXISTS
    #     if att:
    #         label = get_attendance_status_label(att)

    #         events.append({
    #             "title": label,
    #             "start": d,
    #             "id": att.get("name"),
    #             "backgroundColor": get_color_from_label(label)
    #         })

    #     #  NO ATTENDANCE → HOLIDAY
    #     else:
    #         h_status, h_desc = check_holiday(d, employee)

    #         if h_status == "WW":
    #             events.append({
    #                 "title": "WW",
    #                 "start": d,
    #                 "backgroundColor": "#5C73CD"
    #             })

    #         elif h_status == "HH":
    #             events.append({
    #                 "title": h_desc or "Holiday",
    #                 "start": d,
    #                 "backgroundColor": "#e960a9"
    #             })
    for d in dates:

        # 🔥 FIRST check Holiday
        h_status, h_desc = check_holiday(d, employee)

        # ✅ If Weekly Off → ALWAYS show WW (ignore attendance)
        if h_status == "WW":
            events.append({
                "title": "WW",
                "start": d,
                "backgroundColor": "#5C73CD"
            })
            continue

        # ✅ If Holiday → show Holiday (ignore attendance if needed)
        if h_status == "HH":
            events.append({
                "title": h_desc or "Holiday",
                "start": d,
                "backgroundColor": "#e960a9"
            })
            continue

        # 👇 THEN check Attendance
        att = frappe.db.get_value(
            "Attendance",
            {"employee": employee, "attendance_date": d},
            [
                "name",
                "status",
                "leave_type",
                "in_time",
                "custom_on_duty_application",
                "custom_attendance_permission"
            ],
            as_dict=True
        )

        if att:
            label = get_attendance_status_label(att)

            events.append({
                "title": label,
                "start": d,
                "id": att.get("name"),
                "backgroundColor": get_color_from_label(label)
            })
            
    return events