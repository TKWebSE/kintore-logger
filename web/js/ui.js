// Status line, banner, toast and the tap sound.
import { $, store } from "./util.js";
import { S, hooks } from "./state.js";
export let lastId = null;
let toastT = 0;
export const clearLastId = () => { lastId = null; };
export function banner(text) { const b = $("banner"); b.textContent = text || ""; if (text && !S.ready) { const k = document.createElement("b"); k.textContent = "ここをタップして、もう一度つなぐ"; k.style.cssText = "display:block;margin-top:8px;color:var(--mint)"; b.append(k); } b.classList.toggle("show", !!text); }
export function conn(ok, text) { const c = $("conn"); c.className = ok ? "ok" : "bad"; c.textContent = text; }
// Sound: a soft "pon", made in the browser on each tap.
let ac = null;
export function pon(hi) {
  if (!store.get("sound", true)) return;
  try {
    ac = ac || new (window.AudioContext || window.webkitAudioContext)();
    const o = ac.createOscillator(), g = ac.createGain(), t = ac.currentTime;
    o.type = "sine"; o.frequency.setValueAtTime(hi ? 880 : 620, t); o.frequency.exponentialRampToValueAtTime(hi ? 1320 : 930, t + 0.08);
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.25, t + 0.015); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.28);
    o.connect(g).connect(ac.destination); o.start(t); o.stop(t + 0.3);
  } catch {}
}
export function bump(i, ev) {
  const v = $("v" + i); if (v) { v.classList.add("pop"); setTimeout(() => v.classList.remove("pop"), 220); }
  const c = $("c" + i); if (c && ev) { const b = c.getBoundingClientRect(), s = document.createElement("span"); s.className = "ring"; s.style.setProperty("--x", (ev.clientX - b.left) + "px"); s.style.setProperty("--y", (ev.clientY - b.top) + "px"); c.appendChild(s); setTimeout(() => s.remove(), 650); }
}
export function showToast(text, id) {
  lastId = id; $("toastText").textContent = text; $("undoBtn").hidden = !id; $("toast").classList.add("show");
  clearTimeout(toastT); toastT = setTimeout(() => $("toast").classList.remove("show"), 6000);
}
$("banner").addEventListener("click", () => { if (!S.ready) hooks.connect(); });
