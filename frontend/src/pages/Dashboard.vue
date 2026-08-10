<template>
	<div class="flex flex-col h-screen bg-bg">
		<!-- header -->
		<header class="flex items-center justify-between px-4 py-3.5 bg-surface border-b border-border">
			<div class="text-lg font-bold text-white">Valet Attendant</div>
			<div class="flex gap-1">
				<button class="p-2 text-gray-400" @click="testSocketAndSound" title="Test socket + sound">🔔</button>
				<button class="p-2 text-gray-400" @click="searchOpen = !searchOpen">🔍</button>
				<button class="p-2 text-gray-400" @click="refresh">🔄</button>
				<button class="p-2 text-gray-400" @click="logout">🚪</button>
			</div>
		</header>

		<!-- socket/sound test result overlay -->
		<div
			v-if="testResult"
			class="fixed inset-x-4 top-20 z-50 rounded-xl p-4 shadow-xl text-xs font-mono leading-relaxed"
			style="background:#1e2030;border:1px solid #7c3aed;color:#e2e8f0"
			@click="testResult = null"
		>
			<div class="font-bold text-purple-400 mb-1">🧪 Socket + Sound Test</div>
			<pre style="white-space:pre-wrap">{{ testResult }}</pre>
			<div class="mt-2 text-gray-500 text-[10px]">tap to dismiss</div>
		</div>

		<!-- new-retrieval banner -->
		<div
			v-if="notif"
			class="px-4 py-2.5 flex items-center justify-between flex-shrink-0"
			style="background: linear-gradient(90deg,#7c3aed,#6c63ff)"
		>
			<span class="text-sm font-medium text-white">{{ notif }}</span>
			<button
				class="bg-white/20 px-3 py-1.5 rounded-lg text-xs text-white"
				@click="notif = null; curFilter = 'Retrieval Requested'; loadTickets(); stopRingtone()"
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
import socket from "../socket";

const router = useRouter();
const tabs = ["Awaiting Parking", "Parked", "Retrieval Requested", "On The Way", "Vehicle Ready", "Delivered"];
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
const testResult = ref(null);

function testSocketAndSound() {
	// ── 1. Sound ──
	let soundStatus = "❌ failed";
	try {
		playNotificationSound();
		soundStatus = "✅ played";
	} catch (e) {
		soundStatus = `❌ ${e.message}`;
	}

	// ── 2. Socket ──
	const connected = socket.connected;
	const socketId = socket.id || "(none)";
	const siteName = window.site_name || "(not set!)";
	const transport = socket.io?.engine?.transport?.name || "(unknown)";

	// ── 3. Emit a loopback test event so server echoes if listening ──
	socket.emit("valet_ticket_update", {
		action: "_test_ping",
		ticket: { status: "Retrieval Requested" },
	});

	const lines = [
		`sound:      ${soundStatus}`,
		`connected:  ${connected ? "✅ yes" : "❌ no"}`,
		`socket id:  ${socketId}`,
		`transport:  ${transport}`,
		`site_name:  ${siteName}`,
		`socket url: ${socket.io?.uri || "(unknown)"}`,
	];
	console.log("[Valet Test]\n" + lines.join("\n"));
	testResult.value = lines.join("\n");

	// Auto-dismiss after 12 s
	setTimeout(() => { testResult.value = null; }, 12000);
}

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
	"On The Way": "Vehicle Ready",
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

let currentAudioCtx = null;

function stopRingtone() {
	if (currentAudioCtx && currentAudioCtx.state !== "closed") {
		try {
			currentAudioCtx.close();
		} catch (e) {}
		currentAudioCtx = null;
	}
}

function playNotificationSound() {
	stopRingtone();
	try {
		const AudioContext = window.AudioContext || window.webkitAudioContext;
		if (!AudioContext) return;
		const ctx = new AudioContext();
		currentAudioCtx = ctx;

		// 16-second Phone Ringtone Melody Motif
		// 4-note marimba/phone ring melody: E5 (659Hz), G#5 (831Hz), B5 (988Hz), E6 (1319Hz)
		// 8 cycles * 2.0s per cycle = 16 seconds total ringing time
		const sequence = [
			{ note: 659.25, duration: 0.12, delay: 0 },
			{ note: 830.61, duration: 0.12, delay: 0.14 },
			{ note: 987.77, duration: 0.12, delay: 0.28 },
			{ note: 1318.51, duration: 0.25, delay: 0.42 },

			{ note: 659.25, duration: 0.12, delay: 0.8 },
			{ note: 830.61, duration: 0.12, delay: 0.94 },
			{ note: 987.77, duration: 0.12, delay: 1.08 },
			{ note: 1318.51, duration: 0.35, delay: 1.22 },
		];

		const cycleDuration = 2.0;
		const totalCycles = 8; // 8 * 2.0s = 16 seconds

		for (let cycle = 0; cycle < totalCycles; cycle++) {
			const cycleStart = ctx.currentTime + cycle * cycleDuration;

			sequence.forEach((item) => {
				const startTime = cycleStart + item.delay;
				const stopTime = startTime + item.duration;

				// Primary tone (sine wave)
				const osc = ctx.createOscillator();
				const gain = ctx.createGain();
				osc.type = "sine";
				osc.frequency.setValueAtTime(item.note, startTime);

				gain.gain.setValueAtTime(0, startTime);
				gain.gain.linearRampToValueAtTime(0.25, startTime + 0.02);
				gain.gain.exponentialRampToValueAtTime(0.001, stopTime);

				osc.connect(gain);
				gain.connect(ctx.destination);

				osc.start(startTime);
				osc.stop(stopTime);

				// Secondary harmonic (triangle wave for ringtone resonance)
				const oscHarmonic = ctx.createOscillator();
				const gainHarmonic = ctx.createGain();
				oscHarmonic.type = "triangle";
				oscHarmonic.frequency.setValueAtTime(item.note * 2, startTime);

				gainHarmonic.gain.setValueAtTime(0, startTime);
				gainHarmonic.gain.linearRampToValueAtTime(0.08, startTime + 0.02);
				gainHarmonic.gain.exponentialRampToValueAtTime(0.001, stopTime);

				oscHarmonic.connect(gainHarmonic);
				gainHarmonic.connect(ctx.destination);

				oscHarmonic.start(startTime);
				oscHarmonic.stop(stopTime);
			});
		}
	} catch (e) {
		console.warn("AudioContext failed to start or play sound:", e);
	}
}

function onTicketUpdate(payload) {
	// Socket.IO primary update: any ticket creation or status change triggers a
	// full data refresh so the Dashboard stays current without polling.
	countsResource.fetch();
	loadTickets();

	// If the incoming event signals a new "Retrieval Requested" status change,
	// surface the notification banner and play the chime immediately — without
	// waiting for the next poll tick.
	if (
		payload &&
		payload.action === "status_change" &&
		payload.ticket &&
		payload.ticket.status === "Retrieval Requested"
	) {
		notif.value = "🔔 1 new retrieval request!";
		playNotificationSound();
	}
}

onMounted(() => {
	refresh();

	// Primary: real-time updates via Socket.IO
	socket.on("valet_ticket_update", onTicketUpdate);

	// Fallback: 60-second safety-net poll in case socket events are missed
	// during a reconnect gap. Do NOT remove this even if the socket works.
	pollTimer = pollDashboard((newCount) => {
		notif.value = `🔔 ${newCount} new retrieval request!`;
		playNotificationSound();
		loadTickets();
	});
});
onUnmounted(() => {
	clearInterval(pollTimer);
	socket.off("valet_ticket_update", onTicketUpdate);
	stopRingtone();
});

</script>
