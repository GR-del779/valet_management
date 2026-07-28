<template>
	<div class="flex flex-col h-screen bg-bg">
		<!-- header -->
		<header class="flex items-center justify-between px-4 py-3.5 bg-surface border-b border-border">
			<div class="text-lg font-bold text-white">Valet Attendant</div>
			<div class="flex gap-1">
				<button class="p-2 text-gray-400" @click="searchOpen = !searchOpen">🔍</button>
				<button class="p-2 text-gray-400" @click="refresh">🔄</button>
				<button class="p-2 text-gray-400" @click="logout">🚪</button>
			</div>
		</header>

		<!-- new-retrieval banner -->
		<div
			v-if="notif"
			class="px-4 py-2.5 flex items-center justify-between flex-shrink-0"
			style="background: linear-gradient(90deg,#7c3aed,#6c63ff)"
		>
			<span class="text-sm font-medium text-white">{{ notif }}</span>
			<button
				class="bg-white/20 px-3 py-1.5 rounded-lg text-xs text-white"
				@click="notif = null; curFilter = 'Retrieval Requested'; loadTickets()"
			>
				View
			</button>
		</div>

		<div v-if="searchOpen" class="px-4 py-2 bg-surface border-b border-border">
			<input
				v-model="search"
				placeholder="Search token, phone, vehicle…"
				class="w-full bg-surface2 border border-border rounded-lg px-3.5 py-2.5 outline-none text-white"
				@input="debouncedLoad"
			/>
		</div>

		<StatsBar :counts="counts" @select="setTab" />

		<!-- tabs -->
		<div class="flex overflow-x-auto gap-1 px-3 bg-bg border-b border-border">
			<button
				v-for="tab in tabs"
				:key="tab"
				class="flex-shrink-0 px-3.5 py-2.5 text-[13px] font-semibold border-b-2"
				:class="curFilter === tab ? 'text-accent border-accent' : 'text-gray-400 border-transparent'"
				@click="setTab(tab)"
			>
				{{ tab }}
			</button>
		</div>

		<!-- ticket list -->
		<div class="flex-1 overflow-y-auto px-3.5 py-2.5 flex flex-col gap-2">
			<div v-if="ticketsResource.loading" class="flex flex-col items-center justify-center py-16 gap-3 text-gray-400">
				<div class="w-8 h-8 border-[3px] border-border border-t-accent rounded-full animate-spin" />
			</div>
			<div v-else-if="!tickets.length" class="flex flex-col items-center justify-center py-16 gap-2 text-gray-400 text-sm">
				No tickets here
			</div>
			<TicketCard
				v-for="t in tickets"
				:key="t.name"
				:ticket="t"
				@open="openTicket"
				@advance="quickAdvance"
			/>
		</div>

		<TicketDetailModal
			v-model="modalOpen"
			:ticket="activeTicket"
			@updated="refresh"
			@show-qr="openQR"
		/>
		<QRModal v-model="qrOpen" :ticket-name="qrTicketName" />
	</div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from "vue";
import { useRouter } from "vue-router";
import StatsBar from "../components/StatsBar.vue";
import TicketCard from "../components/TicketCard.vue";
import TicketDetailModal from "../components/TicketDetailModal.vue";
import QRModal from "../components/QRModal.vue";
import { doLogout } from "../data/session";
import { counts, countsResource, ticketsResource, updateTicketStatus, pollDashboard } from "../data/tickets";

const router = useRouter();
const tabs = ["Awaiting Parking", "Parked", "Retrieval Requested", "On The Way", "Delivered"];
const curFilter = ref("Awaiting Parking");
const search = ref("");
const searchOpen = ref(false);
const notif = ref(null);
const modalOpen = ref(false);
const activeTicket = ref(null);
const qrOpen = ref(false);
const qrTicketName = ref(null);
let pollTimer = null;
let searchTimer = null;

const tickets = computed(() => ticketsResource.data || []);

function loadTickets() {
	ticketsResource.fetch({ status: curFilter.value, search: search.value });
}
function setTab(status) {
	curFilter.value = status;
	loadTickets();
}
function refresh() {
	countsResource.fetch();
	loadTickets();
}
function debouncedLoad() {
	clearTimeout(searchTimer);
	searchTimer = setTimeout(loadTickets, 350);
}
function openTicket(t) {
	activeTicket.value = t;
	modalOpen.value = true;
}
function openQR(name) {
	qrTicketName.value = name;
	qrOpen.value = true;
}
const ACTIONS = {
	"Awaiting Parking": "Parked",
	"Retrieval Requested": "On The Way",
	"On The Way": "Delivered",
};
async function quickAdvance(t) {
	const next = ACTIONS[t.status];
	if (!next) return;
	await updateTicketStatus(t.name, next);
	refresh();
}
async function logout() {
	await doLogout();
	router.push({ name: "Login" });
}

onMounted(() => {
	refresh();
	pollTimer = pollDashboard((newCount) => {
		notif.value = `🔔 ${newCount} new retrieval request!`;
		loadTickets();
	});
});
onUnmounted(() => clearInterval(pollTimer));
</script>
