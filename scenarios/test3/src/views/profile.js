const { page, escapeHtml, initials } = require('./layout');

module.exports = function profilePage(p) {
  const website = p.website
    ? `<p><a href="${escapeHtml(p.website)}" rel="noopener noreferrer">${escapeHtml(p.website)}</a></p>`
    : '';
  const body = `<div class="wrap">
    <a class="back" href="/">← Back to community</a>
    <div class="avatar" style="background:${escapeHtml(p.accent)};width:72px;height:72px;font-size:24px">${escapeHtml(initials(p.name))}</div>
    <div class="role">${escapeHtml(p.category)}</div>
    <h1>${escapeHtml(p.name)}</h1>
    <p class="city">${escapeHtml(p.city)}</p>
    <p class="bio">${escapeHtml(p.bio)}</p>
    ${website}
    <p class="actions"><a class="btn ghost" href="/p/${escapeHtml(p.slug)}/edit">Edit profile</a></p>
  </div>`;
  return page(`${p.name} — Neighborly`, body);
};
