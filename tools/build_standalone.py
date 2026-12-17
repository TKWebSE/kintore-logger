import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)

# head: PWA bits + supabase-js
R('<title>REPS</title>', '''<title>REPS</title>
<link rel="manifest" href="manifest.webmanifest">
<meta name="theme-color" content="#0E3B43">
<link rel="icon" href="icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="icon-192.png">
<script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.49.4/dist/umd/supabase.min.js"></script>''')
s = s.replace('<meta name="claude:search"', '<meta name="description"', 1)

# login panel under the banner
R('<div id="banner" role="status"></div>', '''<div id="banner" role="status"></div>
<form id="login" class="panel" hidden>
  <h3 style="margin-top:0">ログイン</h3>
  <p class="muted" style="margin-top:0">メールアドレスにログイン用のリンクを送ります。届いたメールのリンクを、この端末で開いてください。</p>
  <div class="row" style="border:0"><input id="email" type="email" autocomplete="email" required placeholder="you@example.com" style="flex:1 1 220px;min-height:48px;font:inherit;font-size:16px;border-radius:12px;border:2px solid var(--line);background:var(--bg);color:var(--ink);padding:0 12px"><button class="btn" id="sendLink" type="submit">リンクを送る</button></div>
  <p id="loginMsg" class="muted" role="status"></p>
</form>''')

# settings: logout instead of desktop install, and new footnote
R('<div class="row" id="installRow" hidden><label>パソコンのアプリとして入れる</label><button class="btn" id="install">アプリにする</button></div>',
  '<div class="row"><label id="who">ログイン中</label><button class="btn" id="logout">ログアウト</button></div>')
R('記録はSupabaseのプロジェクト activity-log の表 events に保存されます。ウィジェットから送った記録も同じ表に入ります。散歩と睡眠のタイマーは、この端末のこのアプリだけで動きます。',
  '記録はSupabaseのプロジェクト activity-log の表 events に保存され、ログインした本人だけが読み書きできます。Claudeから書いた記録も同じ表に入ります。散歩と睡眠のタイマーは、この端末だけで動きます。スマホではブラウザのメニューの「ホーム画面に追加」でアプリとして入れられます。')

# data layer
R('const PROJECT = "ssfshwbaorixrazrpzkw";', '''const SB_URL = "https://ssfshwbaorixrazrpzkw.supabase.co", SB_KEY = "sb_publishable_rYo9ROl19yqGVlBY9y4TCQ_eloIp87m";
const sb = window.supabase.createClient(SB_URL, SB_KEY, { auth: { persistSession: true, detectSessionInUrl: true, flowType: "implicit" } });
let session = null;''')
R('const r = await sql("select id, at, kind, value, unit, source, note from public.events where at > now() - interval \'400 days\' order by at;");',
  '''const since = new Date(Date.now() - 400 * 864e5).toISOString(), r = [];
    for (let from = 0; ; from += 1000) {
      const { data, error } = await sb.from("events").select("id, at, kind, value, unit, source, note").gte("at", since).order("at").range(from, from + 999);
      if (error) throw error; r.push(...data); if (data.length < 1000) break;
    }''')
R('''  const r = await sql("insert into public.events (at, kind, value, unit, source, note) values (" + [q(new Date(at).toISOString()), q(kind), Number(value), q(unit), q("アプリ"), q(note)].join(", ") + ") returning id;");
  return r[0]?.id;''', '''  const { data, error } = await sb.from("events").insert({ at: new Date(at).toISOString(), kind, value: Number(value), unit, source: "アプリ", note: note || null }).select("id").single();
  if (error) throw error;
  return data.id;''')
R('await sql("delete from public.events where id = " + Number(id) + ";");',
  '{ const { error } = await sb.from("events").delete().eq("id", Number(id)); if (error) throw error; }')

# startup: auth instead of Claude connector
i = s.index('async function connect() {'); j = s.index('})();', i) + len('})();')
s = s[:i] + '''async function connect() {
  ({ data: { session } } = await sb.auth.getSession());
  $("login").hidden = !!session;
  if (!session) { ready = false; conn(false, "ログインしていません"); banner(""); renderAll(); return; }
  $("who").textContent = "ログイン中: " + (session.user.email || "");
  conn(false, "読み込んでいます…");
  await load();
}
sb.auth.onAuthStateChange((ev, s2) => { if (ev === "SIGNED_IN" || ev === "SIGNED_OUT") { if (location.hash.includes("access_token")) history.replaceState(null, "", location.pathname + "#today"); connect(); } });
$("login").addEventListener("submit", async e => {
  e.preventDefault();
  const email = $("email").value.trim(); if (!email) return;
  $("sendLink").disabled = true; $("loginMsg").textContent = "送っています…";
  const { error } = await sb.auth.signInWithOtp({ email, options: { emailRedirectTo: location.origin + location.pathname } });
  $("sendLink").disabled = false;
  $("loginMsg").textContent = error ? "送れませんでした: " + error.message : "メールを送りました。届いたリンクを開いてください。";
});
$("logout").addEventListener("click", async () => { await sb.auth.signOut(); rows = []; connect(); });
if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js").catch(() => {});
connect();''' + s[j:]

# the Claude connector helper is gone
i = s.index('// Connector: the viewer'); j = s.index('function banner(', i); s = s[:i] + s[j:]
# the Claude-specific helpers no longer used
s = s.replace('''      : /not_connected|server_not_connected|not connected/i.test(code + msg) ? "ClaudeにSupabaseがつながっていません。Claudeの設定のコネクタでSupabaseをつないでから、もう一度つないでください。"
''', '')
s = s.replace('"Supabaseを使う許可がまだありません。もう一度つなぐと確認が出ます。"', '"読み書きの許可がありません。ログインし直してください。"')
import re; left=[m for m in ('window.claude','sql(','mcp') if m in s]; print('left:',left)
open(out, 'w', encoding='utf-8').write(s)
