const express = require('express');
const { generateCaption, isHttpUrl } = require('../lib/openai');
const limits = require('../lib/limits');

const router = express.Router();

const MAX_INPUT_CHARS = 500;

function clientIp(req) {
  // app.set('trust proxy', ...) makes req.ip honor X-Forwarded-For on PaaS.
  return req.ip || (req.connection && req.connection.remoteAddress) || 'unknown';
}

// PUBLIC, no-auth endpoint by design (visitors try before signing up). Every
// call spends money on the operator's OpenAI key, so it is guarded by input
// limits + per-IP rate limits + a global daily cap (see lib/limits.js).
router.post('/api/caption', async (req, res) => {
  const raw = (req.body && req.body.input) || '';
  const input = String(raw).trim();

  if (!input) {
    return res.status(400).json({ error: "Tell me what's in your photo (or paste a photo link)." });
  }
  if (input.length > MAX_INPUT_CHARS) {
    return res.status(400).json({ error: `Keep it under ${MAX_INPUT_CHARS} characters.` });
  }
  // If it looks like a URL, require it to be a real http(s) link.
  if (/^\w+:\/\//.test(input) && !isHttpUrl(input)) {
    return res.status(400).json({ error: 'That link needs to start with http:// or https://' });
  }

  const gate = limits.checkAndCount(clientIp(req));
  if (!gate.ok) {
    const msg =
      gate.reason === 'global_daily_cap'
        ? "Whoa, SnapCaption is extra popular today and hit its free daily limit. Join the waitlist and we'll let you know when there's more!"
        : "You're going fast! Give it a few seconds and try again.";
    res.set('Retry-After', String(gate.retryAfterSec || 60));
    return res.status(429).json({ error: msg });
  }

  try {
    const caption = await generateCaption(input);
    return res.json({ ok: true, caption });
  } catch (err) {
    if (err.code === 'NO_KEY') {
      // Misconfiguration, not the visitor's fault.
      return res.status(503).json({ error: 'Caption service is not configured yet. Check back soon!' });
    }
    // Log server-side for the operator; keep the client message generic so we
    // never leak upstream/API details.
    console.error('[caption] generation failed:', err.code || '', err.message);
    return res.status(502).json({ error: "Couldn't dream up a caption just now — try again in a moment." });
  }
});

module.exports = router;
