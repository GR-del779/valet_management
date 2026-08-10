<template>
	<div class="flex gap-2 px-4 py-3">
		<div
			v-for="s in stats"
			:key="s.status"
			class="flex-1 bg-surface border border-border border-t-[3px] rounded-lg p-3 text-center cursor-pointer min-w-0"
			:style="{ borderTopColor: s.color }"
			@click="$emit('select', s.status)"
		>
			<div class="text-2xl font-extrabold leading-none" :style="{ color: s.color }">
				{{ counts[s.status] || 0 }}
			</div>
			<div class="text-[10px] text-gray-400 mt-1 font-semibold uppercase tracking-wide truncate">
				{{ s.label }}
			</div>
		</div>
	</div>
</template>

<script setup>
defineProps({ counts: { type: Object, required: true } });
defineEmits(["select"]);

const stats = [
	{ status: "Awaiting Parking", label: "Awaiting", color: "#f59e0b" },
	{ status: "Parked", label: "Parked", color: "#22c55e" },
	{ status: "Retrieval Requested", label: "Retrieval", color: "#ef4444" },
	{ status: "On The Way", label: "On The Way", color: "#3b82f6" },
	{ status: "Vehicle Ready", label: "Ready", color: "#8b5cf6" },
];
</script>
