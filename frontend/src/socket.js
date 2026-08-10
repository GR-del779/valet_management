/**
 * socket.js — Socket.IO singleton for the Valet Parking PWA.
 *
 * Uses frappe-ui's built-in `initSocket()` helper (re-exported from
 * frappe-ui/src/utils/socketio.js). That helper builds the URL as:
 *
 *   http(s)://{hostname}[:{socketio_port}]/{site_name}
 *
 * …which is the same convention Frappe Desk uses. It reads:
 *   - window.location.hostname  (always available)
 *   - window.site_name          (injected by valet.html via valet.py)
 *   - options.port              (we pass 9000, matching socketio_port in
 *                                common_site_config.json)
 *
 * socket.io-client is already installed as a dependency of frappe-ui —
 * no separate yarn add required.
 */
import { initSocket } from "frappe-ui";

// window.site_name is injected by valet.html: window.site_name = "{{ site_name }}"
// In DEV mode frappe-ui ignores window.site_name and uses hostname instead,
// so the fallback below only matters in production if the template somehow failed.
if (!window.site_name || window.site_name === "" || window.site_name.startsWith("{{")) {
	window.site_name = window.location.hostname;
}

// port: 9000 matches socketio_port in common_site_config.json.
const socket = initSocket({ port: 9000 });

export default socket;

