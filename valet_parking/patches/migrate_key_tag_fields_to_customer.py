import frappe


def execute():
	"""
	After the DocType schema migration adds 'customer' and 'customer_key_tag' columns,
	this patch copies existing data from the old columns (organization, organization_key_tag)
	into the new columns so no data is lost.

	Old columns are NOT dropped here — they will be cleaned up automatically by
	Frappe's model sync since they no longer exist in the JSON definition.
	"""
	# Check that both old and new columns are present before copying
	key_tag_columns = frappe.db.sql(
		"SHOW COLUMNS FROM `tabKey Tag`", as_dict=True
	)
	column_names = {row["Field"] for row in key_tag_columns}

	has_old_org = "organization" in column_names
	has_old_okt = "organization_key_tag" in column_names
	has_new_cust = "customer" in column_names
	has_new_ckt = "customer_key_tag" in column_names

	if not (has_old_org or has_old_okt):
		print("[Migrate Fields Patch] Old organization columns not present, nothing to copy.")
		return

	copied_count = 0

	if has_old_org and has_new_cust:
		frappe.db.sql("""
			UPDATE `tabKey Tag`
			SET customer = organization
			WHERE (customer IS NULL OR customer = '')
			  AND (organization IS NOT NULL AND organization != '')
		""")
		print("[Migrate Fields Patch] Copied organization -> customer.")

	if has_old_okt and has_new_ckt:
		frappe.db.sql("""
			UPDATE `tabKey Tag`
			SET customer_key_tag = organization_key_tag
			WHERE (customer_key_tag IS NULL OR customer_key_tag = '')
			  AND (organization_key_tag IS NOT NULL AND organization_key_tag != '')
		""")
		print("[Migrate Fields Patch] Copied organization_key_tag -> customer_key_tag.")

	frappe.db.commit()

	# Sanity count
	null_customer = frappe.db.sql(
		"SELECT COUNT(*) FROM `tabKey Tag` WHERE customer IS NULL OR customer = ''", as_list=True
	)[0][0]
	print(f"[Migrate Fields Patch] Key Tags with blank customer after migration: {null_customer}")
