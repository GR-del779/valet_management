import { reactive } from "vue";
import { createResource } from "frappe-ui";

export const counts = reactive({
	"Awaiting Parking": 0,
	Parked: 0,
	"Retrieval Requested": 0,
	"On The Way": 0,
});

export const countsResource = createResource({
	url: "valet_management.valet_management.api.api.get_dashboard_counts",
	auto: false,
	onSuccess(data) {
		Object.assign(counts, data);
	},
});

export const ticketsResource = createResource({
	url: "valet_management.valet_management.api.api.get_tickets",
	auto: false,
	makeParams({ status, search } = {}) {
		return { status, search };
	},
});

export const updateStatusResource = createResource({
	url: "valet_management.valet_management.api.api.update_ticket_status",
});

export function updateTicketStatus(ticketName, newStatus, extra = {}) {
	return updateStatusResource.submit({
		ticket_name: ticketName,
		new_status: newStatus,
		...extra,
	});
}

// 60-second fallback safety-net poll (kept intentionally even though socket.io
// is the primary update mechanism). This catches any events that may have been
// missed during a socket reconnect gap, and still drives the notification
// callback for new retrieval requests detected during poll ticks.
export function pollDashboard(onNewRetrieval) {
	let prevRetrieval = counts["Retrieval Requested"] || 0;
	return setInterval(async () => {
		await countsResource.fetch();
		const next = counts["Retrieval Requested"] || 0;
		if (next > prevRetrieval && onNewRetrieval) {
			onNewRetrieval(next - prevRetrieval);
		}
		prevRetrieval = next;
	}, 60000);
}


export const verifyPinResource = createResource({
	url: "valet_management.valet_management.api.api.verify_pin_and_deliver",
});

export function verifyPinAndDeliver(ticketName, enteredPin) {
	return verifyPinResource.submit({
		ticket_name: ticketName,
		entered_pin: enteredPin,
	});
}


export const reparkResource = createResource({
	url: "valet_management.valet_management.api.api.repark_ticket",
});

export function reparkTicket(ticketName) {
	return reparkResource.submit({
		ticket_name: ticketName,
	});
}
