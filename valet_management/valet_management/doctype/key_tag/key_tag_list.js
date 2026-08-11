frappe.listview_settings["Key Tag"] = {
	onload: function (listview) {
		listview.page.add_inner_button(__("Bulk Key Creation"), () => {
			let d = new frappe.ui.Dialog({
				title: __("Bulk Key Creation"),
				fields: [
					{
						fieldname: "number_of_key_tags",
						label: __("Number of Key Tags"),
						fieldtype: "Int",
						reqd: 1
					},
					{
						fieldname: "key_tag_series",
						label: __("Key Tag Series"),
						fieldtype: "Data",
						reqd: 1,
						description: __("Prefix used to generate tag numbers, e.g. 'KNK' will generate KNK-001, KNK-002, etc.")
					},
					{
						fieldname: "customer",
						label: __("Customer"),
						fieldtype: "Link",
						options: "Customer",
						description: __("Customer these key tags belong to.")
					}
				],
				primary_action_label: __("Create Key Tags"),
				primary_action(values) {
					frappe.call({
						method: "valet_management.valet_management.api.api.create_bulk_key_tags",
						args: {
							number_of_key_tags: values.number_of_key_tags,
							key_tag_series: values.key_tag_series,
							customer: values.customer
						},
						freeze: true,
						freeze_message: __("Creating Key Tags..."),
						callback: (r) => {
							d.hide();
							if (r.message) {
								let created = r.message.created || [];
								let skipped = r.message.skipped || [];
								let msg = `Created: ${created.join(", ")}`;
								if (skipped.length > 0) {
									msg += `<br>Skipped: ${skipped.join(", ")}`;
								}
								frappe.msgprint({
									title: __("Key Tags Created"),
									message: msg,
									indicator: "green"
								});
								listview.refresh();
							}
						}
					});
				}
			});
			d.show();
		});
	}
};
