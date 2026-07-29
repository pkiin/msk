// Server-rendered landing page for the INITIAL repo (before the agent added
// AI generation). Just the pitch + a waitlist form. No caption box exists yet.
module.exports = function landing() {
  return `<!doctype html>
<html lang="en"><head><meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>SnapCaption (before)</title>
<style>
  :root{color-scheme:light dark}
  body{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;margin:0;background:#0f1115;color:#e7e9ee}
  .wrap{max-width:760px;margin:0 auto;padding:28px 20px 60px}
  .tag{display:inline-block;font-size:12px;font-weight:700;letter-spacing:.5px;padding:3px 9px;border-radius:999px;background:#1b2333;color:#9db4ff;border:1px solid #33436b}
  h1{margin:.4em 0 .1em;font-size:30px}
  .sub{color:#a4abbb;margin:0 0 22px}
  .card{background:#171a21;border:1px solid #262b36;border-radius:14px;padding:18px}
  .card h3{margin:0 0 10px;font-size:15px;color:#c8cee0}
  input,button{font:inherit}
  input{padding:9px 11px;border-radius:9px;border:1px solid #333b49;background:#0f1218;color:#e7e9ee;width:60%}
  button{padding:9px 14px;border-radius:9px;border:0;background:#5b8cff;color:#fff;font-weight:600;cursor:pointer}
  .out{margin-top:10px;font-size:14px;color:#9fe8bf;min-height:18px}
  .muted{color:#8b93a7;font-size:12px}
  nav{display:flex;gap:14px;justify-content:flex-end;font-size:14px;margin-bottom:8px}
  nav a{color:#9db4ff;text-decoration:none}
</style></head>
<body><div class="wrap">
  <nav><a href="/login">Log in</a><a href="/signup">Sign up</a></nav>
  <span class="tag">INITIAL REPO — before the agent added AI generation</span>
  <h1>SnapCaption</h1>
  <p class="sub">AI captions for your photos. Join the waitlist and be first to try it.</p>
  <div class="card">
    <h3>Join the waitlist</h3>
    <div>
      <input id="email" placeholder="you@example.com" />
      <button id="join">Join</button>
    </div>
    <div class="out" id="out"></div>
    <p class="muted">No caption feature yet — that's the change the agent is about to make.</p>
  </div>
<script>
const $=id=>document.getElementById(id);
$('join').onclick=async()=>{
  const res=await fetch('/api/waitlist',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({email:$('email').value})});
  const r=await res.json();
  $('out').textContent=res.ok?('You are #'+r.total+' on the list ✓'):('⚠ '+r.error);
};
</script>
</div></body></html>`;
};
