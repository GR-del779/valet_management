import { reactive } from "vue";
import { createResource, frappeRequest } from "frappe-ui";

// Mirrors your original checkAuth() / doLogin() / doLogout()
export const session = reactive({
	user: null,
	isLoggedIn: false,
});

export async function checkAuth() {
	try {
		const res = await frappeRequest({
			url: "/api/method/frappe.auth.get_logged_user",
			method: "GET",
		});
		if (res && res !== "Guest") {
			session.user = res;
			session.isLoggedIn = true;
			return true;
		}
	} catch (e) {
		// not logged in
	}
	session.isLoggedIn = false;
	return false;
}

export const loginResource = createResource({
	url: "login",
	makeParams({ usr, pwd }) {
		return { usr, pwd };
	},
});

export async function doLogin(usr, pwd) {
	await loginResource.submit({ usr, pwd });
	await checkAuth();
}

export async function doLogout() {
	await frappeRequest({ url: "/api/method/logout" });
	session.user = null;
	session.isLoggedIn = false;
}
