import frappe
from frappe.utils import now_datetime


def on_parking_ticket_crm_sync(doc, method=None):
	"""Create or update an ERPNext Lead when a parking ticket gets a customer phone."""
	if not _lead_installed():
		return

	if doc.get("crm_lead"):
		return

	if not doc.get("customer_phone"):
		return

	if method == "on_update" and not doc.has_value_changed("customer_phone"):
		return

	try:
		lead_name = sync_ticket_to_lead(doc)
		if lead_name:
			frappe.db.set_value(
				"Parking Ticket",
				doc.name,
				"crm_lead",
				lead_name,
				update_modified=False,
			)
	except Exception:
		frappe.log_error(
			title="Valet CRM Sync Error",
			message=frappe.get_traceback(),
		)


def sync_ticket_to_lead(ticket):
	"""Find or create an ERPNext Lead for the ticket's phone and increment visit count."""
	phone = ticket.customer_phone
	formatted_phone = _format_phone(phone)
	existing = _find_lead_by_phone(phone)

	if existing:
		return _increment_visit(existing, ticket, formatted_phone)

	return _create_lead(ticket, formatted_phone)


def _lead_installed():
	return frappe.db.exists("DocType", "Lead")


def _format_phone(phone):
	"""Normalize phone to E.164 format."""
	phone = str(phone or "").strip().replace(" ", "").replace("-", "").replace("(", "").replace(")", "")
	if not phone:
		return phone
	if not phone.startswith("+"):
		if phone.startswith("0"):
			phone = "+91" + phone[1:]
		elif len(phone) == 10 and phone.isdigit():
			phone = "+91" + phone
		else:
			phone = "+" + phone.lstrip("+")
	return phone


def _clean_phone(phone):
	"""Strip all non-digit characters for comparison."""
	return "".join(c for c in str(phone or "") if c.isdigit())


def _find_lead_by_phone(phone):
	"""Find an existing Lead by mobile_no or phone, matching on trailing 10 digits."""
	cleaned = _clean_phone(phone)
	if not cleaned:
		return None

	suffix = cleaned[-10:] if len(cleaned) >= 10 else cleaned

	rows = frappe.db.get_all(
		"Lead",
		or_filters={
			"mobile_no": ["like", f"%{suffix}%"],
			"phone": ["like", f"%{suffix}%"],
		},
		fields=["name", "mobile_no", "phone", "lead_name", "valet_visit_count", "first_valet_visit"],
		order_by="modified desc",
		limit=15,
	)

	for row in rows:
		if _clean_phone(row.get("mobile_no")).endswith(suffix) or _clean_phone(row.get("phone")).endswith(suffix):
			return row

	return None


def _lead_name_str(ticket):
	"""Return the full name to use for lead_name."""
	return (ticket.customer_name or "Valet Customer").strip()


def _valet_source():
	if frappe.db.exists("Lead Source", "Valet Parking"):
		return "Valet Parking"
	return None


def _create_lead(ticket, formatted_phone):
	now = now_datetime()
	full_name = _lead_name_str(ticket)
	parts = full_name.split(" ", 1)
	first_name = parts[0]
	last_name = parts[1] if len(parts) > 1 else ""

	lead = frappe.get_doc({
		"doctype": "Lead",
		"lead_name": full_name,
		"first_name": first_name,
		"last_name": last_name,
		"mobile_no": formatted_phone,
		"source": _valet_source(),
		"status": "Lead",
		"valet_visit_count": 1,
		"first_valet_visit": now,
		"last_valet_visit": now,
	})
	lead.insert(ignore_permissions=True)
	return lead.name


def _increment_visit(existing, ticket, formatted_phone):
	now = now_datetime()
	visit_count = (existing.valet_visit_count or 0) + 1

	updates = {
		"valet_visit_count": visit_count,
		"last_valet_visit": now,
	}

	if formatted_phone:
		updates["mobile_no"] = formatted_phone

	if not existing.get("first_valet_visit"):
		updates["first_valet_visit"] = now

	# Update lead_name only if it's still a placeholder
	if ticket.customer_name:
		lead = frappe.db.get_value("Lead", existing.name, ["lead_name", "first_name"], as_dict=True)
		if lead and lead.get("lead_name") in ("Valet Customer", "", None):
			full_name = _lead_name_str(ticket)
			parts = full_name.split(" ", 1)
			updates["lead_name"] = full_name
			updates["first_name"] = parts[0]
			updates["last_name"] = parts[1] if len(parts) > 1 else ""

	frappe.db.set_value("Lead", existing.name, updates, update_modified=True)
	return existing.name
