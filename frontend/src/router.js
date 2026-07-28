import { createRouter, createWebHistory } from "vue-router";
import { session, checkAuth } from "./data/session";

const routes = [
	{
		path: "/valet/login",
		name: "Login",
		component: () => import("./pages/Login.vue"),
	},
	{
		path: "/valet",
		name: "Dashboard",
		component: () => import("./pages/Dashboard.vue"),
		meta: { requiresAuth: true },
	},
];

const router = createRouter({
	history: createWebHistory("/"),
	routes,
});

let authChecked = false;

router.beforeEach(async (to) => {
	if (!authChecked) {
		await checkAuth();
		authChecked = true;
	}
	if (to.meta.requiresAuth && !session.isLoggedIn) {
		return { name: "Login" };
	}
	if (to.name === "Login" && session.isLoggedIn) {
		return { name: "Dashboard" };
	}
});

export default router;
