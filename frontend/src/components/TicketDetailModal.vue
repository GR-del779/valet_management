<template>
	<Dialog v-model="show" :options="{ size: 'lg' }">
		<template #body>
			<div v-if="ticket" class="bg-surface border border-border rounded-2xl overflow-hidden flex flex-col">
				<!-- Scrollable content -->
				<div class="p-5 max-h-[70vh] overflow-y-auto">
					<div class="text-xl font-extrabold tracking-widest mb-4 text-white">{{ ticket.token_number }}</div>

					<Section title="Customer">
						<Row label="Name" :value="ticket.customer_name" />
					</Section>

					<Section title="Vehicle">
						<Row label="Number" :value="ticket.vehicle_number" />
						<Row label="Make" :value="ticket.vehicle_make" />
						<Row label="Color" :value="ticket.vehicle_color" />
						<Row label="Spot" :value="ticket.parking_location || 'Not Assigned'" />
					</Section>

					<Section title="Timeline">
						<div class="flex flex-col">
							<div
								v-for="step in timelineSteps"
								:key="step.label"
								class="flex gap-2.5 pb-3.5 last:pb-0"
							>
								<div
									class="w-2.5 h-2.5 rounded-full mt-1 flex-shrink-0"
									:class="step.ts ? 'bg-accent shadow-[0_0_0_3px_rgba(108,99,255,0.25)]' : 'bg-border'"
								/>
								<div>
									<div class="text-sm text-gray-200">{{ step.label }}</div>
									<div v-if="step.ts" class="text-xs text-gray-400">{{ fmtDT(step.ts) }}</div>
								</div>
							</div>
						</div>
					</Section>

					<Section v-if="ticket.status === 'Awaiting Parking'" title="Add Vehicle Details">
						<FormControl label="Vehicle Number" v-model="form.vehicle_number" placeholder="e.g. TS09AB1234" />
						<FormControl class="mt-2.5" label="Parking Spot" v-model="form.parking_location" placeholder="e.g. B2-14" />
						<FormControl class="mt-2.5" label="Vehicle Color" v-model="form.vehicle_color" placeholder="e.g. Silver" />
					</Section>
				</div>

				<!-- Actions pinned to bottom of the card -->
				<div class="px-5 pb-5 pt-3 border-t border-border flex gap-2 w-full">
					<Button class="flex-1 border border-border text-gray-200 hover:bg-surface2" @click="show = false">Cancel</Button>
					<Button class="flex-1 border border-border text-gray-200 hover:bg-surface2" @click="$emit('show-qr', ticket.name)">📱 QR</Button>
					<Button
						v-if="nextAction"
						variant="solid"
						class="flex-1 !bg-accent !text-white hover:!bg-accent/90 font-semibold"
						:loading="updating"
						@click="advance"
					>
						{{ nextAction.icon }} {{ nextAction.label }}
					</Button>
				</div>
			</div>
		</template>
	</Dialog>
</template>

<script setup>
import { ref, computed, watch, h } from "vue";
import { Dialog, Button, FormControl } from "frappe-ui";
import { updateTicketStatus } from "../data/tickets";

const props = defineProps({
	modelValue: Boolean,
	ticket: Object,
});
const emit = defineEmits(["update:modelValue", "updated", "show-qr"]);

const show = computed({
	get: () => props.modelValue,
	set: (v) => emit("update:modelValue", v),
});

const updating = ref(false);
const form = ref({ vehicle_number: "", parking_location: "", vehicle_color: "" });

watch(
	() => props.ticket,
	(t) => {
		if (t) {
			form.value = {
				vehicle_number: t.vehicle_number || "",
				parking_location: t.parking_location || "",
				vehicle_color: t.vehicle_color || "",
			};
		}
	},
	{ immediate: true }
);

const ACTIONS = {
	"Awaiting Parking": { status: "Parked", label: "Mark Parked", icon: "✅" },
	"Retrieval Requested": { status: "On The Way", label: "On The Way", icon: "🚗" },
	"On The Way": { status: "Delivered", label: "Delivered", icon: "🏁" },
};
const nextAction = computed(() => (props.ticket ? ACTIONS[props.ticket.status] : null));

const timelineSteps = computed(() => {
	const t = props.ticket || {};
	return [
		{ label: "Drop-off", ts: t.drop_off_time },
		{ label: "Parked", ts: t.parked_time },
		{ label: "Retrieval Requested", ts: t.retrieval_requested_time },
		{ label: "On The Way", ts: t.on_the_way_time },
		{ label: "Delivered", ts: t.delivered_time },
	];
});

async function advance() {
	updating.value = true;
	try {
		await updateTicketStatus(props.ticket.name, nextAction.value.status, form.value);
		emit("updated");
		show.value = false;
	} finally {
		updating.value = false;
	}
}

function fmtDT(dt) {
	if (!dt) return "";
	const d = new Date(dt);
	return (
		d.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }) +
		" · " +
		d.toLocaleDateString([], { day: "numeric", month: "short" })
	);
}

// Small local components to mirror your .msec / .mrow blocks
const Section = {
	props: ["title"],
	render() {
		return h("div", { class: "bg-surface2 rounded-lg p-3 mb-3" }, [
			h("h3", { class: "text-[11px] text-gray-400 uppercase tracking-wide font-bold mb-2" }, this.title),
			this.$slots.default(),
		]);
	},
};
const Row = {
	props: ["label", "value"],
	render() {
		return h("div", { class: "flex justify-between gap-3 mb-1.5 last:mb-0" }, [
			h("span", { class: "text-[13px] text-gray-400" }, this.label),
			h("span", { class: "text-[13px] font-medium text-right text-gray-100" }, this.value || "—"),
		]);
	},
};
</script>
