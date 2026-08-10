import frappe

no_cache = 1


def get_context(context):
	"""Populate boot data for the Valet Attendant PWA.

	The jinjaBootData plugin (frappe-ui/vite) injects:
	    {% for key in boot %}
	    window["{{ key }}"] = {{ boot[key] | tojson }};
	    {% endfor %}
	into the built index.html, so every key in context.boot becomes a
	window-level global.  frappeRequest reads window.csrf_token and sends
	it as the X-Frappe-CSRF-Token header on every API call.
	"""
	context.boot = frappe._dict(
		{
			"csrf_token": frappe.sessions.get_csrf_token(),
			"site_name": frappe.local.site,
			"frappe_version": frappe.__version__,
			"read_only_mode": frappe.flags.read_only,
			"sysdefaults": frappe.defaults.get_defaults(),
		}
	)
	return context
