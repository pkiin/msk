const express = require('express');
const health = require('./routes/health');
const waitlist = require('./routes/waitlist');
const auth = require('./routes/auth');
const profile = require('./routes/profile');
const { attachUser } = require('./lib/session-middleware');
const landing = require('./views/landing');

// Factory so tests can mount the app without binding a port.
function createApp() {
  const app = express();
  app.use(express.json());
  app.use(express.urlencoded({ extended: false })); // HTML form posts
  app.use(attachUser); // req.user from the session cookie (null if none)

  // Public homepage — unchanged.
  app.get('/', (req, res) => {
    res.type('html').send(landing());
  });

  app.use(health);
  app.use(waitlist);
  app.use(auth);
  app.use(profile);
  return app;
}

module.exports = { createApp };
