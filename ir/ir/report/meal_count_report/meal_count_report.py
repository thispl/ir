# # # Copyright (c) 2024, TEAMPROO and contributors
# # # For license information, please see license.txt

import frappe
from frappe import _
from datetime import datetime, timedelta

def execute(filters=None):
    columns = get_columns()
    data = get_data(filters)
    return columns, data

def get_columns():
    return [
        _("Date") + ":Date:140",
        _("Breakfast") + ":Int:100",
        _("Lunch") + ":Int:100",
        _("Dinner") + ":Int:100",
        _("Supper") + ":Int:100",
    ]

def get_data(filters):
    data = []

    from_date = datetime.strptime(filters.from_date, "%Y-%m-%d").date()
    to_date = datetime.strptime(filters.to_date, "%Y-%m-%d").date()
    total_days = (to_date - from_date).days + 1

   
    if filters.get("agency_employees"):
        employee_filter = "AND e.employment_type = 'Agency'"
    else:
        employee_filter = "AND (e.employment_type != 'Agency' OR e.employment_type IS NULL)"

    for day_index in range(total_days):
        day = from_date + timedelta(days=day_index)

      
        query = f"""
            SELECT
                fi.item,
                SUM(CASE WHEN fi.status = 1 THEN 1 ELSE 0 END) AS count
            FROM `tabCanteen Coupons` cc
            LEFT JOIN `tabFood Items` fi ON fi.parent = cc.name
            LEFT JOIN `tabEmployee` e ON cc.employee = e.name
            WHERE DATE(cc.date) = %s
            {employee_filter}
            GROUP BY fi.item
        """
        result = frappe.db.sql(query, (day,), as_dict=1)

        
        meal_counts = {
            "Breakfast": 0,
            "Lunch": 0,
            "Dinner": 0,
            "Supper": 0
        }

        for r in result:
            if r.item in meal_counts:
                meal_counts[r.item] = r.count or 0

       
        data.append([
            day,
            meal_counts["Breakfast"],
            meal_counts["Lunch"],
            meal_counts["Dinner"],
            meal_counts["Supper"]
        ])

    return data

# import frappe
# from frappe import _
# import datetime
# from datetime import date, datetime, timedelta


# def execute(filters=None):
#     columns, data = [] ,[]
#     columns = get_columns(filters)
#     data = get_data(filters)
#     return columns, data

# def get_columns(filters):
#     column = [_('Date') + ":Date:140",]

#     items = frappe.db.sql(""" select name,serial_no from `tabFood Menu` order by serial_no asc""",as_dict =1)
    
#     for i in items:
#         column.extend([_(i.name) + ":Data:140",])

#     return column

# def get_data(filters):
#     if filters.agency_employees==1:
#         data = []
#         total=0
#         frm = datetime.strptime(filters.from_date, '%Y-%m-%d').date()
#         to = datetime.strptime(filters.to_date, '%Y-%m-%d').date()
        
#         delta = to - frm
            
#         items = frappe.db.sql(""" select name,serial_no from `tabFood Menu` order by serial_no asc""",as_dict =1)
        
#         for i in range(delta.days + 1):
#             day = frm + timedelta(days=i)
#             d = frappe.db.sql(f"""SELECT SUM(fi.status) AS count, fi.item 
# 						FROM 
# 							`tabCanteen Coupons` cc
# 						LEFT JOIN 
# 							`tabFood Items` fi 
# 						ON 
# 							cc.name = fi.parent
# 						LEFT JOIN 
# 							`tabEmployee` e 
# 						ON 
# 							cc.employee = e.name
# 						WHERE  
# 							cc.date = '{day}' 
# 							AND e.employment_type = 'Agency'
# 						GROUP BY  
# 							fi.item 
# 						""", as_dict=1)
            
#             row = [day]
#             status = []
#             for s in items:
#                 count1 = 0
#                 for j in d:
#                     if s.name == j.item:
#                         count1 = j.count
#                 status.append(count1)
            
#             row.extend(status)
        
#             data.append(row)
#         return data 
#     else:
#         data = []
#         total=0
#         frm = datetime.strptime(filters.from_date, '%Y-%m-%d').date()
#         to = datetime.strptime(filters.to_date, '%Y-%m-%d').date()
        
#         delta = to - frm
            
#         items = frappe.db.sql(""" select name,serial_no from `tabFood Menu` order by serial_no asc""",as_dict =1)
        
#         for i in range(delta.days + 1):
#             day = frm + timedelta(days=i)
#             c = frappe.db.sql(""" select  sum(`tabFood Items`.status) as count,`tabFood Items`.item from `tabCanteen Coupons` 
#                 left join `tabFood Items` on `tabCanteen Coupons`.name = `tabFood Items`.parent
#                 where  `tabCanteen Coupons`.date = '%s'  group by  `tabFood Items`.item """ %(day), as_dict =1)
            
#             # d = frappe.db.sql(""" select  sum(`tabFood Items`.status) as count,`tabFood Items`.item from `tabVisitor Pass` 
#             #     left join `tabFood Items` on `tabVisitor Pass`.name = `tabFood Items`.parent
#             #     where  `tabVisitor Pass`.posting_date = '%s'  group by  `tabFood Items`.item """ %(day), as_dict =1)
            
#             row = [day]
#             status = []
#             for s in items:
#                 count = 0
#                 count1=0
#                 count2=0
#                 for i in c:
#                     if s.name == i.item:
#                         count1 = i.count
#                 # for j in d:
#                 #     if s.name == j.item:
#                 #         count2 = j.count
#                 total=count1+count2
#                 status.append(total)
            
#             row.extend(status)
        
#             data.append(row)
#         return data 

# def get_dates_between(start_date, end_date):
  
#   dates = []
#   current_date = start_date
#   while current_date <= end_date:
#    dates.append(current_date)
#   current_date += datetime.timedelta(days=1)

#   return dates

# @frappe.whitelist()
# def test():
#    
#     non_agency_employees = frappe.get_all(
#         "Employee",
#         filters={"employment_type": ["!=", "Agency"]},
#         fields=["name"]
#     )

#    
#     non_agency_employee_names = [emp.name for emp in non_agency_employees]

#     
#     coupons = frappe.get_all(
#         "Canteen Coupons",
#         filters={
#             "date": "2025-06-26",
#             "employee": ["in", non_agency_employee_names]
#         },
#         fields=["name"]
#     )

#     
#     count = len(coupons)

#   
#     frappe.msgprint(f"Non-agency employee food count: {count}")
#     return count

    
