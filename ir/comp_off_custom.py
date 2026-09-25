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
def comp_req():
    todays= datetime.strptime(nowdate(), '%Y-%m-%d').date()
    comp=frappe.db.get_all("Compensatory Off Request",{"docstatus":1},['from_date','employee'])
    for i in comp:
        diff = date_diff(todays,i.from_date)
        if diff ==60:
            leave_app= frappe.db.sql("select * from `tabLeave Application` where employee = '%s' and from_date between '%s' and '%s' and workflow_state != 'Rejected' and docstatus!=2 "%(i.employee,i.from_date,todays),as_dict=True)
            if not leave_app:
                leaves=frappe.db.get_all("Leave Ledger Entry",{"leave_type":'Compensatory Off','employee':i.employee},['creation','name'])
                for j in leaves:
                    diff = date_diff(todays,j.creation)
                    if diff<=60:
                        frappe.db.set_value("Leave Ledger Entry",j.name,'is_expired',1)   