const express = require('express');
const health = require('./routes/health');
const waitlist = require('./routes/waitlist');
const admin = require('./routes/admin');
const landing = require('./views/landing');

// Factory so tests can mount the app without binding a port.
function createApp() {
  const app = express();
  app.use(express.json());
  app.get('/', (req, res) => {
    res.type('html').send(landing());
  });
  app.use(health);
  app.use(waitlist);
  app.use(admin);
  return app;
}

module.exports = { createApp };
