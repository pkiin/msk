const express = require('express');
const store = require('../lib/store');
const router = express.Router();

router.get('/api/profiles', (req, res) => {
  res.json({ profiles: store.listProfiles() });
});

router.get('/api/profiles/:slug', (req, res) => {
  const profile = store.getProfile(req.params.slug);
  if (!profile) {
    return res.status(404).json({ error: 'not found' });
  }
  res.json({ profile });
});

module.exports = router;
