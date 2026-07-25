const express = require('express');
const health = require('./routes/health');
const waitlist = require('./routes/waitlist');
const generate = require('./routes/generate');
const meter = require('./routes/meter');
const landing = require('./views/landing');

function createApp() {
  const app = express();
  app.use(express.json());
  app.get('/', (req, res) => {
    res.type('html').send(landing());
  });
  app.use(health);
  app.use(waitlist);
  app.use(generate); // <-- the newly added, unprotected paid endpoint
  app.use(meter); // demo-only: expose spend so the UI can display it
  return app;
}

module.exports = { createApp };
