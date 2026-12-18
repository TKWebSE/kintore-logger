// State shared between screens. Screens change S and call hooks.renderAll() to redraw.
import { store } from "./util.js";
export const S = { rows: [], ready: false, timers: store.get("timers", {}) };
// main.js fills these in, so screens can ask for a redraw or a reconnect without importing main.js.
export const hooks = { renderAll() {}, renderHistory() {}, renderAnalysis() {}, connect() {} };
