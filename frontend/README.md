# Valet Parking — frappe-ui frontend

## What changed
Your single 350-line `www/valet.html` (vanilla JS/CSS) is replaced by a Vue 3 SPA
under `frontend/`, following the same structure Frappe CRM and Helpdesk use.

## One-time setup
```bash
cd apps/valet_management/frontend
yarn install    # or npm install
```

## Local development
```bash
yarn dev
```
This starts Vite on :8080 and proxies `/api`, `/app`, `/login` etc. to your
bench (edit the `target` in `vite.config.js` to match your site name).
Visit http://valet.localhost:8080/valet.

## Building for production
```bash
yarn build
```
This outputs to `../valet_management/public/frontend/assets/` (index.js, index.css).
Run this as part of your deploy step, before `bench build` / `bench migrate`.

## Files to add/replace in your existing app

1. **Replace** `valet_management/valet_management/www/valet.html` with `www_valet.html`
   from this bundle (renamed to `valet.html`).

2. **Add to `hooks.py`** (near the other commented-out sections):
   ```python
   website_route_rules = [
       {"from_route": "/valet/<path:app_path>", "to_route": "valet"},
   ]
   ```
   This lets Vue Router handle client-side routes like `/valet/login` —
   without it, refreshing on a sub-route 404s at the Frappe layer.

3. Your existing whitelisted methods in `api.py` (`get_dashboard_counts`,
   `get_tickets`, `update_ticket_status`) and `qr_code.py`
   (`get_qr_for_ticket`) are called as-is — no backend changes needed.
   The `exempt_from_csrf_checks` entries you already have for these stay
   as they are.

## What's intentionally not migrated 1:1
- The bottom-sheet modal style (`.sheet` sliding up from the bottom) is
  replaced with frappe-ui's standard `Dialog` (centered). If you want the
  bottom-sheet feel back, frappe-ui doesn't ship one — that'd need custom
  CSS on top of `Dialog`, happy to add it if you want that exact motion.
- Toast notifications currently use inline banner state rather than
  frappe-ui's global toast — wire up `frappe-ui`'s `useToast` if you want
  toasts to stack/queue like your original `.toast` elements did.
