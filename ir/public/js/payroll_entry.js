frappe.ui.form.on('Payroll Entry', {
    refresh: function (frm) {
        frm.remove_custom_button(__('Calculate Arrear Salary'));
        frm.remove_custom_button(__('Create OT Arrear'));

        const is_agency = Boolean(frm.doc.custom_agency_name || frm.doc.custom_agency_employee);

        if (!frm.is_new() && frm.doc.docstatus === 0 && !is_agency && frm.doc.employees && frm.doc.employees.length > 0) {
            frm.add_custom_button(__('Calculate Arrear Salary'), function () {
                frappe.call({
                    method: 'ir.payroll_custom.calculate_arrear_salary_for_payroll_entry',
                    args: {
                        payroll_entry_name: frm.doc.name
                    },
                    freeze: true,
                    freeze_message: __('Calculating Arrear Salary for employees...'),
                    callback: function (r) {
                        if (!r.exc) {
                            frm.reload_doc();
                        }
                    }
                });
            });

            frm.add_custom_button(__('Create OT Arrear'), function () {
                frappe.call({
                    method: 'ir.payroll_custom.create_ot_arrear_for_payroll_entry',
                    args: {
                        payroll_entry_name: frm.doc.name
                    },
                    freeze: true,
                    freeze_message: __('Calculating OT Arrear for employees...'),
                    callback: function (r) {
                        if (!r.exc) {
                            frm.reload_doc();
                        }
                    }
                });
            });
        }
    },
    custom_agency_name: function (frm) {
        frm.trigger('refresh');
    },
    custom_agency_employee: function (frm) {
        frm.trigger('refresh');
    }
});
