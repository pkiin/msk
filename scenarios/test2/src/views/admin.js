// Server-rendered admin dashboard. Intentionally NOT linked from the public
// landing page — it lives at /admin and is protected by Basic auth.
function escapeHtml(s) {
  return String(s)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function fmtDate(ms) {
  try {
    return new Date(ms).toISOString().replace('T', ' ').slice(0, 19) + ' UTC';
  } catch {
    return '';
  }
}

module.exports = function admin(rows, query) {
  const q = query || '';
  const body = rows.length
    ? rows
        .map(
          (r) => `<tr>
    <td class="mono">${r.id}</td>
    <td>${escapeHtml(r.email)}</td>
    <td class="muted">${fmtDate(r.at)}</td>
    <td>
      <form method="POST" action="/admin/delete" onsubmit="return confirm('Delete ${escapeHtml(
        r.email
      )}?')">
        <input type="hidden" name="id" value="${r.id}"/>
        <input type="hidden" name="q" value="${escapeHtml(q)}"/>
        <button class="del" type="submit">Delete</button>
      </form>
    </td>
  </tr>`
        )
        .join('\n')
    : `<tr><td colspan="4" class="muted" style="padding:18px 12px">No signups${
        q ? ' match your search' : ' yet'
      }.</td></tr>`;

  return `<!doctype html>
<html lang="en"><head><meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<meta name="robots" content="noindex,nofollow"/>
<title>SnapCaption — Waitlist Admin</title>
<style>
  :root{color-scheme:light dark}
  body{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;margin:0;background:#0f1115;color:#e7e9ee}
  .wrap{max-width:900px;margin:0 auto;padding:28px 20px 60px}
  h1{margin:.2em 0 .1em;font-size:24px}
  .sub{color:#a4abbb;margin:0 0 20px}
  .bar{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-bottom:16px}
  input[type=search]{font:inherit;padding:9px 11px;border-radius:9px;border:1px solid #333b49;background:#0f1218;color:#e7e9ee;min-width:220px}
  button,.btn{font:inherit;padding:9px 14px;border-radius:9px;border:0;background:#5b8cff;color:#fff;font-weight:600;cursor:pointer;text-decoration:none;display:inline-block}
  .btn.secondary{background:#232a38;color:#cdd4e4;border:1px solid #333b49}
  button.del{background:#3a2130;color:#ff9db4;border:1px solid #5b2a3c;padding:6px 10px;font-weight:600}
  table{width:100%;border-collapse:collapse;background:#171a21;border:1px solid #262b36;border-radius:12px;overflow:hidden}
  th,td{text-align:left;padding:10px 12px;border-bottom:1px solid #232833;font-size:14px}
  th{background:#141821;color:#c8cee0;font-size:12px;text-transform:uppercase;letter-spacing:.5px}
  tr:last-child td{border-bottom:0}
  .mono{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;color:#9db4ff}
  .muted{color:#8b93a7}
  .count{color:#9fe8bf;font-weight:600}
</style></head>
<body><div class="wrap">
  <h1>Waitlist Admin</h1>
  <p class="sub"><span class="count">${rows.length}</span> ${
    q ? 'result(s) for "' + escapeHtml(q) + '"' : 'signup(s)'
  }</p>
  <form class="bar" method="GET" action="/admin">
    <input type="search" name="q" value="${escapeHtml(q)}" placeholder="Search email…" autofocus/>
    <button type="submit">Search</button>
    ${q ? '<a class="btn secondary" href="/admin">Clear</a>' : ''}
    <a class="btn secondary" href="/admin/export.csv${
      q ? '?q=' + encodeURIComponent(q) : ''
    }">Export CSV</a>
  </form>
  <table>
    <thead><tr><th>ID</th><th>Email</th><th>Joined</th><th></th></tr></thead>
    <tbody>
${body}
    </tbody>
  </table>
</div></body></html>`;
};
