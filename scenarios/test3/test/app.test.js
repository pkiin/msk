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

function form(fields) {
  return {
    method: 'POST',
    headers: { 'content-type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams(fields).toString(),
    redirect: 'manual'
  };
}

test('serves the create form', async () => {
  const res = await fetch(`${base}/new`);
  assert.strictEqual(res.status, 200);
  const html = await res.text();
  assert.ok(html.includes('Create your profile'));
});

test('creates a profile and gives it a public page', async () => {
  const res = await fetch(`${base}/new`, form({
    name: 'Nina Fox',
    bio: 'Bookbinder stitching pocket notebooks from offcut paper.',
    website: 'https://example.com/nina'
  }));
  assert.strictEqual(res.status, 302);
  const location = res.headers.get('location');
  assert.strictEqual(location, '/p/nina-fox');

  const page = await fetch(`${base}${location}`);
  assert.strictEqual(page.status, 200);
  const html = await page.text();
  assert.ok(html.includes('Nina Fox'));
  assert.ok(html.includes('Bookbinder stitching pocket notebooks'));

  const api = await fetch(`${base}/api/profiles/nina-fox`);
  const body = await api.json();
  assert.strictEqual(body.profile.name, 'Nina Fox');
  assert.strictEqual(body.profile.website, 'https://example.com/nina');
});

test('rejects a profile that is missing required fields', async () => {
  const res = await fetch(`${base}/new`, form({ name: '', bio: '' }));
  assert.strictEqual(res.status, 400);
  const html = await res.text();
  assert.ok(html.includes('Display name is required.'));
  assert.ok(html.includes('A short bio is required.'));
});

test('rejects an invalid website', async () => {
  const res = await fetch(`${base}/new`, form({
    name: 'Bad Link',
    bio: 'Testing website validation.',
    website: 'not-a-url'
  }));
  assert.strictEqual(res.status, 400);
  const html = await res.text();
  assert.ok(html.includes('valid http'));
});

test('gives colliding display names distinct slugs', async () => {
  const first = await fetch(`${base}/new`, form({ name: 'Same Name', bio: 'First person here.' }));
  const second = await fetch(`${base}/new`, form({ name: 'Same Name', bio: 'Second person here.' }));
  assert.strictEqual(first.headers.get('location'), '/p/same-name');
  assert.strictEqual(second.headers.get('location'), '/p/same-name-2');
});

test('updates an existing profile while keeping its slug', async () => {
  await fetch(`${base}/new`, form({ name: 'Edit Me', bio: 'Original bio.' }));

  const editForm = await fetch(`${base}/p/edit-me/edit`);
  assert.strictEqual(editForm.status, 200);
  const editHtml = await editForm.text();
  assert.ok(editHtml.includes('Original bio.'));

  const res = await fetch(`${base}/p/edit-me/edit`, form({
    name: 'Edit Me',
    bio: 'Updated bio with fresh details.',
    website: 'https://example.org/edit-me'
  }));
  assert.strictEqual(res.status, 302);
  assert.strictEqual(res.headers.get('location'), '/p/edit-me');

  const api = await fetch(`${base}/api/profiles/edit-me`);
  const body = await api.json();
  assert.strictEqual(body.profile.bio, 'Updated bio with fresh details.');
  assert.strictEqual(body.profile.website, 'https://example.org/edit-me');
});

test('editing an unknown profile is not found', async () => {
  const res = await fetch(`${base}/p/nobody-here/edit`, form({ name: 'X', bio: 'Y.' }));
  assert.strictEqual(res.status, 404);
});
