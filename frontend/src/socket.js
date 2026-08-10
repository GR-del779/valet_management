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
 *   - window.site_name          (must be injected by valet.html)
 *   - options.port              (we pass 9000, matching socketio_port in
 *                                common_site_config.json)
 *
 * socket.io-client is already installed as a dependency of frappe-ui —
 * no separate yarn add required.
 */
import { initSocket } from "frappe-ui";

// initSocket() reads window.site_name (injected by valet.html/valet.py).
// Ensure window.site_name is valid; fallback to hostname if unrendered or empty.
if (!window.site_name || window.site_name.includes("{")) {
	window.site_name = window.location.hostname;
}

// port: 9000 matches socketio_port in common_site_config.json.
// withCredentials: true is set internally by initSocket().
const socket = initSocket({ port: 9000 });

export default socket;
