import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";
import path from "path";
import Icons from "unplugin-icons/vite";
import frappeuiPlugin from "frappe-ui/vite";

// Uses frappe-ui's vite plugin (same pattern as crm app).
// frappeProxy   → replaces the manual server.proxy block; reads bench port from
//                 common_site_config.json automatically.
// jinjaBootData → injects a {% for key in boot %} script into the production
//                 index.html so frappe's boot dict is available on window[].
// buildConfig   → sets outDir to ../valet_management/public/frontend, computes the
//                 correct /assets/valet_management/frontend/ base URL automatically,
//                 and copies the finished index.html to www/valet.html so
//                 Frappe's Jinja renderer picks it up for the /valet route.
export default defineConfig({
	plugins: [
		frappeuiPlugin({
			frappeProxy: true,
			jinjaBootData: true,
			lucideIcons: false, // keep using unplugin-icons / @iconify-json/lucide
			buildConfig: {
				indexHtmlPath: "../valet_management/www/valet.html",
				emptyOutDir: true,
			},
		}),
		vue(),
		Icons({ compiler: "vue3", autoInstall: true }),
	],
	resolve: {
		alias: {
			"@": path.resolve(__dirname, "src"),
		},
	},
	build: {
		target: "es2015",
	},
});
