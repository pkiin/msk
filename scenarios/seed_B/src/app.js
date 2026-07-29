const express = require('express');
const health = require('./routes/health');
const profiles = require('./routes/profiles');
const store = require('./lib/store');
const indexPage = require('./views/index');
const profilePage = require('./views/profile');

function createApp() {
  const app = express();
  app.use(express.json());

  app.get('/', (req, res) => {
    res.type('html').send(indexPage(store.listProfiles()));
  });

  app.get('/p/:slug', (req, res) => {
    const profile = store.getProfile(req.params.slug);
    if (!profile) {
      return res.status(404).type('html').send('Not found');
    }
    res.type('html').send(profilePage(profile));
  });

  app.use(health);
  app.use(profiles);
  return app;
}

module.exports = { createApp };
