import frappeUIPreset from "frappe-ui/tailwind";

export default {
	presets: [frappeUIPreset],
	content: [
		"./index.html",
		"./src/**/*.{vue,js}",
		"./node_modules/frappe-ui/src/components/**/*.{vue,js}",
	],
	theme: {
		extend: {
			colors: {
				// dark-theme custom tokens used throughout the app
				bg: "#0f1117",
				surface: "#1a1d27",
				surface2: "#242736",
				border: "#2e3248",
				accent: "#6c63ff",
			},
		},
	},
	plugins: [],
};
