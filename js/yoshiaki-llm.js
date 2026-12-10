import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";

// YoshiakiLLMCaptionGenerator's (and YoshiakiPromptTranslator's) `model`
// combo is populated once by `INPUT_TYPES` (server start / browser reload),
// and even then only from the hardcoded
// DEFAULT_LLAMA_HOST/DEFAULT_LLAMA_PORT in
// modules/yoshiaki_llm/llm_common.py -- `INPUT_TYPES` is a
// classmethod with no access to any specific node's current
// llama_host/llama_port widget values. So editing those widgets (or
// loading a saved workflow that points at a different server) could never
// update `model` on its own. This asks modules/yoshiaki_llm/server.py to
// re-fetch the list against whatever host/port/api_key the node actually
// has, and swaps it into the combo in place.

const FALLBACK_MODEL_LABEL = "(llama-server unavailable - check host/port)";
const TARGET_NODE_CLASSES = ["YoshiakiLLMCaptionGenerator", "YoshiakiPromptTranslator"];
// The caption node takes an image, so its `model` combo should only offer models
// that accept image input. The server can only tell when it reports per-model
// modalities (llama.cpp does, Lemonade does not) -- see filter_vision_models in
// modules/yoshiaki_llm/llm_common.py. The translator node is text-only and must
// keep the full list.
const VISION_ONLY_NODE_CLASSES = ["YoshiakiLLMCaptionGenerator"];

// Named servers from yoshiaki-llm-servers.txt (see read_named_servers in
// modules/yoshiaki_llm/llm_common.py). Picking a name in `llama_server` copies
// its host/port into llama_host / llama_port, so the model refresh below and the
// values saved in the workflow both follow it. At run time the Python side looks
// the name up again, so editing the file takes effect without re-picking.
const MANUAL_SERVER_LABEL = "(manual)";

async function fetch_servers() {
	const res = await api.fetchApi("/yoshiaki/llm/servers");
	const data = await res.json();
	const map = new Map();
	for (const s of data.servers || []) map.set(s.name, { host: s.host, port: s.port });
	return map;
}

async function fetch_models(host, port, api_key, vision_only) {
	const res = await api.fetchApi("/yoshiaki/llm/models", {
		method: "POST",
		headers: { "Content-Type": "application/json" },
		body: JSON.stringify({ host, port, api_key, vision_only }),
	});
	return await res.json();
}

function move_widget_after(node, widget, after_widget) {
	const insert_idx = node.widgets.indexOf(after_widget) + 1;
	node.widgets.splice(node.widgets.indexOf(widget), 1);
	node.widgets.splice(insert_idx, 0, widget);
	node.setSize(node.computeSize());
}

app.registerExtension({
	name: "yoshiaki-comfy.llm",

	nodeCreated(node) {
		if (!TARGET_NODE_CLASSES.includes(node.comfyClass)) return;

		const host_widget = node.widgets.find((w) => w.name === "llama_host");
		const port_widget = node.widgets.find((w) => w.name === "llama_port");
		const api_key_widget = node.widgets.find((w) => w.name === "llama_api_key");
		const model_widget = node.widgets.find((w) => w.name === "model");
		const server_widget = node.widgets.find((w) => w.name === "llama_server");
		if (!host_widget || !port_widget || !model_widget) return;

		let servers = new Map();

		// Copy the selected server's host/port into the widgets and grey them out.
		// (manual), or a name no longer in the file, leaves them editable as-is.
		function apply_server() {
			if (!server_widget) return;
			const name = server_widget.value;
			const entry = name !== MANUAL_SERVER_LABEL ? servers.get(name) : undefined;
			if (entry) {
				host_widget.value = entry.host;
				port_widget.value = entry.port;
			} else if (name !== MANUAL_SERVER_LABEL) {
				console.warn(`[yoshiaki-comfy] llama_server "${name}" is not in yoshiaki-llm-servers.txt; using llama_host / llama_port as-is.`);
			}
			host_widget.disabled = !!entry;
			port_widget.disabled = !!entry;
			node.graph?.setDirtyCanvas(true);
		}

		async function refresh_servers() {
			if (!server_widget) return;
			try {
				servers = await fetch_servers();
			} catch (error) {
				console.error("[yoshiaki-comfy] Failed to load LLM server list:", error);
				return;
			}
			const values = [MANUAL_SERVER_LABEL, ...servers.keys()];
			// Keep a saved name that was removed from the file selectable, so the
			// workflow still shows (and runs with) what it was saved with.
			if (!values.includes(server_widget.value)) values.push(server_widget.value);
			server_widget.options.values = values;
		}

		const vision_only = VISION_ONLY_NODE_CLASSES.includes(node.comfyClass);
		let refreshing = false;
		let refresh_button = null;

		async function refresh_models() {
			if (refreshing) return;
			refreshing = true;
			if (refresh_button) refresh_button.name = "Refreshing...";
			const previous_value = model_widget.value;
			try {
				const data = await fetch_models(host_widget.value, port_widget.value, api_key_widget?.value || "", vision_only);
				const models = data.models || [];
				if (!models.length) return;
				model_widget.options.values = models;
				model_widget.value = models.includes(previous_value) ? previous_value : models[0];
			} catch (error) {
				console.error("[yoshiaki-comfy] Failed to refresh LLM model list:", error);
				model_widget.options.values = [FALLBACK_MODEL_LABEL];
				model_widget.value = FALLBACK_MODEL_LABEL;
			} finally {
				refreshing = false;
				if (refresh_button) refresh_button.name = "Refresh Models";
				node.graph?.setDirtyCanvas(true);
			}
		}

		// llama_host / llama_port / llama_api_key are plain text/int
		// widgets -- litegraph only invokes `.callback` when a value is
		// actually committed (blur/Enter for text, a changed number for INT),
		// not on every keystroke, so wrapping `.callback` here is safe from
		// request spam.
		for (const widget of [host_widget, port_widget, api_key_widget]) {
			if (!widget) continue;
			const original_callback = widget.callback;
			widget.callback = (...args) => {
				original_callback?.apply(widget, args);
				refresh_models();
			};
		}

		if (server_widget) {
			const original_callback = server_widget.callback;
			server_widget.callback = (...args) => {
				original_callback?.apply(server_widget, args);
				apply_server();
				refresh_models();
			};
		}

		// Also re-reads yoshiaki-llm-servers.txt, so edits show up without F5.
		async function refresh_all() {
			await refresh_servers();
			apply_server();
			await refresh_models();
		}

		refresh_button = node.addWidget("button", "Refresh Models", null, () => refresh_all());
		move_widget_after(node, refresh_button, model_widget);

		// A saved workflow can point at a different llama_host/llama_port
		// than the defaults `model` was populated with at browser-reload time.
		// nodeCreated fires before ComfyUI applies the saved widgets_values
		// (node.configure() runs right after, synchronously), so read the
		// widgets on the next tick once the real restored values are in place.
		setTimeout(() => refresh_all(), 0);
	},
});
