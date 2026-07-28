<template>
	<Dialog v-model="show" :options="{ size: 'sm' }">
		<template #body>
			<div class="bg-surface border border-border rounded-2xl overflow-hidden flex flex-col">
				<div class="p-6 text-center" v-if="data">
					<div class="text-lg font-bold tracking-widest mb-4 text-white">{{ data.token }}</div>
					<img :src="`data:image/png;base64,${data.qr_base64}`" class="mx-auto rounded-lg" />
					<div class="text-xs text-gray-400 mt-3 break-all">{{ data.deeplink }}</div>
					<Button class="mt-4 w-full border border-border text-gray-200 hover:bg-surface2" @click="show = false">Close</Button>
				</div>
				<div v-else class="p-6 text-center text-gray-400">Loading QR…</div>
			</div>
		</template>
	</Dialog>
</template>

<script setup>
import { ref, computed, watch } from "vue";
import { Dialog, Button, frappeRequest } from "frappe-ui";

const props = defineProps({ modelValue: Boolean, ticketName: String });
const emit = defineEmits(["update:modelValue"]);

const show = computed({
	get: () => props.modelValue,
	set: (v) => emit("update:modelValue", v),
});

const data = ref(null);

watch(
	() => props.ticketName,
	async (name) => {
		if (!name) return;
		data.value = null;
		data.value = await frappeRequest({
			url: "/api/method/valet_parking.valet_parking.qr_code.get_qr_for_ticket",
			params: { ticket_name: name },
		});
	}
);
</script>
