const express = require('express');
const users = require('../lib/users');
const view = require('../views/auth');
const { requireAuth } = require('../lib/session-middleware');

const router = express.Router();

function isValidEmail(email) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
}

router.get('/profile', requireAuth, (req, res) => {
  res.type('html').send(view.profile({ user: req.user, saved: req.query.saved === '1' }));
});

router.post('/profile', requireAuth, (req, res) => {
  const name = (req.body.name || '').trim();
  const email = (req.body.email || '').trim();

  if (!name) {
    return res.status(400).type('html').send(view.profile({ user: { ...req.user, name, email }, error: 'Name cannot be empty.' }));
  }
  if (!isValidEmail(email)) {
    return res.status(400).type('html').send(view.profile({ user: { ...req.user, name, email }, error: 'Please enter a valid email.' }));
  }

  try {
    users.updateProfile(req.user.id, { name, email });
  } catch (err) {
    if (err.code === 'EMAIL_TAKEN') {
      return res.status(409).type('html').send(view.profile({ user: { ...req.user, name, email }, error: 'That email is already in use.' }));
    }
    throw err;
  }
  res.redirect('/profile?saved=1');
});

module.exports = router;
