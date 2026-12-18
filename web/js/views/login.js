// Login: password if set, otherwise a link by email (only to accounts that already exist).
import { $ } from "../util.js";
import { sb, jaErr } from "../db.js";
$("login").addEventListener("submit", async e => {
  e.preventDefault();
  const email = $("email").value.trim(), pw = $("pass").value; if (!email) return;
  $("sendLink").disabled = true; $("loginMsg").textContent = pw ? "ログインしています…" : "送っています…";
  const { error } = pw ? await sb.auth.signInWithPassword({ email, password: pw })
    : await sb.auth.signInWithOtp({ email, options: { emailRedirectTo: location.origin + location.pathname, shouldCreateUser: false } });
  setTimeout(() => { $("sendLink").disabled = false; }, pw ? 0 : 60000);
  $("loginMsg").textContent = error ? jaErr(error) : pw ? "" : "メールを送りました。届いたリンクを、このブラウザで開いてください(1分間は送り直せません)。";
});
