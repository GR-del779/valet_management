import re
import frappe
from frappe.model.naming import make_autoname


def execute():
	"""
	Revert any Key Tag records named in {organization}-{organization_key_tag} or non-KT format
	back to clean KT-XXX names via frappe.rename_doc().
	Log every renamed record (old name -> new name) to console.
	"""
	key_tag_columns = {
		row["Field"]
		for row in frappe.db.sql("SHOW COLUMNS FROM `tabKey Tag`", as_dict=True)
	}
	# Use 'customer' if available (new schema), fall back to 'organization' (old schema)
	org_field = "customer" if "customer" in key_tag_columns else "organization"

	key_tags = frappe.get_all(
		"Key Tag",
		fields=["name", org_field, "customer_key_tag", "organization_key_tag", "tag_number"],
	)

	renamed_logs = []

	for kt in key_tags:
		old_name = kt.name
		org = kt.get(org_field) or ""

		# Detect if old_name starts with organization name or matches {org}-{key_tag} pattern
		is_org_prefixed = bool(
			(org and old_name.startswith(f"{org}-"))
			or (org and old_name.startswith(org))
		)

		if not is_org_prefixed:
			continue

		# Try to determine clean KT-XXX name
		target_name = None

		# 1. Check if customer_key_tag or organization_key_tag or tag_number has KT- format
		for candidate in [kt.get("customer_key_tag"), kt.get("organization_key_tag"), kt.tag_number]:
			if candidate and candidate.startswith("KT-"):
				target_name = candidate
				break

		# 2. Extract number from old_name if available
		if not target_name:
			numbers = re.findall(r"\d+", old_name)
			if numbers:
				num_str = numbers[-1]
				target_name = f"KT-{int(num_str):03d}"

		# 3. Generate autoname if target_name is unavailable or already taken
		if not target_name or frappe.db.exists("Key Tag", target_name):
			target_name = make_autoname("KT-.####")
			while frappe.db.exists("Key Tag", target_name):
				target_name = make_autoname("KT-.####")

		frappe.rename_doc("Key Tag", old_name, target_name, force=True)
		frappe.db.set_value("Key Tag", target_name, "tag_number", target_name, update_modified=False)

		log_entry = f"[Key Tag Rename Patch] Renamed: '{old_name}' -> '{target_name}'"
		renamed_logs.append(log_entry)
		print(log_entry)

	if not renamed_logs:
		print("[Key Tag Rename Patch] No records required renaming.")
