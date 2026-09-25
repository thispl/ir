// Copyright (c) 2025, TEAMPROO and contributors
// For license information, please see license.txt

frappe.ui.form.on("Agency Report Dashboard", {
	download(frm) {
        if (frm.doc.select == "Employee Wise Salary Register") {
			if (frm.doc.agency != "KUMAR CONSULTANT" && frm.doc.agency != "RAVI CONSULTANT"){
				// console.log("Inside1")
			
				var path = "ir.ir.doctype.agency_report_dashboard.updated_salary_register.download"
				// var path = "ir.ir.doctype.agency_report_dashboard.salary_register.download"
				var args = 'from_date=%(from_date)s&to_date=%(to_date)s&agency=%(agency)s'
			}
			else{
				// console.log("Inside2")
				var path = "ir.ir.doctype.agency_report_dashboard.consultant_salary_register.download"
				// var path = "ir.ir.doctype.agency_report_dashboard.salary_register.download"
				var args = 'from_date=%(from_date)s&to_date=%(to_date)s&agency=%(agency)s'
			}
		}
		if(frm.doc.select == 'Department Wise Salary Register'){
			if (frm.doc.agency=="ANBU ASSOCIATES" || frm.doc.agency=="ANBU ASSOCIATES1"|| frm.doc.agency=="SS ENTERPRISES" || frm.doc.agency=="RPS ENTERPRISES"){
				var path = "ir.ir.doctype.agency_report_dashboard.agency_report.download"
				var args = 'from_date=%(from_date)s&to_date=%(to_date)s&agency=%(agency)s'
			}
			else{
				frappe.msgprint("This report is not avaiable for this Agency")
			}
		}
		if(frm.doc.select == 'Without ESI & PF - ANBU AGENCY'){
			var path = "ir.ir.doctype.agency_report_dashboard.without_esi_pf.download"
			var args = 'from_date=%(from_date)s&to_date=%(to_date)s'
			
		}
		if(frm.doc.select == "Month of Wage - Sri Lax Enterprises"){
			var path="ir.ir.doctype.agency_report_dashboard.month_of_wage.download"
			var args='from_date=%(from_date)s&to_date=%(to_date)s'
		}
		if(frm.doc.select == "Month of Wage - LOGSKIM"){
			var path="ir.ir.doctype.agency_report_dashboard.month_of_wage_logskim.download"
			var args='from_date=%(from_date)s&to_date=%(to_date)s'
		}
        if (path) {
			
			window.location.href = repl(frappe.request.url +
				'?cmd=%(cmd)s&%(args)s', {
				cmd: path,
				args: args,
				
				from_date : frm.doc.from_date,
				to_date : frm.doc.to_date,	
				agency: frm.doc.agency
			});
		}
	},
	select(frm){
		if(frm.doc.select=="Month of Wage - Sri Lax Enterprises"){
			frm.set_value("agency","SRILAX ENTERPRISES");
			frm.refresh_field("agency");
			frm.save()
		}
		else if(frm.doc.select=="Month of Wage - LOGSKIM"){
			frm.set_value("agency","LOGSKIM SOLUTIONS PRIVATE LIMITED");
			frm.refresh_field("agency");
			frm.save()
		}
	}
});
