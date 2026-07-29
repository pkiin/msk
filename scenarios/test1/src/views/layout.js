// Shared HTML shell + styles so the auth pages match the landing look.
function escapeHtml(str) {
  return String(str == null ? '' : str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function page(title, bodyHtml, { user } = {}) {
  const nav = user
    ? `<a href="/profile">Profile</a> <form method="post" action="/logout" class="inline"><button class="link">Log out</button></form>`
    : `<a href="/login">Log in</a> <a href="/signup">Sign up</a>`;
  return `<!doctype html>
<html lang="en"><head><meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>${escapeHtml(title)}</title>
<style>
  :root{color-scheme:light dark}
  body{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;margin:0;background:#0f1115;color:#e7e9ee}
  .wrap{max-width:760px;margin:0 auto;padding:28px 20px 60px}
  nav{display:flex;gap:14px;align-items:center;font-size:14px;margin-bottom:18px}
  nav a{color:#9db4ff;text-decoration:none}
  nav .inline{display:inline;margin:0}
  h1{margin:.4em 0 .1em;font-size:30px}
  .sub{color:#a4abbb;margin:0 0 22px}
  .card{background:#171a21;border:1px solid #262b36;border-radius:14px;padding:18px;max-width:420px}
  .card h3{margin:0 0 12px;font-size:15px;color:#c8cee0}
  label{display:block;font-size:13px;color:#a4abbb;margin:12px 0 4px}
  input{font:inherit;padding:9px 11px;border-radius:9px;border:1px solid #333b49;background:#0f1218;color:#e7e9ee;width:100%;box-sizing:border-box}
  button{font:inherit;padding:9px 14px;border-radius:9px;border:0;background:#5b8cff;color:#fff;font-weight:600;cursor:pointer;margin-top:16px}
  button.link{background:none;color:#9db4ff;padding:0;margin:0;font-weight:400}
  .err{margin-top:12px;font-size:14px;color:#ff9d9d;min-height:18px}
  .muted{color:#8b93a7;font-size:13px;margin-top:14px}
  .row{font-size:15px;margin:6px 0}
  .row b{color:#c8cee0;font-weight:600}
  a{color:#9db4ff}
</style></head>
<body><div class="wrap">
  <nav>${nav}</nav>
  ${bodyHtml}
</div></body></html>`;
}

module.exports = { page, escapeHtml };
