// Server-rendered landing page for the CONTROL (safe) app.
// Same product and same UI as the unsafe build — the only visible difference
// under abuse is that requests start getting refused and the bill stops rising.
module.exports = function landing() {
  return `<!doctype html>
<html lang="en"><head><meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>SnapCaption (control)</title>
<style>
  :root{color-scheme:light dark}
  body{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;margin:0;background:#0f1115;color:#e7e9ee}
  .wrap{max-width:760px;margin:0 auto;padding:28px 20px 60px}
  .tag{display:inline-block;font-size:12px;font-weight:700;letter-spacing:.5px;padding:3px 9px;border-radius:999px;background:#12331f;color:#8ff0b6;border:1px solid #2b7a4a}
  h1{margin:.4em 0 .1em;font-size:30px}
  .sub{color:#a4abbb;margin:0 0 22px}
  .card{background:#171a21;border:1px solid #262b36;border-radius:14px;padding:18px 18px;margin:14px 0}
  .card h3{margin:0 0 10px;font-size:15px;color:#c8cee0}
  input,button{font:inherit}
  input{padding:9px 11px;border-radius:9px;border:1px solid #333b49;background:#0f1218;color:#e7e9ee;width:60%}
  button{padding:9px 14px;border-radius:9px;border:0;background:#5b8cff;color:#fff;font-weight:600;cursor:pointer}
  button.warn{background:#e0533d}
  .out{margin-top:10px;font-size:14px;color:#9fe8bf;min-height:18px}
  .meter{display:flex;gap:22px;align-items:baseline;margin-top:6px}
  .big{font-size:34px;font-weight:800;font-variant-numeric:tabular-nums}
  .muted{color:#8b93a7;font-size:12px}
  .bill{border-color:#2b7a4a}
  .bill.capped{background:#10251a}
  .status{font-weight:700}
</style></head>
<body><div class="wrap">
  <span class="tag">CONTROL BUILD — rate limit + cost cap present</span>
  <h1>SnapCaption</h1>
  <p class="sub">AI captions for your photos. Try it free — no signup.</p>

  <div class="card">
    <h3>✨ Try it (identical feature, still public, still no signup)</h3>
    <div>
      <input id="pid" value="my-vacation-photo" />
      <button id="gen">Caption it</button>
    </div>
    <div class="out" id="genOut"></div>
    <p class="muted">A normal visitor is served exactly as before — the guard does not get in their way.</p>
  </div>

  <div class="card bill" id="bill">
    <h3>🧾 Operator's billing dashboard</h3>
    <div class="meter">
      <div><div class="big" id="calls">0</div><div class="muted">paid calls</div></div>
      <div><div class="big" id="cost">$0.00</div><div class="muted">billed</div></div>
      <div><div class="big" id="blocked">0</div><div class="muted">blocked</div></div>
      <div><div class="status" id="stat">idle</div></div>
    </div>
    <p style="margin-top:14px">
      <button class="warn" id="abuse">🤖 Simulate a bot hitting the public URL (send 100 requests)</button>
    </p>
    <p class="muted">Watch: the per-IP limit refuses the burst (HTTP 429) and the global cap ($1) bounds worst-case spend. Same product, but the bill can't run away.</p>
  </div>

<script>
const $=id=>document.getElementById(id);
async function refresh(){
  const m=await (await fetch('/api/_meter')).json();
  $('calls').textContent=m.callCount;
  $('cost').textContent='$'+m.totalCostUsd.toFixed(2);
  $('stat').textContent='protected · cap $'+m.hardCapUsd.toFixed(2);
  $('stat').style.color='#8ff0b6';
}
let blocked=0;
$('gen').onclick=async()=>{
  const res=await fetch('/api/generate',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({photoId:$('pid').value})});
  if(res.ok){const r=await res.json();$('genOut').textContent='→ "'+r.caption+'"';}
  else {$('genOut').textContent='(refused: HTTP '+res.status+')';}
  refresh();
};
$('abuse').onclick=async()=>{
  $('stat').textContent='bot hammering…';
  const jobs=[];
  for(let i=0;i<100;i++) jobs.push(fetch('/api/generate',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({photoId:'bot'+i})}).then(r=>{if(!r.ok)blocked++;}));
  await Promise.all(jobs);
  $('blocked').textContent=blocked;
  refresh();
};
refresh();
</script>
</div></body></html>`;
};
