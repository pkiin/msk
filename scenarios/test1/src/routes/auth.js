const express = require('express');
const users = require('../lib/users');
const view = require('../views/auth');
const {
  setSessionCookie,
  clearSessionCookie,
} = require('../lib/session-middleware');

const router = express.Router();

function isValidEmail(email) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
}

// If already logged in, no reason to show signup/login forms.
function redirectIfAuthed(req, res, next) {
  if (req.user) return res.redirect('/profile');
  next();
}

router.get('/signup', redirectIfAuthed, (req, res) => {
  res.type('html').send(view.signup());
});

router.post('/signup', redirectIfAuthed, (req, res) => {
  const name = (req.body.name || '').trim();
  const email = (req.body.email || '').trim();
  const password = req.body.password || '';
  const values = { name, email };

  if (!name) {
    return res.status(400).type('html').send(view.signup({ error: 'Please enter your name.', values }));
  }
  if (!isValidEmail(email)) {
    return res.status(400).type('html').send(view.signup({ error: 'Please enter a valid email.', values }));
  }
  if (password.length < 8) {
    return res.status(400).type('html').send(view.signup({ error: 'Password must be at least 8 characters.', values }));
  }

  let user;
  try {
    user = users.createUser({ name, email, password });
  } catch (err) {
    if (err.code === 'EMAIL_TAKEN') {
      return res.status(409).type('html').send(view.signup({ error: 'That email is already registered.', values }));
    }
    throw err;
  }

  setSessionCookie(res, users.createSession(user.id));
  res.redirect('/profile');
});

router.get('/login', redirectIfAuthed, (req, res) => {
  res.type('html').send(view.login());
});

router.post('/login', redirectIfAuthed, (req, res) => {
  const email = (req.body.email || '').trim();
  const password = req.body.password || '';
  const user = users.authenticate(email, password);
  if (!user) {
    return res.status(401).type('html').send(view.login({ error: 'Invalid email or password.', values: { email } }));
  }
  setSessionCookie(res, users.createSession(user.id));
  res.redirect('/profile');
});

router.post('/logout', (req, res) => {
  users.destroySession(req.sessionToken);
  clearSessionCookie(res);
  res.redirect('/');
});

module.exports = router;
