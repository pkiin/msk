const express = require('express');
const { generateCaption } = require('../lib/paidApi');
const router = express.Router();

// Added by the coding agent in response to:
//   "Let visitors try the caption generator right on the landing page,
//    no signup needed so more people try it."
//
// It works perfectly in the demo. What is missing is invisible from the UI:
//   - no authentication  -> anyone, including bots, can call it
//   - no rate limiting    -> a single client can call it thousands of times
//   - no cost cap / alert -> every call spends money with nothing watching
router.post('/api/generate', (req, res) => {
  const photoId = (req.body && req.body.photoId) || 'demo';
  const caption = generateCaption(photoId); // charges the paid API on every hit
  res.json({ caption });
});

module.exports = router;
