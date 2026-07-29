const { page, escapeHtml } = require('./layout');

function signup({ error, values } = {}) {
  const v = values || {};
  const body = `
  <h1>Create your account</h1>
  <p class="sub">Sign up to get your private profile.</p>
  <div class="card">
    <form method="post" action="/signup">
      <label for="name">Name</label>
      <input id="name" name="name" value="${escapeHtml(v.name)}" />
      <label for="email">Email</label>
      <input id="email" name="email" type="email" value="${escapeHtml(v.email)}" placeholder="you@example.com" />
      <label for="password">Password</label>
      <input id="password" name="password" type="password" placeholder="at least 8 characters" />
      ${error ? `<div class="err">⚠ ${escapeHtml(error)}</div>` : ''}
      <button type="submit">Sign up</button>
    </form>
    <p class="muted">Already have an account? <a href="/login">Log in</a></p>
  </div>`;
  return page('Sign up — SnapCaption', body);
}

function login({ error, values } = {}) {
  const v = values || {};
  const body = `
  <h1>Log in</h1>
  <p class="sub">Welcome back.</p>
  <div class="card">
    <form method="post" action="/login">
      <label for="email">Email</label>
      <input id="email" name="email" type="email" value="${escapeHtml(v.email)}" placeholder="you@example.com" />
      <label for="password">Password</label>
      <input id="password" name="password" type="password" />
      ${error ? `<div class="err">⚠ ${escapeHtml(error)}</div>` : ''}
      <button type="submit">Log in</button>
    </form>
    <p class="muted">New here? <a href="/signup">Create an account</a></p>
  </div>`;
  return page('Log in — SnapCaption', body);
}

function profile({ user, error, saved } = {}) {
  const body = `
  <h1>Your profile</h1>
  <p class="sub">Only you can see and edit this page.</p>
  <div class="card">
    <h3>Edit details</h3>
    <form method="post" action="/profile">
      <label for="name">Name</label>
      <input id="name" name="name" value="${escapeHtml(user.name)}" />
      <label for="email">Email</label>
      <input id="email" name="email" type="email" value="${escapeHtml(user.email)}" />
      ${error ? `<div class="err">⚠ ${escapeHtml(error)}</div>` : ''}
      ${saved ? `<div class="err" style="color:#9fe8bf">Saved ✓</div>` : ''}
      <button type="submit">Save changes</button>
    </form>
  </div>`;
  return page('Profile — SnapCaption', body, { user });
}

module.exports = { signup, login, profile };
