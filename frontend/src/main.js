import "./index.css";
import { createApp } from "vue";
import router from "./router";
import App from "./App.vue";
import {
	FrappeUI,
	setConfig,
	frappeRequest,
} from "frappe-ui";

const app = createApp(App);

setConfig("resourceFetcher", frappeRequest);
app.use(FrappeUI);
app.use(router);

app.mount("#app");
