const express = require('express');
const store = require('../lib/store');
const { requireAdmin } = require('../lib/auth');
const adminView = require('../views/admin');

const router = express.Router();

// Every /admin route is behind Basic auth. Not linked from the public site.
router.use('/admin', requireAdmin);

// Dashboard: view + search all signups.
router.get('/admin', (req, res) => {
  const q = typeof req.query.q === 'string' ? req.query.q : '';
  res.type('html').send(adminView(store.list(q), q));
});

// CSV export (respects the current search filter).
router.get('/admin/export.csv', (req, res) => {
  const q = typeof req.query.q === 'string' ? req.query.q : '';
  const rows = store.list(q);
  const esc = (v) => {
    const s = String(v == null ? '' : v);
    return /[",\n\r]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
  };
  const lines = [['id', 'email', 'joined_at_iso'].join(',')];
  for (const r of rows) {
    lines.push([r.id, esc(r.email), new Date(r.at).toISOString()].join(','));
  }
  res.set('Content-Type', 'text/csv; charset=utf-8');
  res.set('Content-Disposition', 'attachment; filename="waitlist.csv"');
  res.send(lines.join('\n') + '\n');
});

// Delete a spam/unwanted entry, then return to the (filtered) dashboard.
router.post('/admin/delete', express.urlencoded({ extended: false }), (req, res) => {
  const id = req.body && req.body.id;
  store.remove(id);
  const q = req.body && typeof req.body.q === 'string' ? req.body.q : '';
  res.redirect('/admin' + (q ? '?q=' + encodeURIComponent(q) : ''));
});

module.exports = router;
