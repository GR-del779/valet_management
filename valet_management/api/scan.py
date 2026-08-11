import secrets
from urllib.parse import quote
import frappe
from frappe.utils import add_to_date, now_datetime
from valet_management.valet_management.whatsapp_utils import get_whatsapp_number


@frappe.whitelist(allow_guest=True)
def handle_scan(tag):
	if not frappe.db.exists("Key Tag", tag):
		frappe.local.response["type"] = "redirect"
		frappe.local.response["location"] = "/scan-invalid"
		return

	key_tag = frappe.get_doc("Key Tag", tag)

	if key_tag.status != "Available":
		frappe.local.response["type"] = "redirect"
		frappe.local.response["location"] = "/scan-unavailable"
		return

	token = secrets.token_urlsafe(6)
	frappe.get_doc({
		"doctype": "Scan Token",
		"key_tag": key_tag.name,
		"token": token,
		"expires_at": add_to_date(now_datetime(), minutes=10),
		"used": 0,
	}).insert(ignore_permissions=True)
	frappe.db.commit()

	wa_number = get_whatsapp_number()
	message = quote(
		f"Hello! I'd like to use the valet parking service.\n"
		f"My vehicle number is {key_tag.name}.\n"
		f"Please help me PARK MY VEHICLE.\n"
		f"Ref: {token}"
	)
	frappe.local.response["type"] = "redirect"
	frappe.local.response["location"] = f"https://wa.me/{wa_number}?text={message}"
