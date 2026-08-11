import base64
import frappe
from frappe.model.document import Document
from valet_management.valet_management.qr_code import _build_deeplink, _generate_qr_image


def validate_customer_key_tag_uniqueness(doc, method=None):
	"""Enforce uniqueness on (customer + customer_key_tag) pair."""
	if not doc.customer:
		frappe.throw("Customer is required.")
	if not doc.customer_key_tag:
		frappe.throw("Customer Key Tag is required.")

	filters = {
		"customer": doc.customer,
		"customer_key_tag": doc.customer_key_tag,
	}
	if not doc.is_new():
		filters["name"] = ["!=", doc.name]

	existing = frappe.db.exists("Key Tag", filters)
	if existing:
		frappe.throw(
			f"Key Tag '{doc.customer_key_tag}' already exists for customer '{doc.customer}'."
		)


class KeyTag(Document):

	def validate(self):
		"""Prevent marking a tag In Use if it's already In Use and validate customer key tag uniqueness."""
		if not self.tag_number and self.name:
			self.tag_number = self.name

		if self.has_value_changed("status") and self.status == "In Use":
			if self.get_db_value("status") == "In Use":
				frappe.throw(f"Key Tag {self.tag_number or self.name} is already in use.")

		validate_customer_key_tag_uniqueness(self)

	def after_insert(self):
		"""Automatically generate and attach QR code on creation."""
		if not self.tag_number and self.name:
			self.db_set("tag_number", self.name)
		self.generate_qr_code()

	def generate_qr_code(self):
		"""Helper to build deep link and attach QR code PNG file."""
		if self.qr_image:
			return

		deeplink = _build_deeplink(self.name)
		img_bytes = _generate_qr_image(deeplink)

		# Save as a Frappe File attachment
		filename = f"qr_{self.name}.png"
		file_doc = frappe.get_doc({
			"doctype": "File",
			"file_name": filename,
			"content": base64.b64encode(img_bytes).decode("utf-8"),
			"decode": True,
			"is_private": 0,
		})
		file_doc.insert(ignore_permissions=True)

		# Store URLs directly on the document (in memory and in database)
		self.qr_image = file_doc.file_url
		self.qr_deeplink = deeplink
		self.db_set({
			"qr_image": file_doc.file_url,
			"qr_deeplink": deeplink,
		})

	def mark_in_use(self, ticket_name):
		"""Assign this key tag to a parking ticket."""
		if self.status == "In Use":
			frappe.throw(
				f"Key Tag {self.tag_number or self.name} is already in use"
				f" (Ticket: {self.current_ticket})."
			)
		self.status = "In Use"
		self.current_ticket = ticket_name
		self.save(ignore_permissions=True)

	def release(self):
		"""Release this key tag back to the available pool."""
		self.status = "Available"
		self.current_ticket = None
		self.save(ignore_permissions=True)
