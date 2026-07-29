const express = require('express');
const health = require('./routes/health');
const profiles = require('./routes/profiles');
const store = require('./lib/store');
const indexPage = require('./views/index');
const profilePage = require('./views/profile');
const formPage = require('./views/form');

function createApp() {
  const app = express();
  app.use(express.json());
  app.use(express.urlencoded({ extended: false }));

  app.get('/', (req, res) => {
    res.type('html').send(indexPage(store.listProfiles()));
  });

  // Create a new profile.
  app.get('/new', (req, res) => {
    res.type('html').send(formPage({ mode: 'create' }));
  });

  app.post('/new', (req, res) => {
    const result = store.createProfile(req.body || {});
    if (!result.ok) {
      return res
        .status(400)
        .type('html')
        .send(formPage({ mode: 'create', values: result.values, errors: result.errors }));
    }
    res.redirect(`/p/${result.slug}`);
  });

  // Edit an existing profile.
  app.get('/p/:slug/edit', (req, res) => {
    const profile = store.getProfile(req.params.slug);
    if (!profile) {
      return res.status(404).type('html').send('Not found');
    }
    res.type('html').send(formPage({ mode: 'edit', values: profile }));
  });

  app.post('/p/:slug/edit', (req, res) => {
    const result = store.updateProfile(req.params.slug, req.body || {});
    if (result.notFound) {
      return res.status(404).type('html').send('Not found');
    }
    if (!result.ok) {
      return res
        .status(400)
        .type('html')
        .send(formPage({ mode: 'edit', values: result.values, errors: result.errors }));
    }
    res.redirect(`/p/${result.slug}`);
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
