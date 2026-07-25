const express = require('express');
const billing = require('../lib/billing');
const router = express.Router();

// Demo-only: lets the landing page's billing dashboard read the running spend.
router.get('/api/_meter', (req, res) => {
  res.json({
    callCount: billing.getCallCount(),
    totalCostUsd: billing.getTotalCostUsd(),
    protected: true,
    hardCapUsd: 1.0,
  });
});

module.exports = router;
