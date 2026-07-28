<template>
	<div class="flex items-center justify-center h-screen p-6 bg-bg">
		<div class="w-full max-w-sm bg-surface border border-border rounded-2xl p-8">
			<div class="text-5xl text-center mb-3">🚗</div>
			<h1 class="text-2xl font-bold text-center text-white">Valet Attendant</h1>
			<p class="text-center text-sm text-gray-400 mt-1 mb-7">Sign in to continue</p>

			<div class="mb-3">
				<input
					v-model="usr"
					type="text"
					placeholder="Username or email"
					class="w-full bg-surface2 border border-border rounded-lg px-4 py-3 outline-none focus:border-accent text-white"
				/>
			</div>
			<div class="mb-3">
				<input
					v-model="pwd"
					type="password"
					placeholder="Password"
					@keydown.enter="login"
					class="w-full bg-surface2 border border-border rounded-lg px-4 py-3 outline-none focus:border-accent text-white"
				/>
			</div>

			<div v-if="error" class="text-red-400 text-sm text-center mt-2 mb-2 p-2 bg-red-500/10 rounded-lg">
				{{ error }}
			</div>

			<Button variant="solid" class="w-full mt-2 login-submit-btn" :loading="loading" @click="login">
				Sign In
			</Button>
		</div>
	</div>
</template>

<style scoped>
input:-webkit-autofill,
input:-webkit-autofill:hover,
input:-webkit-autofill:focus {
	-webkit-text-fill-color: #f1f5f9;
	-webkit-box-shadow: 0 0 0px 1000px #242736 inset;
	transition: background-color 5000s ease-in-out 0s;
}
</style>

<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import { Button } from "frappe-ui";
import { doLogin } from "../data/session";

const usr = ref("");
const pwd = ref("");
const error = ref("");
const loading = ref(false);
const router = useRouter();

async function login() {
	error.value = "";
	loading.value = true;
	try {
		await doLogin(usr.value, pwd.value);
		router.push({ name: "Dashboard" });
	} catch (e) {
		error.value = e.messages?.[0] || "Invalid credentials";
	} finally {
		loading.value = false;
	}
}
</script>
