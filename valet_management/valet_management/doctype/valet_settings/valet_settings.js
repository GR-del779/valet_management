frappe.ui.form.on("Valet Settings", {
    whatsapp_account: function (frm) {
        if (frm.doc.whatsapp_account) {
            frm.set_value("whatsapp_number", "");  // force revalidate() to refetch on save
        }
    },
    fetch_number: function (frm) {
        frappe.call({
            method: "valet_management.valet_management.doctype.valet_settings.valet_settings.fetch_number",
            callback: function (r) {
                frm.reload_doc();
            }
        });
    }
});