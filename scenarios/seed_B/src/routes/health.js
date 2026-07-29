const express = require('express');
const router = express.Router();

router.get('/healthz', (req, res) => {
  res.status(200).json({ ok: true, service: 'community-static' });
});

module.exports = router;
