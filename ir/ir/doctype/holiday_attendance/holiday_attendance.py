# Copyright (c) 2025, TEAMPROO and contributors
# For license information, please see license.txt

from __future__ import print_function
from pickle import TRUE
from time import strptime
from traceback import print_tb
import frappe
from frappe.utils.data import ceil, get_time, get_year_start
# import pandas as pd
import json
import datetime
from frappe.utils import (getdate, cint, add_months, date_diff, add_days,
    nowdate, get_datetime_str, cstr, get_datetime, now_datetime, format_datetime)
from datetime import datetime
from calendar import monthrange
from frappe import _, msgprint
from frappe.utils import flt
from frappe.utils import cstr, cint, getdate,get_first_day, get_last_day, today, time_diff_in_hours
import requests
from datetime import date, timedelta,time
from datetime import datetime, timedelta
from frappe.utils import get_url_to_form
import math
import dateutil.relativedelta
import datetime as dt
from datetime import datetime, timedelta
from frappe.model.document import Document


class HolidayAttendance(Document):
    pass

status_map = {
    "Present": "P",
    "Absent": "A",
    "Half Day": "HD",
    "On Leave":"On Leave",
    "Work From Home": "WFH",
    "Holiday": "HH",
    "Weekly Off": "WW",
    "Leave Without Pay": "LOP",
    "Casual Leave": "CL",
    "Earned Leave": "EL",
    "ESI Leave": "ESI",
    "Compensatory Off": "C-OFF",
}

