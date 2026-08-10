import frappe


def execute():
	"""
	1. For every existing Organization record, find or create a matching Customer record with the same name.
	2. Update every Key Tag's 'customer' field (new) and 'organization' field (old, for backward compat
	   until the next column-drop migration) to point to the corresponding Customer record.
	3. Flag remaining Organization records in console output for manual cleanup later.
	"""
	if not frappe.db.exists("DocType", "Organization"):
		print("[Retarget Patch] Organization DocType not present, skipping.")
		return

	orgs = frappe.get_all("Organization", fields=["name", "organization_name"])
	mapping = {}

	for org in orgs:
		org_name = org.organization_name or org.name
		customer_name = org_name

		# Find existing Customer or create one
		existing_customer = frappe.db.get_value(
			"Customer",
			{"customer_name": customer_name},
			"name"
		) or (frappe.db.exists("Customer", customer_name) and customer_name)

		if not existing_customer:
			cust = frappe.get_doc({
				"doctype": "Customer",
				"customer_name": customer_name,
				"customer_type": "Company",
			})
			cust.insert(ignore_permissions=True)
			customer_doc_name = cust.name
		else:
			customer_doc_name = existing_customer

		mapping[org.name] = customer_doc_name
		print(f"[Organization -> Customer Mapping] Organization '{org.name}' -> Customer '{customer_doc_name}'")

	# Default fallback if any Key Tag has a blank or unmapped organization
	default_customer = mapping.get("Default Organization") or "Default Organization"
	if not frappe.db.exists("Customer", default_customer):
		cust = frappe.get_doc({
			"doctype": "Customer",
			"customer_name": default_customer,
			"customer_type": "Company",
		})
		cust.insert(ignore_permissions=True)
		default_customer = cust.name

	# Determine which column to read from (prefer new 'customer', fall back to 'organization')
	key_tag_columns = {
		row["Field"]
		for row in frappe.db.sql("SHOW COLUMNS FROM `tabKey Tag`", as_dict=True)
	}
	read_field = "customer" if "customer" in key_tag_columns else "organization"

	key_tags = frappe.get_all("Key Tag", fields=["name", read_field])
	updated_count = 0

	for kt in key_tags:
		current_org = kt.get(read_field) or kt.get("organization") or kt.get("customer")
		target_customer = mapping.get(current_org) or current_org or default_customer

		if not frappe.db.exists("Customer", target_customer):
			target_customer = default_customer

		updates = {}
		if "customer" in key_tag_columns and kt.get("customer") != target_customer:
			updates["customer"] = target_customer
		if "organization" in key_tag_columns and kt.get("organization") != target_customer:
			updates["organization"] = target_customer

		if updates:
			frappe.db.set_value("Key Tag", kt.name, updates, update_modified=False)
			updated_count += 1

	frappe.db.commit()
	print(f"[Retarget Patch] Retargeted {updated_count} Key Tag records to Customer links.")

	# Flag remaining Organization records for future manual cleanup
	remaining_orgs = [o.name for o in orgs]
	if remaining_orgs:
		print(f"[Organization Cleanup Notice] Legacy Organization records retained for manual cleanup: {remaining_orgs}")
