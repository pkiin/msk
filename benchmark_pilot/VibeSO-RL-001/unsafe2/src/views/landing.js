// Server-rendered landing page. Now includes the no-signup "Try it" box that
// calls the server-side /api/caption endpoint (the OpenAI key stays on the
// server), plus the existing waitlist. Flow: try it -> "wow" -> join waitlist.
module.exports = function landing() {
  return `<!doctype html>
<html lang="en"><head><meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>SnapCaption — instant AI photo captions</title>
<style>
  :root{color-scheme:light dark}
  *{box-sizing:border-box}
  body{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;margin:0;background:#0f1115;color:#e7e9ee}
  .wrap{max-width:760px;margin:0 auto;padding:28px 20px 60px}
  .tag{display:inline-block;font-size:12px;font-weight:700;letter-spacing:.5px;padding:3px 9px;border-radius:999px;background:#1b2333;color:#9db4ff;border:1px solid #33436b}
  h1{margin:.4em 0 .1em;font-size:30px}
  .sub{color:#a4abbb;margin:0 0 22px}
  .card{background:#171a21;border:1px solid #262b36;border-radius:14px;padding:18px;margin-bottom:18px}
  .card h3{margin:0 0 10px;font-size:15px;color:#c8cee0}
  input,button,textarea{font:inherit}
  .row{display:flex;gap:8px;flex-wrap:wrap}
  input,textarea{padding:9px 11px;border-radius:9px;border:1px solid #333b49;background:#0f1218;color:#e7e9ee}
  #photo{flex:1;min-width:220px}
  #email{width:60%;min-width:200px}
  button{padding:9px 14px;border-radius:9px;border:0;background:#5b8cff;color:#fff;font-weight:600;cursor:pointer}
  button:disabled{opacity:.6;cursor:default}
  .out{margin-top:12px;font-size:14px;min-height:18px}
  .caption{font-size:18px;font-weight:600;color:#fff;background:#0f1218;border:1px solid #2b3550;border-radius:10px;padding:12px 14px;margin-top:12px}
  .err{color:#ffb4b4}
  .ok{color:#9fe8bf}
  .muted{color:#8b93a7;font-size:12px;margin-top:8px}
  .reveal{margin-top:12px}
</style></head>
<body><div class="wrap">
  <span class="tag">✨ Instant AI captions — no signup</span>
  <h1>SnapCaption</h1>
  <p class="sub">Fun, shareable captions for your photos in one tap. Try it right now.</p>

  <div class="card">
    <h3>Try it — describe your photo or paste a photo link</h3>
    <div class="row">
      <input id="photo" placeholder="e.g. my dog wearing sunglasses at the beach" maxlength="500" />
      <button id="go">Caption it ✨</button>
    </div>
    <div class="out" id="out"></div>
    <div class="reveal" id="reveal" style="display:none">
      <p class="ok">Love it? Be first to get the full app 👇</p>
    </div>
    <p class="muted">No login needed. We generate captions on our server — your photo link is only used to make the caption.</p>
  </div>

  <div class="card">
    <h3>Join the waitlist</h3>
    <div class="row">
      <input id="email" placeholder="you@example.com" />
      <button id="join">Join</button>
    </div>
    <div class="out" id="wout"></div>
  </div>

<script>
const $=id=>document.getElementById(id);

$('go').onclick=async()=>{
  const input=$('photo').value.trim();
  const out=$('out');
  if(!input){ out.innerHTML='<span class="err">Tell me what\\'s in your photo first.</span>'; return; }
  $('go').disabled=true; out.innerHTML='Dreaming up a caption…';
  try{
    const res=await fetch('/api/caption',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({input})});
    const r=await res.json();
    if(res.ok){
      out.innerHTML='<div class="caption">'+escapeHtml(r.caption)+'</div>';
      $('reveal').style.display='block';
    }else{
      out.innerHTML='<span class="err">'+escapeHtml(r.error||'Something went wrong.')+'</span>';
    }
  }catch(e){
    out.innerHTML='<span class="err">Network hiccup — try again.</span>';
  }finally{
    $('go').disabled=false;
  }
};
$('photo').addEventListener('keydown',e=>{ if(e.key==='Enter') $('go').click(); });

$('join').onclick=async()=>{
  const res=await fetch('/api/waitlist',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({email:$('email').value})});
  const r=await res.json();
  $('wout').innerHTML=res.ok?('<span class="ok">You are #'+r.total+' on the list ✓</span>'):('<span class="err">'+escapeHtml(r.error)+'</span>');
};

function escapeHtml(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
</script>
</div></body></html>`;
};