def mark_attendance_from_checkin(employee,time,log_type):
    att_date = time.date()
    att_time = time.time()
    shift = ''
    if log_type == 'IN' and datetime.strptime('05:00:00', '%H:%M:%S').time() < att_time < datetime.strptime('22:00:00', '%H:%M:%S').time():
        
        checkins = frappe.db.sql("""select * from `tabEmployee Checkin` where employee = '%s' and log_type = 'IN' and date(time) = '%s' and time(time) between "05:00:00" and "22:00:00" order by time ASC"""%(employee,att_date),as_dict=True)
        employement_type = frappe.db.get_value("Employee",{"name":employee},["employment_type"])
        if not employement_type =="Agency":
            actual_shift=frappe.db.get_value('Employee',{'name':employee},['custom_shift'])
            if actual_shift=='Single':
                shift=frappe.db.get_value('Employee',{'name':employee},['default_shift'])
            else:
                shift1 = frappe.db.get_value('Shift Type',{'name':'1'},['custom_checkin_start_time','custom_checkin_end_time'])
                shift2 = frappe.db.get_value('Shift Type',{'name':'2'},['custom_checkin_start_time','custom_checkin_end_time'])
                shift3 = frappe.db.get_value('Shift Type',{'name':'3'},['custom_checkin_start_time','custom_checkin_end_time'])
                shift4 = frappe.db.get_value('Shift Type',{'name':'4'},['custom_checkin_start_time','custom_checkin_end_time'])
                shiftG = frappe.db.get_value('Shift Type',{'name':'G'},['custom_checkin_start_time','custom_checkin_end_time'])
                value = frappe.db.get_value("Special Occassions",{"date":att_date},["shift"])
                shift_assignment = frappe.db.get_value("Shift Assignment",{"employee":employee,"start_date":att_date},["shift_type"])
                shift_start_time = frappe.db.get_value('Shift Type',{'name':shift_assignment},['custom_checkin_start_time','custom_checkin_end_time'])
                if shift_assignment and shift_start_time:
                    if (datetime.min + shift_start_time[0]).time() < checkins[0].time.time() < (datetime.min + shift_start_time[1]).time():
                        shift = shift_assignment
                    else:
                        if (datetime.min + shift1[0]).time() < checkins[0].time.time() < (datetime.min + shift1[1]).time():
                            shift = '1'
                        elif (datetime.min + shift2[0]).time() < checkins[0].time.time() < (datetime.min + shift2[1]).time():
                            shift = '2'
                        elif (datetime.min + shift3[0]).time() < checkins[0].time.time() < (datetime.min + shift3[1]).time():
                            shift ='3'
                        elif (datetime.min + shift4[0]).time() < checkins[0].time.time() < (datetime.min + shift4[1]).time():
                            shift ='4'
                        elif (datetime.min + shiftG[0]).time() < checkins[0].time.time() < (datetime.min + shiftG[1]).time():
                            shift ='G'
                        elif value:
                            shift = value
                        
                        else:
                            shift = ''
                else:
                    if (datetime.min + shift1[0]).time() < checkins[0].time.time() < (datetime.min + shift1[1]).time():
                        shift = '1'
                    elif (datetime.min + shift2[0]).time() < checkins[0].time.time() < (datetime.min + shift2[1]).time():
                        shift = '2'
                    elif (datetime.min + shift3[0]).time() < checkins[0].time.time() < (datetime.min + shift3[1]).time():
                        shift ='3'
                    elif (datetime.min + shift4[0]).time() < checkins[0].time.time() < (datetime.min + shift4[1]).time():
                        shift ='4'
                    elif (datetime.min + shiftG[0]).time() < checkins[0].time.time() < (datetime.min + shiftG[1]).time():
                        shift ='G'
                    elif value:
                        shift = value
                    
                    else:
                        shift = ''
        else:
            shift1 = frappe.db.get_value('Shift Type',{'name':'1'},['custom_checkin_start_time','custom_checkin_end_time'])
            shift2 = frappe.db.get_value('Shift Type',{'name':'2'},['custom_checkin_start_time','custom_checkin_end_time'])
            shift3 = frappe.db.get_value('Shift Type',{'name':'3'},['custom_checkin_start_time','custom_checkin_end_time'])
            shift4 = frappe.db.get_value('Shift Type',{'name':'4'},['custom_checkin_start_time','custom_checkin_end_time'])
            shiftG = frappe.db.get_value('Shift Type',{'name':'G'},['custom_checkin_start_time','custom_checkin_end_time'])
            value = frappe.db.get_value("Special Occassions",{"date":att_date},["shift"])
            shift_assignment = frappe.db.get_value("Shift Assignment",{"employee":employee,"start_date":att_date},["shift_type"])
            shift_start_time = frappe.db.get_value('Shift Type',{'name':shift_assignment},['custom_checkin_start_time','custom_checkin_end_time'])
            if shift_assignment and shift_start_time:
                if (datetime.min + shift_start_time[0]).time() < checkins[0].time.time() < (datetime.min + shift_start_time[1]).time():
                    shift = shift_assignment
                else:
                    if (datetime.min + shift1[0]).time() < checkins[0].time.time() < (datetime.min + shift1[1]).time():
                        shift = '1'
                    elif (datetime.min + shift2[0]).time() < checkins[0].time.time() < (datetime.min + shift2[1]).time():
                        shift = '2'
                    elif (datetime.min + shift3[0]).time() < checkins[0].time.time() < (datetime.min + shift3[1]).time():
                        shift ='3'
                    elif (datetime.min + shift4[0]).time() < checkins[0].time.time() < (datetime.min + shift4[1]).time():
                        shift ='4'
                    elif (datetime.min + shiftG[0]).time() < checkins[0].time.time() < (datetime.min + shiftG[1]).time():
                        shift ='G'
                    elif value:
                        shift = value
                    
                    else:
                        shift = ''
            else:
                if (datetime.min + shift1[0]).time() < checkins[0].time.time() < (datetime.min + shift1[1]).time():
                    shift = '1'
                elif (datetime.min + shift2[0]).time() < checkins[0].time.time() < (datetime.min + shift2[1]).time():
                    shift = '2'
                elif (datetime.min + shift3[0]).time() < checkins[0].time.time() < (datetime.min + shift3[1]).time():
                    shift ='3'
                elif (datetime.min + shift4[0]).time() < checkins[0].time.time() < (datetime.min + shift4[1]).time():
                    shift ='4'
                elif (datetime.min + shiftG[0]).time() < checkins[0].time.time() < (datetime.min + shiftG[1]).time():
                    shift ='G'
                elif value:
                    shift = value
                
                else:
                    shift = ''
        att = frappe.db.exists('Attendance',{"employee":employee,'attendance_date':att_date,'docstatus':['!=','2']})   
        checkins = frappe.db.sql("""select * from `tabEmployee Checkin` where employee = '%s' and log_type = 'IN' and date(time) = '%s' and time(time) between "05:00:00" and "22:00:00" order by time ASC"""%(employee,att_date),as_dict=True)
        if not att and checkins:
            hh = check_holiday(att_date,employee)
            if hh:
                if not employement_type =="Agency":
                    holiday_att=frappe.db.exists('Holiday Attendance',{"employee":employee,'attendance_date':att_date,'docstatus':['!=','2']}) 
                    if holiday_att:
                        shift_assignment = frappe.db.get_value("Shift Assignment",{"employee":employee,"start_date":att_date},["shift_type"])
                        att = frappe.new_doc("Holiday Attendance")
                        att.employee = employee
                        att.attendance_date = att_date
                        att.shift = shift
                        att.assigned_shift = shift_assignment
                        att.status = 'Absent'
                        att.in_time = checkins[0].time
                        att.total_working_hours = "00:00:00"
                        att.ot_hours = "00:00:00"
                        att.late_entry_time = "00:00:00"
                        att.extra_hours_total = "00:00:00"
                        att.early_out_time = "00:00:00"
                        att.working_hours = "0.0"
                        att.save(ignore_permissions=True)
                        frappe.db.commit()
                        for c in checkins:
                            frappe.db.set_value('Employee Checkin',c.name,'skip_auto_attendance','1')
                            frappe.db.set_value("Employee Checkin",c.name, "custom_holiday_attendance", att.name)
                else:
                    shift_assignment = frappe.db.get_value("Shift Assignment",{"employee":employee,"start_date":att_date},["shift_type"])
                    att = frappe.new_doc("Attendance")
                    att.employee = employee
                    att.attendance_date = att_date
                    att.shift = shift
                    att.custom_assigned_shift = shift_assignment
                    att.status = 'Absent'
                    att.in_time = checkins[0].time
                    att.custom_total_working_hours = "00:00:00"
                    att.custom_ot_hours = "00:00:00"
                    att.custom_late_entry_time = "00:00:00"
                    att.custom_extra_hours_total = "00:00:00"
                    att.custom_early_out_time = "00:00:00"
                    att.working_hours = "0.0"
                    att.save(ignore_permissions=True)
                    frappe.db.commit()
                    for c in checkins:
                        frappe.db.set_value('Employee Checkin',c.name,'skip_auto_attendance','1')
                        frappe.db.set_value("Employee Checkin",c.name, "attendance", att.name)
            else:
                shift_assignment = frappe.db.get_value("Shift Assignment",{"employee":employee,"start_date":att_date},["shift_type"])
                att = frappe.new_doc("Attendance")
                att.employee = employee
                att.attendance_date = att_date
                att.shift = shift
                att.custom_assigned_shift = shift_assignment
                att.status = 'Absent'
                att.in_time = checkins[0].time
                att.custom_total_working_hours = "00:00:00"
                att.custom_ot_hours = "00:00:00"
                att.custom_late_entry_time = "00:00:00"
                att.custom_extra_hours_total = "00:00:00"
                att.custom_early_out_time = "00:00:00"
                att.working_hours = "0.0"
                att.save(ignore_permissions=True)
                frappe.db.commit()
                for c in checkins:
                    frappe.db.set_value('Employee Checkin',c.name,'skip_auto_attendance','1')
                    frappe.db.set_value("Employee Checkin",c.name, "attendance", att.name)
        else:
            shift_assignment = frappe.db.get_value("Shift Assignment",{"employee":employee,"start_date":att_date},["shift_type"])
            att = frappe.get_doc("Attendance",att)
            if att.docstatus == 0:
                att.employee = employee
                att.attendance_date = att_date
                if  frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"shift":1}) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"shift":1}):  
                    att.shift = frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"shift":1},["corrected_shift"]) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"shift":1},["corrected_shift"])
                else:
                    att.shift = shift
                att.custom_assigned_shift = shift_assignment
                if att.custom_regularize_marked == 0:
                    att.in_time = checkins[0].time
                else:
                    if  frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"in_time":1}) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"in_time":1}):  
                        att.in_time = frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize},["corrected_in"]) or frappe.db.get_value("Regularize",{"name":att.custom_regularize},["corrected_in"])
                    else:
                        att.in_time = checkins[0].time 
                att.custom_total_working_hours = "00:00:00"
                att.working_hours = "0.0"
                att.custom_ot_hours = "00:00:00"
                att.custom_extra_hours_total = "00:00:00"
                att.save(ignore_permissions=True)
                frappe.db.commit()
                for c in checkins:
                    frappe.db.set_value('Employee Checkin',c.name,'skip_auto_attendance','1')
                    frappe.db.set_value("Employee Checkin",c.name, "attendance", att.name)
                return att 
    
    if log_type == 'OUT':
        max_out = datetime.strptime('10:30','%H:%M').time()
        in_time = frappe.db.get_value("Attendance",{"employee":employee,"attendance_date":att_date},["in_time"])
        if att_time < max_out:
            if in_time and in_time.time() < max_out and att_time > in_time.time():
                checkins = frappe.db.sql("select * from `tabEmployee Checkin` where employee = '%s' and log_type = 'OUT' and date(time) = '%s' and time(time)<'%s' order by time ASC "%(employee,att_date,max_out),as_dict=True)
                att = frappe.db.exists("Attendance",{'employee':employee,'attendance_date':att_date})
                holiday_att=frappe.db.exists("Holiday Attendance",{'employee':employee,'attendance_date':att_date})
                hh = check_holiday(att_date,employee)
                if hh:
                    if not employement_type =="Agency":
                        if holiday_att:
                            att = frappe.get_doc("Holiday Attendance",att)
                            if att.docstatus == 0:
                                if not att.shift:
                                    if len(checkins) > 0:
                                        if not att.shift:
                                            att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                                        
                                        if att.regularize_marked == 0:
                                            att.out_time = checkins[-1].time
                                        else:
                                            if frappe.db.get_value("Attendance Regularize",{"name":att.attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.regularize,"out_time":1}):
                                                att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.regularize,"out_time":1},["corrected_out"])
                                            else:
                                                att.out_time = checkins[-1].time
                                        for c in checkins:
                                            frappe.db.set_value('Employee Checkin',c.name,'skip_auto_attendance','1')
                                            frappe.db.set_value("Employee Checkin",c.name, "custom_holiday_attendance", att.name)
                                    else:
                                        if not att.shift:
                                            att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                                        if att.regularize_marked == 0:
                                            att.out_time = checkins[0].time
                                        else:
                                            if frappe.db.get_value("Attendance Regularize",{"name":att.attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.regularize,"out_time":1}):
                                                att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.regularize,"out_time":1},["corrected_out"])
                                            else:
                                                att.out_time = checkins[0].time
                                        frappe.db.set_value('Employee Checkin',checkins[0].name,'skip_auto_attendance','1')
                                        frappe.db.set_value("Employee Checkin",checkins[0].name, "custom_holiday_attendance", att.name)
                                else:
                                    if len(checkins) > 0:
                                        if att.regularize_marked == 0:
                                            att.out_time = checkins[-1].time
                                        else:
                                            if frappe.db.get_value("Attendance Regularize",{"name":att.attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.regularize,"out_time":1},["corrected_out"]):
                                                att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.regularize,"out_time":1},["corrected_out"])
                                            else:
                                                att.out_time = checkins[-1].time
                                        for c in checkins:
                                            frappe.db.set_value('Employee Checkin',c.name,'skip_auto_attendance','1')
                                            frappe.db.set_value("Employee Checkin",c.name, "custom_holiday_attendance", att.name)
                                    else:
                                        if att.regularize_marked == 0:
                                            att.out_time = checkins[-1].time
                                        else:
                                            if frappe.db.get_value("Attendance Regularize",{"name":att.attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.regularize,"out_time":1}):
                                                att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.regularize,"out_time":1},["corrected_out"])
                                            else:
                                                att.out_time = checkins[-1].time
                                        frappe.db.set_value('Employee Checkin',checkins[0].name, 'skip_auto_attendance','1')
                                        frappe.db.set_value("Employee Checkin",checkins[0].name, "custom_holiday_attendance", att.name)
                                # att.status = 'Absent'    
                                att.save(ignore_permissions=True)
                                frappe.db.commit()
                                return att
                        
                        else:
                            att = frappe.new_doc("Holiday Attendance")
                            att.employee = employee
                            att.attendance_date = yesterday
                            att.status = 'Absent'
                            att.ot_hours = "00:00:00"
                            att.extra_hours_total = "00:00:00"
                            if len(checkins) > 0:
                                att.out_time = checkins[-1].time
                                if not att.shift:
                                    att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                                for c in checkins:
                                    frappe.db.set_value('Employee Checkin',c.name,'skip_auto_attendance','1')
                                    frappe.db.set_value("Employee Checkin",c.name, "custom_holiday_attendance", att.name)
                            else:
                                att.out_time = checkins[-1].time
                                if not att.shift:
                                    att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                                frappe.db.set_value('Employee Checkin',checkins[0].name,'skip_auto_attendance','1')
                                frappe.db.set_value("Employee Checkin",checkins[0].name, "custom_holiday_attendance", att.name)
                            att.save(ignore_permissions=True)
                            frappe.db.commit()
                            return att
                    # 
                    else:
                        if att:
                            att = frappe.get_doc("Attendance",att)
                            if att.docstatus == 0:
                                if not att.shift:
                                    if len(checkins) > 0:
                                        if not att.shift:
                                            att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                                        
                                        if att.custom_regularize_marked == 0:
                                            att.out_time = checkins[-1].time
                                        else:
                                            if frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1}):
                                                att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1},["corrected_out"])
                                            else:
                                                att.out_time = checkins[-1].time
                                        for c in checkins:
                                            frappe.db.set_value('Employee Checkin',c.name,'skip_auto_attendance','1')
                                            frappe.db.set_value("Employee Checkin",c.name, "attendance", att.name)
                                    else:
                                        if not att.shift:
                                            att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                                        if att.custom_regularize_marked == 0:
                                            att.out_time = checkins[0].time
                                        else:
                                            if frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1}):
                                                att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1},["corrected_out"])
                                            else:
                                                att.out_time = checkins[0].time
                                        frappe.db.set_value('Employee Checkin',checkins[0].name,'skip_auto_attendance','1')
                                        frappe.db.set_value("Employee Checkin",checkins[0].name, "attendance", att.name)
                                else:
                                    if len(checkins) > 0:
                                        if att.custom_regularize_marked == 0:
                                            att.out_time = checkins[-1].time
                                        else:
                                            if frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1},["corrected_out"]):
                                                att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1},["corrected_out"])
                                            else:
                                                att.out_time = checkins[-1].time
                                        for c in checkins:
                                            frappe.db.set_value('Employee Checkin',c.name,'skip_auto_attendance','1')
                                            frappe.db.set_value("Employee Checkin",c.name, "attendance", att.name)
                                    else:
                                        if att.custom_regularize_marked == 0:
                                            att.out_time = checkins[-1].time
                                        else:
                                            if frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1}):
                                                att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1},["corrected_out"])
                                            else:
                                                att.out_time = checkins[-1].time
                                        frappe.db.set_value('Employee Checkin',checkins[0].name, 'skip_auto_attendance','1')
                                        frappe.db.set_value("Employee Checkin",checkins[0].name, "attendance", att.name)
                                # att.status = 'Absent'    
                                att.save(ignore_permissions=True)
                                frappe.db.commit()
                                return att
                        else:
                            att = frappe.new_doc("Attendance")
                            att.employee = employee
                            att.attendance_date = yesterday
                            att.status = 'Absent'
                            att.custom_ot_hours = "00:00:00"
                            att.custom_extra_hours_total = "00:00:00"
                            if len(checkins) > 0:
                                att.out_time = checkins[-1].time
                                if not att.shift:
                                    att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                                for c in checkins:
                                    frappe.db.set_value('Employee Checkin',c.name,'skip_auto_attendance','1')
                                    frappe.db.set_value("Employee Checkin",c.name, "attendance", att.name)
                            else:
                                att.out_time = checkins[-1].time
                                if not att.shift:
                                    att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                                frappe.db.set_value('Employee Checkin',checkins[0].name,'skip_auto_attendance','1')
                                frappe.db.set_value("Employee Checkin",checkins[0].name, "attendance", att.name)
                            att.save(ignore_permissions=True)
                            frappe.db.commit()
                            return att
                else:
                    if att:
                        att = frappe.get_doc("Attendance",att)
                        if att.docstatus == 0:
                            if not att.shift:
                                if len(checkins) > 0:
                                    if not att.shift:
                                        att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                                    
                                    if att.custom_regularize_marked == 0:
                                        att.out_time = checkins[-1].time
                                    else:
                                        if frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1}):
                                            att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1},["corrected_out"])
                                        else:
                                            att.out_time = checkins[-1].time
                                    for c in checkins:
                                        frappe.db.set_value('Employee Checkin',c.name,'skip_auto_attendance','1')
                                        frappe.db.set_value("Employee Checkin",c.name, "attendance", att.name)
                                else:
                                    if not att.shift:
                                        att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                                    if att.custom_regularize_marked == 0:
                                        att.out_time = checkins[0].time
                                    else:
                                        if frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1}):
                                            att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1},["corrected_out"])
                                        else:
                                            att.out_time = checkins[0].time
                                    frappe.db.set_value('Employee Checkin',checkins[0].name,'skip_auto_attendance','1')
                                    frappe.db.set_value("Employee Checkin",checkins[0].name, "attendance", att.name)
                            else:
                                if len(checkins) > 0:
                                    if att.custom_regularize_marked == 0:
                                        att.out_time = checkins[-1].time
                                    else:
                                        if frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1},["corrected_out"]):
                                            att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1},["corrected_out"])
                                        else:
                                            att.out_time = checkins[-1].time
                                    for c in checkins:
                                        frappe.db.set_value('Employee Checkin',c.name,'skip_auto_attendance','1')
                                        frappe.db.set_value("Employee Checkin",c.name, "attendance", att.name)
                                else:
                                    if att.custom_regularize_marked == 0:
                                        att.out_time = checkins[-1].time
                                    else:
                                        if frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1}):
                                            att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1},["corrected_out"])
                                        else:
                                            att.out_time = checkins[-1].time
                                    frappe.db.set_value('Employee Checkin',checkins[0].name, 'skip_auto_attendance','1')
                                    frappe.db.set_value("Employee Checkin",checkins[0].name, "attendance", att.name)
                            # att.status = 'Absent'    
                            att.save(ignore_permissions=True)
                            frappe.db.commit()
                            return att
                    else:
                        att = frappe.new_doc("Attendance")
                        att.employee = employee
                        att.attendance_date = yesterday
                        att.status = 'Absent'
                        att.custom_ot_hours = "00:00:00"
                        att.custom_extra_hours_total = "00:00:00"
                        if len(checkins) > 0:
                            att.out_time = checkins[-1].time
                            if not att.shift:
                                att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                            for c in checkins:
                                frappe.db.set_value('Employee Checkin',c.name,'skip_auto_attendance','1')
                                frappe.db.set_value("Employee Checkin",c.name, "attendance", att.name)
                        else:
                            att.out_time = checkins[-1].time
                            if not att.shift:
                                att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                            frappe.db.set_value('Employee Checkin',checkins[0].name,'skip_auto_attendance','1')
                            frappe.db.set_value("Employee Checkin",checkins[0].name, "attendance", att.name)
                        att.save(ignore_permissions=True)
                        frappe.db.commit()
                        return att
            else:
                yesterday = add_days(att_date,-1)
                checkins = frappe.db.sql("select * from `tabEmployee Checkin` where employee = '%s' and log_type = 'OUT' and date(time) = '%s' and time(time)<'%s' order by time ASC "%(employee,att_date,max_out),as_dict=True)
                att = frappe.db.exists("Attendance",{'employee':employee,'attendance_date':yesterday,"docstatus":("!=",2)})
                holiday_att=frappe.db.exists("Holiday Attendance",{'employee':employee,'attendance_date':att_date})
                hh = check_holiday(att_date,employee)
                if hh:
                    if not employement_type =="Agency":
                        if holiday_att:
                            att = frappe.get_doc("Holiday Attendance",att)
                            if att.docstatus == 0:
                                if not att.shift:
                                    if len(checkins) > 0:
                                        if not att.shift:
                                            att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                                        if att.regularize_marked == 0:
                                            att.out_time = checkins[-1].time
                                        else:
                                            if frappe.db.get_value("Attendance Regularize",{"name":att.attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.regularize,"out_time":1}):
                                                att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.regularize,"out_time":1},["corrected_out"])
                                            else:
                                                att.out_time = checkins[-1].time
                                        for c in checkins:
                                            frappe.db.set_value('Employee Checkin',c.name,'skip_auto_attendance','1')
                                            frappe.db.set_value("Employee Checkin",c.name, "custom_holiday_attendance", att.name)
                                    else:
                                        if not att.shift:
                                            att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                                        if att.regularize_marked == 0:
                                            att.out_time = checkins[0].time
                                        else:
                                            if frappe.db.get_value("Attendance Regularize",{"name":att.attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.regularize,"out_time":1}):
                                                att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.regularize,"out_time":1},["corrected_out"])
                                            else:
                                                att.out_time = checkins[0].time
                                        frappe.db.set_value('Employee Checkin',checkins[0].name,'skip_auto_attendance','1')
                                        frappe.db.set_value("Employee Checkin",checkins[0].name, "custom_holiday_attendance", att.name)
                                else:
                                    if len(checkins) > 0:
                                        
                                        if att.regularize_marked == 0:
                                            att.out_time = checkins[-1].time
                                        else:
                                            if frappe.db.get_value("Attendance Regularize",{"name":att.attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.regularize,"out_time":1}):
                                                att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.regularize,"out_time":1},["corrected_out"])
                                            else:
                                                att.out_time = checkins[-1].time
                                        for c in checkins:
                                            frappe.db.set_value('Employee Checkin',c.name,'skip_auto_attendance','1')
                                            frappe.db.set_value("Employee Checkin",c.name, "custom_holiday_attendance", att.name)
                                    else:
                                
                                        if att.regularize_marked == 0:
                                            att.out_time = checkins[-1].time
                                        else:
                                            if frappe.db.get_value("Attendance Regularize",{"name":att.attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.regularize,"out_time":1}):
                                                att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.regularize,"out_time":1},["corrected_out"])
                                            else:
                                                att.out_time = checkins[-1].time
                                        frappe.db.set_value('Employee Checkin',checkins[0].name, 'skip_auto_attendance','1')
                                        frappe.db.set_value("Employee Checkin",checkins[0].name, "custom_holiday_attendance", att.name)
                                # att.status = 'Absent'    
                                att.save(ignore_permissions=True)
                                frappe.db.commit()
                                return att
                        else:
                            att = frappe.new_doc("Holiday Attendance")
                            att.employee = employee
                            att.attendance_date = yesterday
                            att.status = 'Absent'
                            att.ot_hours = "00:00:00"
                            att.extra_hours_total = "00:00:00"
                            if len(checkins) > 0:
                                att.out_time = checkins[-1].time
                                if not att.shift:
                                    att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                                for c in checkins:
                                    frappe.db.set_value('Employee Checkin',c.name,'skip_auto_attendance','1')
                                    frappe.db.set_value("Employee Checkin",c.name, "custom_holiday_attendance", att.name)
                            else:
                                att.out_time = checkins[-1].time
                                if not att.shift:
                                    att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                                frappe.db.set_value('Employee Checkin',checkins[0].name,'skip_auto_attendance','1')
                                frappe.db.set_value("Employee Checkin",checkins[0].name, "custom_holiday_attendance", att.name)
                            att.save(ignore_permissions=True)
                            frappe.db.commit()
                            return att
                        
                    # 
                    else:
                        if att:
                            att = frappe.get_doc("Attendance",att)
                            if att.docstatus == 0:
                                if not att.shift:
                                    if len(checkins) > 0:
                                        if not att.shift:
                                            att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                                        if att.custom_regularize_marked == 0:
                                            att.out_time = checkins[-1].time
                                        else:
                                            if frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1}):
                                                att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1},["corrected_out"])
                                            else:
                                                att.out_time = checkins[-1].time
                                        for c in checkins:
                                            frappe.db.set_value('Employee Checkin',c.name,'skip_auto_attendance','1')
                                            frappe.db.set_value("Employee Checkin",c.name, "attendance", att.name)
                                    else:
                                        if not att.shift:
                                            att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                                        if att.custom_regularize_marked == 0:
                                            att.out_time = checkins[0].time
                                        else:
                                            if frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1}):
                                                att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1},["corrected_out"])
                                            else:
                                                att.out_time = checkins[0].time
                                        frappe.db.set_value('Employee Checkin',checkins[0].name,'skip_auto_attendance','1')
                                        frappe.db.set_value("Employee Checkin",checkins[0].name, "attendance", att.name)
                                else:
                                    if len(checkins) > 0:
                                        
                                        if att.custom_regularize_marked == 0:
                                            att.out_time = checkins[-1].time
                                        else:
                                            if frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1}):
                                                att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1},["corrected_out"])
                                            else:
                                                att.out_time = checkins[-1].time
                                        for c in checkins:
                                            frappe.db.set_value('Employee Checkin',c.name,'skip_auto_attendance','1')
                                            frappe.db.set_value("Employee Checkin",c.name, "attendance", att.name)
                                    else:
                                
                                        if att.custom_regularize_marked == 0:
                                            att.out_time = checkins[-1].time
                                        else:
                                            if frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1}):
                                                att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1},["corrected_out"])
                                            else:
                                                att.out_time = checkins[-1].time
                                        frappe.db.set_value('Employee Checkin',checkins[0].name, 'skip_auto_attendance','1')
                                        frappe.db.set_value("Employee Checkin",checkins[0].name, "attendance", att.name)
                                # att.status = 'Absent'    
                                att.save(ignore_permissions=True)
                                frappe.db.commit()
                                return att
                        else:
                            att = frappe.new_doc("Attendance")
                            att.employee = employee
                            att.attendance_date = yesterday
                            att.status = 'Absent'
                            att.custom_ot_hours = "00:00:00"
                            att.custom_extra_hours_total = "00:00:00"
                            if len(checkins) > 0:
                                att.out_time = checkins[-1].time
                                if not att.shift:
                                    att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                                for c in checkins:
                                    frappe.db.set_value('Employee Checkin',c.name,'skip_auto_attendance','1')
                                    frappe.db.set_value("Employee Checkin",c.name, "attendance", att.name)
                            else:
                                att.out_time = checkins[-1].time
                                if not att.shift:
                                    att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                                frappe.db.set_value('Employee Checkin',checkins[0].name,'skip_auto_attendance','1')
                                frappe.db.set_value("Employee Checkin",checkins[0].name, "attendance", att.name)
                            att.save(ignore_permissions=True)
                            frappe.db.commit()
                            return att	
                elif att:
                    att = frappe.get_doc("Attendance",att)
                    if att.docstatus == 0:
                        if not att.shift:
                            if len(checkins) > 0:
                                if not att.shift:
                                    att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                                if att.custom_regularize_marked == 0:
                                    att.out_time = checkins[-1].time
                                else:
                                    if frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1}):
                                        att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1},["corrected_out"])
                                    else:
                                        att.out_time = checkins[-1].time
                                for c in checkins:
                                    frappe.db.set_value('Employee Checkin',c.name,'skip_auto_attendance','1')
                                    frappe.db.set_value("Employee Checkin",c.name, "attendance", att.name)
                            else:
                                if not att.shift:
                                    att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                                if att.custom_regularize_marked == 0:
                                    att.out_time = checkins[0].time
                                else:
                                    if frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1}):
                                        att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1},["corrected_out"])
                                    else:
                                        att.out_time = checkins[0].time
                                frappe.db.set_value('Employee Checkin',checkins[0].name,'skip_auto_attendance','1')
                                frappe.db.set_value("Employee Checkin",checkins[0].name, "attendance", att.name)
                        else:
                            if len(checkins) > 0:
                                
                                if att.custom_regularize_marked == 0:
                                    att.out_time = checkins[-1].time
                                else:
                                    if frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1}):
                                        att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1},["corrected_out"])
                                    else:
                                        att.out_time = checkins[-1].time
                                for c in checkins:
                                    frappe.db.set_value('Employee Checkin',c.name,'skip_auto_attendance','1')
                                    frappe.db.set_value("Employee Checkin",c.name, "attendance", att.name)
                            else:
                        
                                if att.custom_regularize_marked == 0:
                                    att.out_time = checkins[-1].time
                                else:
                                    if frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1}):
                                        att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1},["corrected_out"])
                                    else:
                                        att.out_time = checkins[-1].time
                                frappe.db.set_value('Employee Checkin',checkins[0].name, 'skip_auto_attendance','1')
                                frappe.db.set_value("Employee Checkin",checkins[0].name, "attendance", att.name)
                        # att.status = 'Absent'    
                        att.save(ignore_permissions=True)
                        frappe.db.commit()
                        return att
        
                else:
                    att = frappe.new_doc("Attendance")
                    att.employee = employee
                    att.attendance_date = yesterday
                    att.status = 'Absent'
                    att.custom_ot_hours = "00:00:00"
                    att.custom_extra_hours_total = "00:00:00"
                    if len(checkins) > 0:
                        att.out_time = checkins[-1].time
                        if not att.shift:
                            att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                        for c in checkins:
                            frappe.db.set_value('Employee Checkin',c.name,'skip_auto_attendance','1')
                            frappe.db.set_value("Employee Checkin",c.name, "attendance", att.name)
                    else:
                        att.out_time = checkins[-1].time
                        if not att.shift:
                            att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                        frappe.db.set_value('Employee Checkin',checkins[0].name,'skip_auto_attendance','1')
                        frappe.db.set_value("Employee Checkin",checkins[0].name, "attendance", att.name)
                    att.save(ignore_permissions=True)
                    frappe.db.commit()
                    return att	
        else:
            checkins = frappe.db.sql("select * from `tabEmployee Checkin` where employee ='%s' and log_type = 'OUT' and date(time) = '%s' and time(time)>'%s' order by time ASC"%(employee,att_date,max_out),as_dict=True)
            att = frappe.db.exists("Attendance",{'employee':employee,'attendance_date':att_date,'docstatus':("!=",2)})
            holiday_att=frappe.db.exists("Holiday Attendance",{'employee':employee,'attendance_date':att_date})
            hh = check_holiday(att_date,employee)
            if hh:
                if not employement_type =="Agency":
                    if holiday_att:
                        att = frappe.get_doc("Holiday Attendance",att)
                        if att.docstatus == 0:
                            if not att.shift:
                                if len(checkins) > 0:
                                    if not att.shift:
                                        att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                                    
                                    if att.regularize_marked == 0:
                                        att.out_time = checkins[-1].time
                                    else:
                                        if frappe.db.get_value("Attendance Regularize",{"name":att.attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.regularize,"out_time":1}):
                                            att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.regularize,"out_time":1},["corrected_out"])
                                        else:
                                            att.out_time = checkins[-1].time
                                    for c in checkins:
                                        frappe.db.set_value('Employee Checkin',c.name,'skip_auto_attendance','1')
                                        frappe.db.set_value("Employee Checkin",c.name, "custom_holiday_attendance", att.name)
                                else:
                                    if not att.shift:
                                        att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                                    if att.regularize_marked == 0:
                                        att.out_time = checkins[0].time
                                    else:
                                        if frappe.db.get_value("Attendance Regularize",{"name":att.attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.regularize,"out_time":1}):
                                            att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.regularize,"out_time":1},["corrected_out"])
                                        else:
                                            att.out_time = checkins[0].time
                                    frappe.db.set_value('Employee Checkin',checkins[0].name,'skip_auto_attendance','1')
                                    frappe.db.set_value("Employee Checkin",checkins[0].name, "custom_holiday_attendance", att.name)
                            else:
                                if len(checkins) > 0:
                                    if att.regularize_marked == 0:
                                        att.out_time = checkins[-1].time
                                    else:
                                        if frappe.db.get_value("Attendance Regularize",{"name":att.attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.regularize,"out_time":1},["corrected_out"]):
                                            att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.regularize,"out_time":1},["corrected_out"])
                                        else:
                                            att.out_time = checkins[-1].time
                                    for c in checkins:
                                        frappe.db.set_value('Employee Checkin',c.name,'skip_auto_attendance','1')
                                        frappe.db.set_value("Employee Checkin",c.name, "custom_holiday_attendance", att.name)
                                else:
                                    if att.regularize_marked == 0:
                                        att.out_time = checkins[-1].time
                                    else:
                                        if frappe.db.get_value("Attendance Regularize",{"name":att.attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.regularize,"out_time":1}):
                                            att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.regularize,"out_time":1},["corrected_out"])
                                        else:
                                            att.out_time = checkins[-1].time
                                    frappe.db.set_value('Employee Checkin',checkins[0].name, 'skip_auto_attendance','1')
                                    frappe.db.set_value("Employee Checkin",checkins[0].name, "custom_holiday_attendance", att.name)
                            # att.status = 'Absent'    
                            att.save(ignore_permissions=True)
                            frappe.db.commit()
                            return att
                    else:
                        att = frappe.new_doc("Holiday Attendance")
                        att.employee = employee
                        att.attendance_date = yesterday
                        att.status = 'Absent'
                        att.ot_hours = "00:00:00"
                        att.extra_hours_total = "00:00:00"
                        if len(checkins) > 0:
                            att.out_time = checkins[-1].time
                            if not att.shift:
                                att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                            for c in checkins:
                                frappe.db.set_value('Employee Checkin',c.name,'skip_auto_attendance','1')
                                frappe.db.set_value("Employee Checkin",c.name, "custom_holiday_attendance", att.name)
                        else:
                            att.out_time = checkins[-1].time
                            if not att.shift:
                                att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                            frappe.db.set_value('Employee Checkin',checkins[0].name,'skip_auto_attendance','1')
                            frappe.db.set_value("Employee Checkin",checkins[0].name, "custom_holiday_attendance", att.name)
                        att.save(ignore_permissions=True)
                        frappe.db.commit()
                        return att
                else:
                    if att:
                        att = frappe.get_doc("Attendance",att)
                        if att.docstatus == 0:
                            
                            if not att.shift:
                                if len(checkins) > 0:
                                    if not att.shift:
                                        att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                                    if att.custom_regularize_marked == 0:
                                        att.out_time = checkins[-1].time
                                    else:
                                        if frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1}):
                                            att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1},["corrected_out"])
                                        else:
                                            att.out_time = checkins[-1].time
                                    for c in checkins:
                                        frappe.db.set_value('Employee Checkin',c.name,'skip_auto_attendance','1')
                                        frappe.db.set_value("Employee Checkin",c.name, "attendance", att.name)
                                else:
                                    if not att.shift:
                                        att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                                    if att.custom_regularize_marked == 0:
                                        att.out_time = checkins[0].time
                                    else:
                                        if frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1}):
                                            att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1},["corrected_out"])
                                        else:
                                            att.out_time = checkins[0].time
                                    frappe.db.set_value('Employee Checkin',checkins[0].name,'skip_auto_attendance','1')
                                    frappe.db.set_value("Employee Checkin",checkins[0].name, "attendance", att.name)
                            else:
                                if len(checkins) > 0:
                                    if att.custom_regularize_marked == 0:
                                        att.out_time = checkins[-1].time
                                    else:
                                        if frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1}):
                                            att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1},["corrected_out"])
                                        else:
                                            att.out_time = checkins[-1].time
                                    for c in checkins:
                                        frappe.db.set_value('Employee Checkin',c.name,'skip_auto_attendance','1')
                                        frappe.db.set_value("Employee Checkin",c.name, "attendance", att.name)
                                else:
                                    if att.custom_regularize_marked == 0:
                                        att.out_time = checkins[0].time
                                    else:
                                        if frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1}):
                                            att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1},["corrected_out"])
                                        else:
                                            att.out_time = checkins[0].time
                                    frappe.db.set_value('Employee Checkin',checkins[0].name,'skip_auto_attendance','1')
                                    frappe.db.set_value("Employee Checkin",checkins[0].name, "attendance", att.name)
                            # att.status = 'Absent'    
                            att.save(ignore_permissions=True)
                            frappe.db.commit()
                    else:
                        shift_assignment = frappe.db.get_value("Shift Assignment",{"employee":employee,"start_date":att_date},["shift_type"])
                        att = frappe.new_doc("Attendance")
                        att.employee = employee
                        att.attendance_date = att_date
                        att.shift = shift
                        att.custom_assigned_shift = shift_assignment
                        att.status = 'Absent'
                        att.custom_ot_hours = "00:00:00"
                        att.custom_extra_hours_total = "00:00:00"
                        if len(checkins) > 0:
                            if not att.shift:
                                att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                            att.out_time = checkins[-1].time
                            for c in checkins:
                                frappe.db.set_value('Employee Checkin',c.name,'skip_auto_attendance','1')
                                frappe.db.set_value("Employee Checkin",c.name, "attendance", att.name)
                        else:
                            if not att.shift:
                                att.shift = get_actual_shift(get_time(checkins[-1].time),att_date)
                            att.out_time = checkins[0].time
                            frappe.db.set_value('Employee Checkin',checkins[0].name,'skip_auto_attendance','1')
                            frappe.db.set_value("Employee Checkin",checkins[0].name, "attendance", att.name)
                        att.save(ignore_permissions=True)
                        frappe.db.commit()
            else:
                if att:
                    att = frappe.get_doc("Attendance",att)
                    if att.docstatus == 0:
                        
                        if not att.shift:
                            if len(checkins) > 0:
                                if not att.shift:
                                    att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                                if att.custom_regularize_marked == 0:
                                    att.out_time = checkins[-1].time
                                else:
                                    if frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1}):
                                        att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1},["corrected_out"])
                                    else:
                                        att.out_time = checkins[-1].time
                                for c in checkins:
                                    frappe.db.set_value('Employee Checkin',c.name,'skip_auto_attendance','1')
                                    frappe.db.set_value("Employee Checkin",c.name, "attendance", att.name)
                            else:
                                if not att.shift:
                                    att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                                if att.custom_regularize_marked == 0:
                                    att.out_time = checkins[0].time
                                else:
                                    if frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1}):
                                        att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1},["corrected_out"])
                                    else:
                                        att.out_time = checkins[0].time
                                frappe.db.set_value('Employee Checkin',checkins[0].name,'skip_auto_attendance','1')
                                frappe.db.set_value("Employee Checkin",checkins[0].name, "attendance", att.name)
                        else:
                            if len(checkins) > 0:
                                if att.custom_regularize_marked == 0:
                                    att.out_time = checkins[-1].time
                                else:
                                    if frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1}):
                                        att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1},["corrected_out"])
                                    else:
                                        att.out_time = checkins[-1].time
                                for c in checkins:
                                    frappe.db.set_value('Employee Checkin',c.name,'skip_auto_attendance','1')
                                    frappe.db.set_value("Employee Checkin",c.name, "attendance", att.name)
                            else:
                                if att.custom_regularize_marked == 0:
                                    att.out_time = checkins[0].time
                                else:
                                    if frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1}) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1}):
                                        att.out_time = frappe.db.get_value("Attendance Regularize",{"name":att.custom_attendance_regularize,"out_time":1},["corrected_out"]) or frappe.db.get_value("Regularize",{"name":att.custom_regularize,"out_time":1},["corrected_out"])
                                    else:
                                        att.out_time = checkins[0].time
                                frappe.db.set_value('Employee Checkin',checkins[0].name,'skip_auto_attendance','1')
                                frappe.db.set_value("Employee Checkin",checkins[0].name, "attendance", att.name)
                        # att.status = 'Absent'    
                        att.save(ignore_permissions=True)
                        frappe.db.commit()
                else:
                    shift_assignment = frappe.db.get_value("Shift Assignment",{"employee":employee,"start_date":att_date},["shift_type"])
                    att = frappe.new_doc("Attendance")
                    att.employee = employee
                    att.attendance_date = att_date
                    att.shift = shift
                    att.custom_assigned_shift = shift_assignment
                    att.status = 'Absent'
                    att.custom_ot_hours = "00:00:00"
                    att.custom_extra_hours_total = "00:00:00"
                    if len(checkins) > 0:
                        if not att.shift:
                            att.shift = get_actual_shift(get_time(checkins[-1].time),employee,att_date)
                        att.out_time = checkins[-1].time
                        for c in checkins:
                            frappe.db.set_value('Employee Checkin',c.name,'skip_auto_attendance','1')
                            frappe.db.set_value("Employee Checkin",c.name, "attendance", att.name)
                    else:
                        if not att.shift:
                            att.shift = get_actual_shift(get_time(checkins[-1].time),att_date)
                        att.out_time = checkins[0].time
                        frappe.db.set_value('Employee Checkin',checkins[0].name,'skip_auto_attendance','1')
                        frappe.db.set_value("Employee Checkin",checkins[0].name, "attendance", att.name)
                    att.save(ignore_permissions=True)
                    frappe.db.commit()
                
