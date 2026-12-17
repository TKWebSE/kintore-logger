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
<style>.field{min-height:48px;font:inherit;font-size:16px;border-radius:12px;border:2px solid var(--line);background:var(--bg);color:var(--ink);padding:0 12px}</style>
<form id="login" class="panel" hidden>
  <h3 style="margin-top:0">ログイン</h3>
  <p class="muted" style="margin-top:0">パスワードを設定していればパスワードで、まだならメールに届くリンクでログインします。リンクはこのブラウザで開いてください。</p>
  <div class="row" style="border:0;flex-direction:column;align-items:stretch">
    <input id="email" type="email" autocomplete="email" required placeholder="メールアドレス" class="field">
    <input id="pass" type="password" autocomplete="current-password" placeholder="パスワード(未設定なら空のまま)" class="field">
    <button class="btn" id="sendLink" type="submit" style="align-self:flex-start">ログイン</button>
  </div>
  <p id="loginMsg" class="muted" role="status"></p>
</form>''')

# settings: logout instead of desktop install, and new footnote
R('<div class="row" id="installRow" hidden><label>パソコンのアプリとして入れる</label><button class="btn" id="install">アプリにする</button></div>',
  '<div class="row"><label for="newPass">パスワードを設定(次からメールなしでログイン)</label><input id="newPass" type="password" autocomplete="new-password" minlength="8" placeholder="8文字以上" class="field" style="flex:1 1 160px"><button class="btn" id="setPass">設定</button></div><div class="row"><label id="who">ログイン中</label><button class="btn" id="logout">ログアウト</button></div>')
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
const jaErr = e => {
  const c = String(e?.code || ""), m = String(e?.message || e || "");
  if (/over_email_send_rate_limit|rate limit/i.test(c + m)) return /after \\d+ seconds/.test(m) ? "続けて押したので少し待ってください(1分ほど)。メールは前に送ったものが届きます。" : "メールを送れる回数の上限です。1時間ほどあけてから試してください。";
  if (/invalid_credentials|Invalid login/i.test(c + m)) return "メールアドレスかパスワードが違います。";
  if (/weak_password|at least/i.test(c + m)) return "パスワードは8文字以上にしてください。";
  if (/signup_disabled|not allowed/i.test(c + m)) return "このアドレスは登録されていません。";
  return "うまくいきませんでした(" + m + ")";
};
$("login").addEventListener("submit", async e => {
  e.preventDefault();
  const email = $("email").value.trim(), pw = $("pass").value; if (!email) return;
  $("sendLink").disabled = true; $("loginMsg").textContent = pw ? "ログインしています…" : "送っています…";
  const { error } = pw ? await sb.auth.signInWithPassword({ email, password: pw })
    : await sb.auth.signInWithOtp({ email, options: { emailRedirectTo: location.origin + location.pathname, shouldCreateUser: false } });
  setTimeout(() => { $("sendLink").disabled = false; }, pw ? 0 : 60000);
  $("loginMsg").textContent = error ? jaErr(error) : pw ? "" : "メールを送りました。届いたリンクを、このブラウザで開いてください(1分間は送り直せません)。";
});
$("setPass").addEventListener("click", async () => {
  const pw = $("newPass").value; if (pw.length < 8) { showToast("パスワードは8文字以上にしてください", null); return; }
  const { error } = await sb.auth.updateUser({ password: pw });
  $("newPass").value = ""; showToast(error ? jaErr(error) : "パスワードを設定しました", null);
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
