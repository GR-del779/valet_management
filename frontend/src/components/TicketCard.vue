<template>
	<div
		class="bg-surface border rounded-2xl p-3.5 flex flex-col gap-2 cursor-pointer relative"
		:class="ticket.status === 'Retrieval Requested' ? 'border-red-500/50' : 'border-border'"
		@click="$emit('open', ticket)"
	>
		<div class="flex justify-between items-center">
			<span class="text-[17px] font-extrabold tracking-wide text-white">{{ ticket.token_number }}</span>
			<span class="text-xs text-gray-400">{{ relTime(ticket.creation) }}</span>
		</div>

		<span
			class="inline-flex items-center gap-1 self-start px-2.5 py-1 rounded-full text-[11px] font-bold uppercase tracking-wide"
			:class="badgeClass"
		>
			{{ DOTS[ticket.status] }} {{ ticket.status }}
		</span>

		<div class="flex flex-wrap gap-1.5">
			<span v-if="ticket.vehicle_number" class="px-2.5 py-0.5 bg-surface2 rounded-full text-xs text-gray-200">
				{{ ticket.vehicle_number }}
			</span>
			<span v-if="ticket.parking_location" class="px-2.5 py-0.5 bg-surface2 rounded-full text-xs text-gray-400">
				📍 {{ ticket.parking_location }}
			</span>
		</div>

		<div v-if="nextAction" class="flex justify-end gap-2" @click.stop>
			<button
				class="px-4 py-2 rounded-lg text-sm font-semibold border"
				:class="actionBtnClass"
				@click="$emit('advance', ticket)"
			>
				{{ nextAction.icon }} {{ nextAction.label }}
			</button>
		</div>
	</div>
</template>

<script setup>
import { computed } from "vue";

const props = defineProps({ ticket: { type: Object, required: true } });
defineEmits(["open", "advance"]);

const BADGE_CLASS = {
	"Awaiting Parking": "bg-yellow-500/15 text-yellow-500",
	Parked: "bg-green-500/15 text-green-500",
	"Retrieval Requested": "bg-red-500/15 text-red-500 animate-pulse",
	"On The Way": "bg-blue-500/15 text-blue-500",
	"Vehicle Ready": "bg-purple-500/15 text-purple-400",
	Delivered: "bg-gray-500/15 text-gray-400",
};
const DOTS = {
	"Awaiting Parking": "🟡",
	Parked: "🟢",
	"Retrieval Requested": "🔴",
	"On The Way": "🔵",
	"Vehicle Ready": "🟣",
	Delivered: "⚪",
};
const ACTIONS = {
	"Awaiting Parking": { status: "Parked", label: "Mark Parked", icon: "✅" },
	"Retrieval Requested": { status: "On The Way", label: "On The Way", icon: "🚗" },
	"On The Way": { status: "Vehicle Ready", label: "Vehicle Ready", icon: "🔔" },
};

const badgeClass = computed(() => BADGE_CLASS[props.ticket.status] || "");
const nextAction = computed(() => ACTIONS[props.ticket.status] || null);
const actionBtnClass = computed(() => "text-accent border-accent/30 bg-accent/10");

function relTime(dt) {
	if (!dt) return "";
	const d = (Date.now() - new Date(dt).getTime()) / 1000;
	if (d < 60) return "just now";
	if (d < 3600) return `${Math.floor(d / 60)}m ago`;
	if (d < 86400) return `${Math.floor(d / 3600)}h ago`;
	return `${Math.floor(d / 86400)}d ago`;
}
</script>
