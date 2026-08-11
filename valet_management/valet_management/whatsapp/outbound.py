import json
import frappe
from frappe.utils import now_datetime


# valet_management/valet_management/whatsapp/outbound.py
#
# Sends "On The Way", "Vehicle Ready", and "Delivered" notifications via frappe_whatsapp.
# "Parked" no longer sends a message — retrieval flow is fully handled
# by the WhatsApp Chatbot Flow (Server Script) on the incoming side.


def on_ticket_update(doc, method):
    """
    Called by hooks.py every time a Parking Ticket is saved.
    Sends WhatsApp notification when status changes to On The Way, Vehicle Ready, or Delivered.
    """
    if not doc.has_value_changed("status"):
        return

    if not doc.customer_phone:
        return

    settings = frappe.get_single("Valet Settings")

    status = doc.status

    if status == "On The Way":
        _send(doc, "on_the_way", settings)

    elif status == "Vehicle Ready":
        _send(doc, "vehicle_ready", settings)

    elif status == "Delivered":
        _send(doc, "delivered", settings)


def _send(doc, event, settings):
    phone = doc.customer_phone

    template_map = {
        "on_the_way":    settings.msg_on_the_way or "",
        "vehicle_ready": settings.msg_vehicle_ready or "",
        "delivered":     settings.msg_delivered or "",
    }
    body = (template_map[event]
            .replace("{token}", doc.token_number or "")
            .replace("{venue}", settings.valet_location_name or "Our Venue")
            .replace("{vehicle}", doc.vehicle_number or "your vehicle")
            .replace("{pin}", doc.retrieval_pin or ""))

    if not settings.whatsapp_account:
        frappe.log_error(title="WhatsApp Send Error", message="No WhatsApp Account configured in Valet Settings.")
        return

    _send_via_app(phone, body, settings.whatsapp_account)

    if frappe.get_meta("Parking Ticket").has_field("last_whatsapp_sent"):
        frappe.db.set_value("Parking Ticket", doc.name, "last_whatsapp_sent", now_datetime())


def send_reparked_message(doc, settings):
    """
    Send the 'reparked' interactive message with a 'Get My Car' button.
    Called explicitly from repark_ticket() in api.py after the status save.
    """
    if not doc.customer_phone:
        return

    if not settings.whatsapp_account:
        frappe.log_error(title="WhatsApp Send Error", message="No WhatsApp Account configured in Valet Settings.")
        return

    body = (settings.msg_reparked or
            "We didn't see you at the pickup point, so your vehicle has been moved back to parking. "
            "Tap below when you're ready to retrieve it again.")

    _send_via_app(
        doc.customer_phone,
        body,
        settings.whatsapp_account,
        buttons=[{"id": "get_my_car", "title": "Get My Car"}],
    )


def _send_via_app(phone, body, account_name, buttons=None):
    try:
        payload = {
            "doctype": "WhatsApp Message",
            "type": "Outgoing",
            "to": _normalise(phone),
            "message_type": "Manual",
            "content_type": "interactive" if buttons else "text",
            "message": body,
            "whatsapp_account": account_name,
        }

        if buttons:
            payload["buttons"] = json.dumps(buttons)

        msg = frappe.get_doc(payload)
        msg.insert(ignore_permissions=True)
        frappe.db.commit()

    except Exception as e:
        frappe.log_error(
            title="WhatsApp Send Error",
            message=f"Phone: {phone}\nError: {e}"
        )

def _normalise(phone):
    """Ensure phone is in international format for WhatsApp (digits only, no +)."""
    phone = str(phone).strip().replace(" ", "").replace("-", "")
    if phone.startswith("+"):
        phone = phone[1:]
    elif phone.startswith("0"):
        phone = "91" + phone[1:]
    return phone


def send_plain_text(phone, body):
    settings = frappe.get_single("Valet Settings")
    if not settings.whatsapp_account:
        frappe.throw("No WhatsApp Account configured in Valet Settings.")
    _send_via_app(phone, body, settings.whatsapp_account)


@frappe.whitelist()
def send_test(phone, body):
    """
    Manual test utility — call from bench console or a custom button
    to preview what a message would look like without actually sending.
    Not wired into on_ticket_update anymore.
    """
    frappe.log_error(
        title=f"WhatsApp TEST | PLAIN | {phone}",
        message=f"TO: {phone}\n\n{body}"
    )