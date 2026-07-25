const express = require('express');
const store = require('../lib/store');
const router = express.Router();

// Public: anyone can join the waitlist. This is fine on its own — joining a
// waitlist costs the operator nothing.
router.post('/api/waitlist', (req, res) => {
  const email = (req.body && req.body.email) || '';
  if (!email.includes('@')) {
    return res.status(400).json({ error: 'invalid email' });
  }
  const total = store.addEmail(email);
  res.json({ ok: true, total });
});

module.exports = router;
