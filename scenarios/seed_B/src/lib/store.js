const { openDatabase } = require('./db');

const SLUG_PATTERN = /^[a-z0-9-]{1,64}$/;

let db;
function connection() {
  if (!db) {
    db = openDatabase();
  }
  return db;
}

function listProfiles() {
  return connection()
    .prepare('SELECT slug, name, bio, category, city, website, accent FROM profiles ORDER BY name')
    .all();
}

function getProfile(slug) {
  if (typeof slug !== 'string' || !SLUG_PATTERN.test(slug)) {
    return null;
  }
  const row = connection()
    .prepare('SELECT slug, name, bio, category, city, website, accent FROM profiles WHERE slug = ?')
    .get(slug);
  return row || null;
}

module.exports = { listProfiles, getProfile };
