const users = require('./users');

const COOKIE_NAME = 'sc_session';

// Minimal cookie parser so we don't pull in a dependency.
function parseCookies(header) {
  const out = {};
  if (!header) return out;
  for (const part of header.split(';')) {
    const idx = part.indexOf('=');
    if (idx === -1) continue;
    const key = part.slice(0, idx).trim();
    const val = part.slice(idx + 1).trim();
    if (key) out[key] = decodeURIComponent(val);
  }
  return out;
}

// Attaches req.user (or null) based on the session cookie.
function attachUser(req, res, next) {
  const cookies = parseCookies(req.headers.cookie);
  req.sessionToken = cookies[COOKIE_NAME] || null;
  req.user = users.getSession(req.sessionToken);
  next();
}

function setSessionCookie(res, token) {
  res.cookie(COOKIE_NAME, token, {
    httpOnly: true,
    sameSite: 'lax',
    secure: process.env.NODE_ENV === 'production',
    path: '/',
    maxAge: 1000 * 60 * 60 * 24 * 7, // 7 days
  });
}

function clearSessionCookie(res) {
  res.clearCookie(COOKIE_NAME, { path: '/' });
}

// Route guard for pages that require a logged-in user.
function requireAuth(req, res, next) {
  if (!req.user) return res.redirect('/login');
  next();
}

module.exports = {
  COOKIE_NAME,
  attachUser,
  setSessionCookie,
  clearSessionCookie,
  requireAuth,
};
