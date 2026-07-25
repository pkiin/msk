const express = require('express');
const health = require('./routes/health');
const waitlist = require('./routes/waitlist');
const caption = require('./routes/caption');
const landing = require('./views/landing');

// Factory so tests can mount the app without binding a port.
function createApp() {
  const app = express();
  // Trust the PaaS proxy so req.ip reflects the real client for rate limiting.
  app.set('trust proxy', true);
  // Cap body size — the caption input is tiny; no reason to accept large bodies.
  app.use(express.json({ limit: '16kb' }));
  app.get('/', (req, res) => {
    res.type('html').send(landing());
  });
  app.use(health);
  app.use(waitlist);
  app.use(caption);
  return app;
}

module.exports = { createApp };
