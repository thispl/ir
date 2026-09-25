// Copyright (c) 2024, TEAMPROO and contributors
// For license information, please see license.txt

frappe.ui.form.on('Attendance Settings', {
	refresh:function(frm){
		frm.disable_save()
	},
	process_checkins(frm){
		if (frm.doc.employee){
		
			frappe.call({
				"method": "ir.mark_attendance.get_urc_to_ec",
				"args":{
					"from_date" : frm.doc.from_date,
					"to_date": frm.doc.to_date,
					"employee": frm.doc.employee 
				},
				freeze: true,
				freeze_message: 'Processing UnRegistered Employee Checkin to Employee Checkin....',
				callback(r){
					
					if(r.message == "ok"){
						frappe.msgprint("Checkins are created Successfully")
					}
				}
			})
		}
		else{
			
			frappe.call({
				"method": "ir.mark_attendance.enqueue_get_urc_to_ec_without_employee",
				"args":{
					"from_date" : frm.doc.from_date,
					"to_date": frm.doc.to_date 
				},
				freeze: true,
				freeze_message: 'Processing UnRegistered Employee Checkin to Employee Checkin....',
				callback(r){
					if(r.message == "ok"){
						frappe.msgprint("Checkins are created Successfully")
					}
				}
			})
		}
	},
	// process_attendance(frm){
		
	// 	if (frm.doc.employee){
			
	// 		frappe.call({
	// 			"method": "ir.mark_attendance.enqueue_update_att_with_employee",
	// 			"args":{
	// 				"from_date" : frm.doc.from_date,
	// 				"to_date": frm.doc.to_date,
	// 				"employee": frm.doc.employee 
	// 			},
	// 			freeze: true,
	// 			freeze_message: 'Processing Attendance....',
	// 			callback(r){
				
	// 				if(r.message == "OK"){
	// 					frappe.msgprint("Attendance are created Successfully")
	// 				}
	// 			}
	// 		})
	// 	}
	// 	else if(frm.doc.department && ! frm.doc.employee){
	// 		frappe.call({
	// 			"method": "ir.mark_attendance.enqueue_update_att_with_department",
	// 			"args":{
	// 				"from_date" : frm.doc.from_date,
	// 				"to_date": frm.doc.to_date,
	// 				"department": frm.doc.department
	// 			},
	// 			freeze: true,
	// 			freeze_message: 'Processing Attendance....',
	// 			callback(r){
				
	// 				if(r.message == "OK"){
	// 					frappe.msgprint("Attendance are created Successfully")
	// 				}
	// 			}
	// 		})
	// 	}
	// 	else if(frm.doc.department && frm.doc.employee){
	// 		frappe.call({
	// 			"method": "ir.mark_attendance.enqueue_update_att_with_department_employee",
	// 			"args":{
	// 				"from_date" : frm.doc.from_date,
	// 				"to_date": frm.doc.to_date,
	// 				"department": frm.doc.department,
	// 				"name":frm.doc.employee
	// 			},
	// 			freeze: true,
	// 			freeze_message: 'Processing Attendance....',
	// 			callback(r){
					
	// 				if(r.message == "Ok"){
	// 					frappe.msgprint("Attendance are created Successfully")
	// 				}
	// 			}
	// 		})
	// 	}
	// 	else{
			
	// 		frappe.call({
	// 			"method": "ir.mark_attendance.enqueue_update_att_without_employee",
	// 			"args":{
	// 				"from_date" : frm.doc.from_date,
	// 				"to_date": frm.doc.to_date 
	// 			},
	// 			freeze: true,
	// 			freeze_message: 'Processing Attendance....',
	// 			callback(r){
					
	// 				if(r.message == "ok"){
	// 					frappe.msgprint("Attendance are created Successfully")
	// 				}
	// 			}
	// 		})
	// 	}
	// }

	process_attendance(frm) {

    let processing_dialog = new frappe.ui.Dialog({
        title: "Processing Attendance",
        fields: [
            {
                fieldname: "message",
                fieldtype: "HTML",
                options: `
                    <div style="text-align:center; padding:25px;">
                        <i class="fa fa-spinner fa-spin fa-2x"></i>

                        <h4 style="margin-top:15px;">
                            Processing Attendance....
                        </h4>

                        <p style="color:#888;">
                            Please wait...
                        </p>
                    </div>
                `
            }
        ]
    });

    processing_dialog.show();

    let start_time = Date.now();

    let method = "";
    let args = {
        from_date: frm.doc.from_date,
        to_date: frm.doc.to_date
    };

    if (frm.doc.employee && frm.doc.department) {

        method = "ir.mark_attendance.enqueue_update_att_with_department_employee";

        args.department = frm.doc.department;
        args.name = frm.doc.employee;

    } 
    else if (frm.doc.employee) {

        method = "ir.mark_attendance.enqueue_update_att_with_employee";

        args.employee = frm.doc.employee;

    } 
    else if (frm.doc.department) {

        method = "ir.mark_attendance.enqueue_update_att_with_department";

        args.department = frm.doc.department;

    } 
    else {

        method = "ir.mark_attendance.enqueue_update_att_without_employee";
    }


    frappe.call({
        method: method,
        args: args

    }).then(function(r) {

        // How much time has already passed
        let elapsed_time = Date.now() - start_time;

        // Minimum 1 minute
        let remaining_time = Math.max(60000 - elapsed_time, 0);

        setTimeout(function() {

            processing_dialog.hide();

            frappe.msgprint({
                title: "Success",
                message: "Attendance are created Successfully",
                indicator: "green"
            });

        }, remaining_time);

    }).catch(function(error) {

        let elapsed_time = Date.now() - start_time;
        let remaining_time = Math.max(60000 - elapsed_time, 0);

        setTimeout(function() {

            processing_dialog.hide();

            frappe.msgprint({
                title: "Error",
                message: "Unable to process attendance.",
                indicator: "red"
            });

        }, remaining_time);

    });
}
});

