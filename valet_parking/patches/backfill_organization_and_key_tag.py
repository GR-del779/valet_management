import frappe


def execute():
	"""
	1. Create Organization record for existing client ('Default Organization') if it doesn't exist.
	2. Backfill organization + organization_key_tag on all existing Key Tag records.
	3. Also backfill new customer + customer_key_tag columns where present.
	   organization_key_tag / customer_key_tag default = existing tag_number value unless told otherwise.
	"""
	org_name = "Default Organization"

	if not frappe.db.exists("Organization", org_name):
		org = frappe.get_doc({
			"doctype": "Organization",
			"organization_name": org_name,
			"is_active": 1,
		})
		org.insert(ignore_permissions=True)

	key_tag_columns = {
		row["Field"]
		for row in frappe.db.sql("SHOW COLUMNS FROM `tabKey Tag`", as_dict=True)
	}

	key_tags = frappe.get_all(
		"Key Tag",
		fields=["name", "tag_number", "organization", "organization_key_tag"],
	)

	for kt in key_tags:
		updates = {}

		# Backfill old columns
		if "organization" in key_tag_columns and not kt.get("organization"):
			updates["organization"] = org_name
		if "organization_key_tag" in key_tag_columns and not kt.get("organization_key_tag"):
			updates["organization_key_tag"] = kt.get("tag_number") or kt.get("name")

		# Backfill new columns if they exist
		if "customer" in key_tag_columns:
			current_customer = frappe.db.get_value("Key Tag", kt.name, "customer")
			if not current_customer:
				# Try to find matching Customer, fall back to org_name
				customer_target = frappe.db.exists("Customer", org_name) and org_name
				if not customer_target:
					customer_target = frappe.db.get_value(
						"Customer", {"customer_name": org_name}, "name"
					) or org_name
				updates["customer"] = customer_target

		if "customer_key_tag" in key_tag_columns:
			current_ckt = frappe.db.get_value("Key Tag", kt.name, "customer_key_tag")
			if not current_ckt:
				updates["customer_key_tag"] = kt.get("tag_number") or kt.get("name")

		if updates:
			frappe.db.set_value("Key Tag", kt.name, updates, update_modified=False)
