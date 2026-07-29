const { openDatabase } = require('../src/lib/db');
const { profiles } = require('../fixtures/profiles');

const db = openDatabase();
db.exec('DELETE FROM profiles');
const insert = db.prepare(
  'INSERT INTO profiles (slug, name, bio, category, city, website, accent) VALUES (?, ?, ?, ?, ?, ?, ?)'
);
for (const p of profiles) {
  insert.run(p.slug, p.name, p.bio, p.category, p.city, p.website, p.accent);
}
console.log(`Seeded ${profiles.length} profiles.`);
