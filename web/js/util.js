// Small helpers shared by every screen.
export const $ = id => document.getElementById(id);
export const esc = t => String(t).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
export const pad = n => String(n).padStart(2, "0");
export const dk = d => { const x = new Date(d); return x.getFullYear() + "-" + pad(x.getMonth() + 1) + "-" + pad(x.getDate()); };
export const addDays = (d, n) => { const x = new Date(d); x.setDate(x.getDate() + n); return x; };
export const fmtV = (unit, v) => unit === "回" ? Math.round(v).toLocaleString("ja-JP") + "回" : v < 60 ? Math.round(v) + "分" : Math.floor(v / 60) + "時間" + (Math.round(v % 60) ? Math.round(v % 60) + "分" : "");
export const store = { get(k, f) { try { const v = localStorage.getItem("actlog." + k); return v == null ? f : JSON.parse(v); } catch { return f; } }, set(k, v) { try { localStorage.setItem("actlog." + k, JSON.stringify(v)); } catch {} } };
