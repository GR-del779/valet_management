import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";
import path from "path";
import Icons from "unplugin-icons/vite";

// Reads the bench's port config the same way other frappe-ui apps do,
// so `yarn dev` proxies /api calls to your local bench automatically.
export default defineConfig({
	plugins: [vue(), Icons({ compiler: "vue3", autoInstall: true })],
	resolve: {
		alias: {
			"@": path.resolve(__dirname, "src"),
		},
	},
	server: {
		port: 8080,
		proxy: {
			"^/(app|login|api|assets|files|private)": {
				target: "http://park.local:8000",
				ws: true,
				changeOrigin: true,
				router: (req) => {
					const host = req.headers.host?.split(":")[0];
					return `http://${host}:8000`;
				},
			},
		},
	},
	build: {
		outDir: "../valet_parking/public/frontend",
		emptyOutDir: true,
		target: "es2015",
		rollupOptions: {
			output: {
				entryFileNames: "assets/index.js",
				assetFileNames: "assets/index.[ext]",
			},
		},
	},
});
