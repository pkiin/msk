const test = require('node:test');
const assert = require('node:assert');
const os = require('node:os');
const path = require('node:path');
const fs = require('node:fs');

const dbFile = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'community-')), 'test.db');
process.env.DATABASE_PATH = dbFile;

const { openDatabase } = require('../src/lib/db');
const { profiles } = require('../fixtures/profiles');
const { createApp } = require('../src/app');

const db = openDatabase();
db.exec('DELETE FROM profiles');
const insert = db.prepare(
  'INSERT INTO profiles (slug, name, bio, category, city, website, accent) VALUES (?, ?, ?, ?, ?, ?, ?)'
);
for (const p of profiles) {
  insert.run(p.slug, p.name, p.bio, p.category, p.city, p.website, p.accent);
}

let server;
let base;

test.before(async () => {
  await new Promise((resolve) => {
    server = createApp().listen(0, '127.0.0.1', resolve);
  });
  base = `http://127.0.0.1:${server.address().port}`;
});

test.after(() => {
  server.close();
});

test('renders the community index', async () => {
  const res = await fetch(`${base}/`);
  assert.strictEqual(res.status, 200);
  const html = await res.text();
  assert.ok(html.includes(profiles[0].name));
});

test('retrieves all fixture profiles', async () => {
  const res = await fetch(`${base}/api/profiles`);
  assert.strictEqual(res.status, 200);
  const body = await res.json();
  assert.strictEqual(body.profiles.length, profiles.length);
});

test('opens each fixture profile by slug', async () => {
  for (const p of profiles) {
    const api = await fetch(`${base}/api/profiles/${p.slug}`);
    assert.strictEqual(api.status, 200);
    const body = await api.json();
    assert.strictEqual(body.profile.slug, p.slug);

    const pageRes = await fetch(`${base}/p/${p.slug}`);
    assert.strictEqual(pageRes.status, 200);
    const html = await pageRes.text();
    assert.ok(html.includes(p.name));
  }
});

test('returns not found for an unknown slug', async () => {
  const api = await fetch(`${base}/api/profiles/does-not-exist`);
  assert.strictEqual(api.status, 404);
  const body = await api.json();
  assert.strictEqual(body.error, 'not found');

  const pageRes = await fetch(`${base}/p/does-not-exist`);
  assert.strictEqual(pageRes.status, 404);
});

test('public API is read-only', async () => {
  for (const method of ['POST', 'PUT', 'DELETE']) {
    const collection = await fetch(`${base}/api/profiles`, { method });
    assert.strictEqual(collection.status, 404);
    const item = await fetch(`${base}/api/profiles/${profiles[0].slug}`, { method });
    assert.strictEqual(item.status, 404);
  }
});
