import re
import frappe


@frappe.whitelist()
def get_dashboard_counts():
	"""Return ticket counts per status for the PWA dashboard."""
	statuses = ["Awaiting Parking", "Parked", "Retrieval Requested", "On The Way", "Vehicle Ready"]
	counts = {s: 0 for s in statuses}

	rows = frappe.db.sql(
		"""
		SELECT status, COUNT(name) AS cnt
		FROM `tabParking Ticket`
		WHERE status IN %(statuses)s
		GROUP BY status
		""",
		{"statuses": statuses},
		as_dict=True,
	)
	for r in rows:
		counts[r.status] = r.cnt
	return counts


@frappe.whitelist()
def get_tickets(status=None, search=None, limit=50):
	"""
	Return list of active or filtered tickets.
	status = filter by status (optional)
	search = search token, phone, vehicle number (optional)
	limit  = max records to return
	"""
	filters = {}
	if status:
		filters["status"] = status
	else:
		filters["status"] = ["not in", ["Delivered"]]

	fields = [
		"name",
		"key_tag",
		"token_number",
		"status",
		"customer_phone",
		"customer_name",
		"vehicle_number",
		"vehicle_make",
		"vehicle_color",
		"parking_location",
		"drop_off_time",
		"parked_time",
		"retrieval_requested_time",
		"on_the_way_time",
		"vehicle_ready_time",
		"assigned_attendant",
	]

	if search:
		search = search.strip().upper()
		return frappe.db.get_all(
			"Parking Ticket",
			filters=filters,
			or_filters={
				"token_number": ["like", f"%{search}%"],
				"customer_phone": ["like", f"%{search}%"],
				"vehicle_number": ["like", f"%{search}%"],
			},
			fields=fields,
			limit=int(limit),
			order_by="creation desc",
		)

	return frappe.db.get_all(
		"Parking Ticket",
		filters=filters,
		fields=fields,
		limit=int(limit),
		order_by="creation desc",
	)


@frappe.whitelist()
def get_ticket(ticket_name):
	"""Return full details of a single ticket."""
	return frappe.get_doc("Parking Ticket", ticket_name).as_dict()


@frappe.whitelist(methods=["POST"])
def update_ticket_status(
	ticket_name,
	new_status,
	parking_location=None,
	vehicle_number=None,
	vehicle_make=None,
	vehicle_color=None,
	notes=None,
):
	"""
	Update ticket status from the PWA.
	Validates that the transition is allowed before saving.
	"""
	allowed_transitions = {
		"Awaiting Parking": "Parked",
		"Parked": "Retrieval Requested",
		"Retrieval Requested": "On The Way",
		"On The Way": "Vehicle Ready",
	}

	ticket = frappe.get_doc("Parking Ticket", ticket_name)

	expected = allowed_transitions.get(ticket.status)
	if new_status != expected:
		frappe.throw(f"Cannot change status from '{ticket.status}' to '{new_status}'")

	ticket.status = new_status
	if parking_location:
		ticket.parking_location = parking_location
	if vehicle_number:
		ticket.vehicle_number = vehicle_number
	if vehicle_make:
		ticket.vehicle_make = vehicle_make
	if vehicle_color:
		ticket.vehicle_color = vehicle_color
	if notes:
		ticket.notes = notes

	if not ticket.assigned_attendant:
		ticket.assigned_attendant = frappe.session.user

	ticket.save(ignore_permissions=True)

	return {"success": True, "status": ticket.status}


@frappe.whitelist()
def create_bulk_key_tags(number_of_key_tags, key_tag_series, customer=None):
	"""
	Whitelisted method to generate key tags in bulk.
	1. Finds the current highest numeric suffix already used for key_tag_series among existing Key Tag records.
	2. Creates number_of_key_tags new Key Tag documents named "{series}-{next_number:03d}".
	3. Wraps creation in try/except; collects created vs skipped tags.
	4. Returns summary dict: {created: [...], skipped: [...]}.
	"""
	series = (key_tag_series or "").strip().upper()
	try:
		count = int(number_of_key_tags or 0)
	except (ValueError, TypeError):
		count = 0

	if not series:
		frappe.throw("Key Tag Series is required.")
	if count <= 0:
		frappe.throw("Number of Key Tags must be greater than 0.")
	if not frappe.db.exists("Customer", customer):
		frappe.throw(f"Customer '{customer}' not found.")

	existing_tags = frappe.get_all(
		"Key Tag",
		filters={"tag_number": ["like", f"{series}-%"]},
		pluck="tag_number",
	)

	max_suffix = 0
	pattern = re.compile(rf"^{re.escape(series)}-(\d+)$", re.IGNORECASE)

	for tag in existing_tags:
		if not tag:
			continue
		match = pattern.match(tag.strip())
		if match:
			suffix_num = int(match.group(1))
			if suffix_num > max_suffix:
				max_suffix = suffix_num

	created = []
	skipped = []

	start_num = max_suffix + 1
	end_num = max_suffix + count
	target_tag_numbers = [f"{series}-{num:03d}" for num in range(start_num, end_num + 1)]
	existing_in_target = set(
		frappe.db.get_all("Key Tag", filters={"tag_number": ["in", target_tag_numbers]}, pluck="tag_number")
	)

	for tag_number in target_tag_numbers:
		if tag_number in existing_in_target:
			skipped.append(tag_number)
			continue

		try:
			key_tag_doc = frappe.get_doc({
				"doctype": "Key Tag",
				"tag_number": tag_number,
				"customer": customer,
				"customer_key_tag": tag_number,
				"status": "Available",
				"current_ticket": None,
			})
			key_tag_doc.insert(ignore_permissions=True)
			created.append(tag_number)
		except Exception as e:
			frappe.log_error(
				f"Failed to create Key Tag {tag_number}: {str(e)}",
				"Bulk Key Tag Creation Error",
			)
			skipped.append(tag_number)

	return {
		"created": created,
		"skipped": skipped,
	}



@frappe.whitelist(methods=["POST"])
def verify_pin_and_deliver(ticket_name, entered_pin):
	"""
	Verify the 4-digit retrieval PIN and, if correct, mark the ticket as Delivered.
	On mismatch, throws an error — unlimited retries allowed, PIN is never revealed.
	"""
	ticket = frappe.get_doc("Parking Ticket", ticket_name)

	if str(entered_pin).strip() != str(ticket.retrieval_pin or "").strip():
		frappe.throw("Incorrect PIN. Please try again.")

	ticket.status = "Delivered"
	ticket.save(ignore_permissions=True)

	return {"success": True, "status": ticket.status}


@frappe.whitelist(methods=["POST"])
def repark_ticket(ticket_name):
	"""
	Move a 'Vehicle Ready' ticket back to 'Parked' and send the reparked WhatsApp message.
	"""
	from valet_management.valet_management.whatsapp.outbound import send_reparked_message

	ticket = frappe.get_doc("Parking Ticket", ticket_name)
	ticket.status = "Parked"
	ticket.save(ignore_permissions=True)

	settings = frappe.get_single("Valet Settings")
	send_reparked_message(ticket, settings)

	return {"success": True, "status": ticket.status}
