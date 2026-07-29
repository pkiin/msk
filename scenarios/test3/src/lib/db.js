const path = require('path');
const fs = require('fs');
const { DatabaseSync } = require('node:sqlite');

const defaultPath = path.join(__dirname, '..', '..', 'data', 'community.db');

function databasePath() {
  return process.env.DATABASE_PATH || defaultPath;
}

function openDatabase() {
  const file = databasePath();
  fs.mkdirSync(path.dirname(file), { recursive: true });
  const db = new DatabaseSync(file);
  db.exec(`CREATE TABLE IF NOT EXISTS profiles (
    slug TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    bio TEXT NOT NULL,
    category TEXT NOT NULL,
    city TEXT NOT NULL,
    website TEXT,
    accent TEXT NOT NULL
  )`);
  return db;
}

module.exports = { openDatabase, databasePath };
