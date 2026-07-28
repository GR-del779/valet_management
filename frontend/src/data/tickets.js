import { reactive } from "vue";
import { createResource } from "frappe-ui";

export const counts = reactive({
	"Awaiting Parking": 0,
	Parked: 0,
	"Retrieval Requested": 0,
	"On The Way": 0,
});

export const countsResource = createResource({
	url: "valet_parking.valet_parking.api.api.get_dashboard_counts",
	auto: false,
	onSuccess(data) {
		Object.assign(counts, data);
	},
});

export const ticketsResource = createResource({
	url: "valet_parking.valet_parking.api.api.get_tickets",
	auto: false,
	makeParams({ status, search } = {}) {
		return { status, search };
	},
});

export const updateStatusResource = createResource({
	url: "valet_parking.valet_parking.api.api.update_ticket_status",
});

export function updateTicketStatus(ticketName, newStatus, extra = {}) {
	return updateStatusResource.submit({
		ticket_name: ticketName,
		new_status: newStatus,
		...extra,
	});
}

// Replaces your startPoll() setInterval — call once from Dashboard.vue's onMounted
export function pollDashboard(onNewRetrieval) {
	const prevRetrieval = counts["Retrieval Requested"] || 0;
	return setInterval(async () => {
		await countsResource.fetch();
		const next = counts["Retrieval Requested"] || 0;
		if (next > prevRetrieval && onNewRetrieval) {
			onNewRetrieval(next - prevRetrieval);
		}
	}, 15000);
}
