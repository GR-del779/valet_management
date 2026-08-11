import random
import string
import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime


class ParkingTicket(Document):

	def before_insert(self):
		"""Runs before a new ticket is saved to DB for the first time."""
		if self.key_tag:
			tag = frappe.get_doc("Key Tag", self.key_tag)
			self.token_number = tag.tag_number
			tag.mark_in_use(self.name or "")
		elif not self.token_number:
			self.token_number = self._generate_token()

		if not self.drop_off_time:
			self.drop_off_time = now_datetime()

		if not self.status:
			self.status = "Awaiting Parking"

		if not self.retrieval_pin:
			self.retrieval_pin = self._generate_pin()

	def after_insert(self):
		"""After ticket creation, update the linked Key Tag's current_ticket reference."""
		if self.key_tag:
			frappe.db.set_value("Key Tag", self.key_tag, "current_ticket", self.name)

		# Broadcast real-time creation event to all connected PWA clients
		frappe.publish_realtime(
			event="valet_ticket_update",
			message={"action": "created", "ticket": self.as_dict()},
			after_commit=True,
		)

	def before_save(self):
		"""Runs every time the document is saved."""
		if self.has_value_changed("status"):
			self._set_status_timestamp()

			if self.status == "Delivered" and self.key_tag:
				tag = frappe.get_doc("Key Tag", self.key_tag)
				tag.release()

	def on_update(self):
		"""Broadcast real-time status-change event after every save that changes status."""
		if self.has_value_changed("status"):
			frappe.publish_realtime(
				event="valet_ticket_update",
				message={"action": "status_change", "ticket": self.as_dict()},
				after_commit=True,
			)

	def _generate_token(self):
		"""Generate a short token like VP-A3K7."""
		chars = string.ascii_uppercase + string.digits
		suffix = "".join(random.choices(chars, k=4))
		return f"VP-{suffix}"

	def _generate_pin(self):
		"""Generate a 4-digit numeric PIN, fixed for the life of this ticket."""
		return "".join(random.choices(string.digits, k=4))

	def _set_status_timestamp(self):
		"""Record the exact time each status was reached."""
		ts = now_datetime()
		mapping = {
			"Parked": "parked_time",
			"Retrieval Requested": "retrieval_requested_time",
			"On The Way": "on_the_way_time",
			"Vehicle Ready": "vehicle_ready_time",
			"Delivered": "delivered_time",
		}
		field = mapping.get(self.status)
		if field:
			self.set(field, ts)