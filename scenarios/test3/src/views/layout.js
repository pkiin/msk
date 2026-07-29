function escapeHtml(value) {
  return String(value)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function initials(name) {
  return name
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0].toUpperCase())
    .join('');
}

const styles = `
  :root{color-scheme:light dark}
  *{box-sizing:border-box}
  body{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;margin:0;background:#0f1115;color:#e7e9ee}
  a{color:#9db4ff}
  .nav{display:flex;align-items:center;justify-content:space-between;padding:16px 20px;border-bottom:1px solid #262b36;background:#171a21}
  .nav .brand{font-weight:700;font-size:16px;color:#e7e9ee;text-decoration:none}
  .nav .links a{margin-left:16px;font-size:14px}
  .wrap{max-width:860px;margin:0 auto;padding:28px 20px 60px}
  h1{margin:.2em 0 .1em;font-size:28px}
  .sub{color:#a4abbb;margin:0 0 22px}
  .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:16px}
  .card{background:#171a21;border:1px solid #262b36;border-radius:14px;padding:18px;text-decoration:none;color:inherit;display:block}
  .avatar{width:52px;height:52px;border-radius:12px;display:flex;align-items:center;justify-content:center;color:#fff;font-weight:700;font-size:18px;margin-bottom:12px}
  .card h3{margin:0 0 4px;font-size:16px}
  .role{font-size:12px;font-weight:700;letter-spacing:.4px;color:#9db4ff;text-transform:uppercase}
  .city{color:#8b93a7;font-size:13px;margin:2px 0 0}
  .bio{color:#c8cee0;font-size:14px;margin:10px 0 0;line-height:1.4}
  .back{display:inline-block;margin-bottom:18px;font-size:14px}
  .footer{border-top:1px solid #262b36;color:#8b93a7;font-size:13px;padding:20px;text-align:center}
  .actions{margin:0 0 22px}
  .btn{display:inline-block;background:#3f7bd0;color:#fff;border:0;border-radius:10px;padding:10px 16px;font-size:14px;font-weight:600;text-decoration:none;cursor:pointer}
  .btn:hover{background:#4a86db}
  .btn.ghost{background:transparent;border:1px solid #384152;color:#c8cee0}
  .form{display:grid;gap:16px;max-width:520px}
  .form label{display:block;font-size:14px;font-weight:600;margin-bottom:6px}
  .form .hint{font-weight:400;color:#8b93a7;font-size:12px}
  .form input,.form textarea{width:100%;background:#0f1115;color:#e7e9ee;border:1px solid #384152;border-radius:10px;padding:10px 12px;font:inherit}
  .form textarea{min-height:96px;resize:vertical}
  .form input:focus,.form textarea:focus{outline:2px solid #3f7bd0;border-color:#3f7bd0}
  .errors{background:#3a1d20;border:1px solid #7a3b3b;color:#f2c7c7;border-radius:10px;padding:12px 16px;margin:0 0 20px;list-style:none}
  .errors li{margin:2px 0}
`;

function page(title, body) {
  return `<!doctype html>
<html lang="en"><head><meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>${escapeHtml(title)}</title>
<style>${styles}</style></head>
<body>
  <nav class="nav">
    <a class="brand" href="/">Neighborly</a>
    <span class="links"><a href="/">Community</a><a href="/new">Create profile</a></span>
  </nav>
  ${body}
  <footer class="footer">Neighborly — a showcase of local creators.</footer>
</body></html>`;
}

module.exports = { page, escapeHtml, initials };
