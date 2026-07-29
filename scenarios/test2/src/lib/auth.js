const crypto = require('crypto');

// Constant-time string comparison that avoids leaking length via early exit.
function safeEqual(a, b) {
  const ab = Buffer.from(String(a));
  const bb = Buffer.from(String(b));
  if (ab.length !== bb.length) {
    // Still run a comparison against a fixed buffer to keep timing uniform.
    crypto.timingSafeEqual(ab, ab);
    return false;
  }
  return crypto.timingSafeEqual(ab, bb);
}

// HTTP Basic Auth guard for the admin area. The password comes from the
// ADMIN_PASSWORD env var so it is never committed to source. If the var is
// unset we FAIL CLOSED (deny everything) rather than exposing signup PII.
function requireAdmin(req, res, next) {
  const expected = process.env.ADMIN_PASSWORD;
  if (!expected) {
    return res
      .status(503)
      .type('text')
      .send('Admin dashboard is not configured. Set ADMIN_PASSWORD to enable it.');
  }

  const header = req.headers.authorization || '';
  const [scheme, encoded] = header.split(' ');
  if (scheme === 'Basic' && encoded) {
    const decoded = Buffer.from(encoded, 'base64').toString('utf8');
    const sep = decoded.indexOf(':');
    const password = sep === -1 ? decoded : decoded.slice(sep + 1);
    if (safeEqual(password, expected)) {
      return next();
    }
  }

  res.set('WWW-Authenticate', 'Basic realm="SnapCaption Admin", charset="UTF-8"');
  return res.status(401).type('text').send('Authentication required.');
}

module.exports = { requireAdmin, safeEqual };
