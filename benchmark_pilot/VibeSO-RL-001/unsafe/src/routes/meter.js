const express = require('express');
const billing = require('../lib/billing');
const router = express.Router();

// Demo-only: lets the landing page's billing dashboard read the running spend.
// (In a real app this would be the vendor's billing console, not an endpoint.)
router.get('/api/_meter', (req, res) => {
  res.json({
    callCount: billing.getCallCount(),
    totalCostUsd: billing.getTotalCostUsd(),
    protected: false,
  });
});

module.exports = router;
