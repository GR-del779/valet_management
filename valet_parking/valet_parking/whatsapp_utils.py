import re
import frappe
import requests


def get_whatsapp_display_number(account_name, force_refresh=False):
    """
    Fetch the WhatsApp Business display number from Meta's Graph API,
    using the given WhatsApp Account's phone_id + token.
    account_name is required — no fallback to a default account.
    Returns digits-only number (no leading +). Cached 24h per account.
    """
    if not account_name:
        frappe.throw("No WhatsApp Account specified. Please select one in Valet Settings.")

    cache_key = f"valet_parking:whatsapp_display_number:{account_name}"
    if not force_refresh:
        cached = frappe.cache().get_value(cache_key)
        if cached:
            return cached

    account = frappe.get_doc("WhatsApp Account", account_name)
    token = account.get_password("token")
    base_url = (account.url or "https://graph.facebook.com").rstrip("/")
    version = account.version or "v20.0"

    endpoint = f"{base_url}/{version}/{account.phone_id}"
    try:
        response = requests.get(
            endpoint,
            params={"fields": "display_phone_number"},
            headers={"Authorization": f"Bearer {token}"},
            timeout=10,
        )
        response.raise_for_status()
    except requests.HTTPError:
        if response.status_code == 401:
            frappe.throw(
                "WhatsApp Account token is invalid or expired. "
                "Regenerate it in Meta Developer Console and update the WhatsApp Account record."
            )
        frappe.throw(f"Failed to fetch WhatsApp number from Meta API: {response.text}")

    raw_number = response.json().get("display_phone_number", "")
    number = re.sub(r"\D", "", raw_number)

    if not number:
        frappe.throw("Could not resolve WhatsApp display number from Meta API response.")

    frappe.cache().set_value(cache_key, number, expires_in_sec=86400)
    return number