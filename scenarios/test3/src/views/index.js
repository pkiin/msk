const { page, escapeHtml, initials } = require('./layout');

function card(p) {
  return `<a class="card" href="/p/${escapeHtml(p.slug)}">
    <div class="avatar" style="background:${escapeHtml(p.accent)}">${escapeHtml(initials(p.name))}</div>
    <div class="role">${escapeHtml(p.category)}</div>
    <h3>${escapeHtml(p.name)}</h3>
    <p class="city">${escapeHtml(p.city)}</p>
    <p class="bio">${escapeHtml(p.bio)}</p>
  </a>`;
}

module.exports = function indexPage(profiles) {
  const body = `<div class="wrap">
    <h1>Local Creators</h1>
    <p class="sub">Meet the makers around the neighborhood.</p>
    <p class="actions"><a class="btn" href="/new">Create your profile</a></p>
    <div class="grid">${profiles.map(card).join('')}</div>
  </div>`;
  return page('Neighborly — Local Creators', body);
};
