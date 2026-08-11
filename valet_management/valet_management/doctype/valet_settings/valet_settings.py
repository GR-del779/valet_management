import frappe
from frappe.model.document import Document
from valet_management.valet_management.whatsapp_utils import get_whatsapp_display_number


class ValetSettings(Document):
    def validate(self):
        if self.whatsapp_account and not self.whatsapp_number:
            self.whatsapp_number = get_whatsapp_display_number(self.whatsapp_account)


@frappe.whitelist()
def fetch_number():
    """Called by the 'Refresh Number' button on the form."""
    settings = frappe.get_single("Valet Settings")
    if not settings.whatsapp_account:
        frappe.throw("Please select a WhatsApp Account first.")

    settings.whatsapp_number = get_whatsapp_display_number(settings.whatsapp_account, force_refresh=True)
    settings.save()
    frappe.msgprint(f"WhatsApp number updated: {settings.whatsapp_number}")
    return settings.whatsapp_number


def get_settings():
    return frappe.get_single("Valet Settings")