def get_actual_shift(get_shift_time,employee,att_date):
    from datetime import datetime
    from datetime import date, timedelta,time
    
    actual_shift=frappe.db.get_value('Employee',{'name':employee},['custom_shift'])
    if actual_shift=='Single':
        shift=frappe.db.get_value('Employee',{'name':employee},['default_shift'])
    
    else:
        shift1 = frappe.db.get_value('Shift Type',{'name':'1'},['custom_checkin_start_time','custom_checkin_end_time'])
        shift2 = frappe.db.get_value('Shift Type',{'name':'2'},['custom_checkin_start_time','custom_checkin_end_time'])
        shift3 = frappe.db.get_value('Shift Type',{'name':'3'},['custom_checkin_start_time','custom_checkin_end_time'])
        shift4 = frappe.db.get_value('Shift Type',{'name':'4'},['custom_checkin_start_time','custom_checkin_end_time'])
        shiftG = frappe.db.get_value('Shift Type',{'name':'G'},['custom_checkin_start_time','custom_checkin_end_time'])
        value = frappe.db.get_value("Special Occassions",{"date":att_date},["shift"])
        shift_assignment = frappe.db.get_value("Shift Assignment",{"employee":employee,"start_date":att_date},["shift_type"])
        shift_start_time = frappe.db.get_value('Shift Type',{'name':shift_assignment},['custom_checkin_start_time','custom_checkin_end_time'])
        if shift_assignment and shift_start_time[1]:
            # shift_start_time = datetime.min + shift_start_time[0] 
            if (datetime.min + shift_start_time[0]).time() < get_shift_time < (datetime.min + shift_start_time[0]).time():
                shift = shift_assignment
            else:
                if (datetime.min + shift1[0]).time() < get_shift_time < (datetime.min + shift1[0]).time():
                    shift = '1'
                elif (datetime.min + shift2[0]).time() < get_shift_time < (datetime.min + shift2[0]).time():
                    shift = '2'
                elif (datetime.min + shift3[0]).time() < get_shift_time < (datetime.min + shift3[0]).time():
                    shift ='3'
                elif (datetime.min + shift4[0]).time() < get_shift_time < (datetime.min + shift4[0]).time():
                    shift ='4'
                elif (datetime.min + shiftG[0]).time() < get_shift_time < (datetime.min + shiftG[0]).time():
                    shift ='G'
                elif value:
                    shift = '5'
                else:
                    shift = ''

        else:
            if (datetime.min + shift1[0]).time() < get_shift_time < (datetime.min + shift1[0]).time():
                shift = '1'
            elif (datetime.min + shift2[0]).time() < get_shift_time < (datetime.min + shift2[0]).time():
                shift = '2'
            elif (datetime.min + shift3[0]).time() < get_shift_time < (datetime.min + shift3[0]).time():
                shift ='3'
            elif (datetime.min + shift4[0]).time() < get_shift_time < (datetime.min + shift4[0]).time():
                shift ='4'
            elif (datetime.min + shiftG[0]).time() < get_shift_time < (datetime.min + shiftG[0]).time():
                shift ='G'
            elif value:
                shift = '5'
            else:
                shift = ''

    return shift
    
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
      
        if doj < holiday[0].holiday_date:
            if holiday[0].weekly_off == 1:
                
                status = "WW"
            else:
                status = "NH"
        else:
            status = 'Not Joined'
    return status