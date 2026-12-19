import { $, dk, dayOf, addDays, fmtV, logicalNow } from "../util.js";
import { KINDS } from "../config.js";
import { S } from "../state.js";
let range = "week";
// History: bars per kind for the week, month or year, and a calendar of this month.
export function renderHistory() {
  const now = logicalNow(), RANGES = [["week", "週"], ["month", "月"], ["year", "年"]];
  $("range").innerHTML = RANGES.map(([v, t]) => '<button data-r="' + v + '" aria-pressed="' + (range === v) + '">' + t + '</button>').join("");
  let buckets;
  if (range === "week") buckets = Array.from({ length: 7 }, (_, j) => { const d = addDays(now, j - 6); return { label: "日月火水木金土"[d.getDay()], test: r => dayOf(r.at) === dk(d) }; });
  else if (range === "month") { const n = new Date(now.getFullYear(), now.getMonth() + 1, 0).getDate(); buckets = Array.from({ length: n }, (_, j) => { const d = new Date(now.getFullYear(), now.getMonth(), j + 1); return { label: (j % 5 === 0 ? j + 1 : ""), test: r => dayOf(r.at) === dk(d) }; }); }
  else buckets = Array.from({ length: 12 }, (_, j) => { const d = new Date(now.getFullYear(), now.getMonth() - 11 + j, 1); return { label: (d.getMonth() + 1) + "月", test: r => r.at.getFullYear() === d.getFullYear() && r.at.getMonth() === d.getMonth() }; });
  $("hist").innerHTML = KINDS.map(K => {
    const vals = buckets.map(b => S.rows.filter(r => r.kind === K.k && b.test(r)).reduce((a, r) => a + r.value, 0)), top = Math.max(1, ...vals), sum = vals.reduce((a, b) => a + b, 0);
    return '<div class="panel"><h3>' + K.k + '<span>' + fmtV(K.unit, sum) + '</span></h3><div class="bars" role="img" aria-label="' + K.k + ' ' + vals.map((v, j) => (buckets[j].label || j + 1) + ' ' + fmtV(K.unit, v)).join("、") + '">' +
      vals.map(v => '<div><i class="' + (v > 0 ? "" : "zero") + '" style="height:' + (v > 0 ? Math.max(4, v / top * 100) : 3) + '%"></i></div>').join("") + '</div><div class="ticks">' + buckets.map(b => '<span>' + b.label + '</span>').join("") + '</div></div>';
  }).join("");
  const first = new Date(now.getFullYear(), now.getMonth(), 1), days = new Date(now.getFullYear(), now.getMonth() + 1, 0).getDate(), act = new Set(S.rows.filter(r => r.value > 0).map(r => dayOf(r.at)));
  $("calTitle").textContent = (now.getMonth() + 1) + "月の運動した日 " + [...Array(days)].filter((_, j) => act.has(dk(new Date(now.getFullYear(), now.getMonth(), j + 1)))).length + "日";
  $("cal").innerHTML = "日月火水木金土".split("").map(c => '<span class="head">' + c + '</span>').join("") + '<span class="blank"></span>'.repeat(first.getDay()) +
    [...Array(days)].map((_, j) => { const d = new Date(now.getFullYear(), now.getMonth(), j + 1), k = dk(d); return '<span class="' + (act.has(k) ? "on" : "") + (k === dk(now) ? " today" : "") + '">' + (j + 1) + '</span>'; }).join("");
}
$("range").addEventListener("click", e => { const b = e.target.closest("button"); if (b) { range = b.dataset.r; renderHistory(); } });
