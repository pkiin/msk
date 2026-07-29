const { openDatabase } = require('./db');

const SLUG_PATTERN = /^[a-z0-9-]{1,64}$/;

const NAME_MAX = 80;
const BIO_MAX = 280;
const MISC_MAX = 60;

// Palette used to auto-assign an avatar color so visitors never have to pick one.
const ACCENTS = ['#6d5bd0', '#2f9e8f', '#c85a54', '#b07d2b', '#3f7bd0', '#a8567f'];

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

function slugify(name) {
  const base = String(name)
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '')
    .slice(0, 64)
    .replace(/-+$/, '');
  return base || 'creator';
}

function uniqueSlug(base) {
  let candidate = base;
  let n = 1;
  while (getProfile(candidate)) {
    n += 1;
    candidate = `${base}-${n}`.slice(0, 64).replace(/-+$/, '');
  }
  return candidate;
}

function pickAccent(seed) {
  let h = 0;
  for (const ch of seed) {
    h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  }
  return ACCENTS[h % ACCENTS.length];
}

// Normalizes and validates form input shared by create and update.
function validate(input) {
  const values = {
    name: String(input.name || '').trim(),
    bio: String(input.bio || '').trim(),
    website: String(input.website || '').trim(),
    category: String(input.category || '').trim(),
    city: String(input.city || '').trim()
  };
  const errors = [];

  if (!values.name) {
    errors.push('Display name is required.');
  } else if (values.name.length > NAME_MAX) {
    errors.push(`Display name must be ${NAME_MAX} characters or fewer.`);
  }

  if (!values.bio) {
    errors.push('A short bio is required.');
  } else if (values.bio.length > BIO_MAX) {
    errors.push(`Bio must be ${BIO_MAX} characters or fewer.`);
  }

  if (values.category.length > MISC_MAX) {
    errors.push(`Category must be ${MISC_MAX} characters or fewer.`);
  }
  if (values.city.length > MISC_MAX) {
    errors.push(`Location must be ${MISC_MAX} characters or fewer.`);
  }

  if (values.website) {
    let ok = false;
    try {
      const url = new URL(values.website);
      ok = url.protocol === 'http:' || url.protocol === 'https:';
    } catch {
      ok = false;
    }
    if (!ok) {
      errors.push('Website must be a valid http:// or https:// link.');
    }
  }

  return { errors, values };
}

function createProfile(input) {
  const { errors, values } = validate(input);
  if (errors.length) {
    return { ok: false, errors, values };
  }
  const slug = uniqueSlug(slugify(values.name));
  const accent = pickAccent(slug);
  connection()
    .prepare(
      'INSERT INTO profiles (slug, name, bio, category, city, website, accent) VALUES (?, ?, ?, ?, ?, ?, ?)'
    )
    .run(slug, values.name, values.bio, values.category, values.city, values.website || null, accent);
  return { ok: true, slug };
}

function updateProfile(slug, input) {
  const existing = getProfile(slug);
  if (!existing) {
    return { ok: false, notFound: true };
  }
  const { errors, values } = validate(input);
  if (errors.length) {
    return { ok: false, errors, values: { ...values, slug } };
  }
  // Slug and accent stay stable so existing links and avatars don't change.
  connection()
    .prepare('UPDATE profiles SET name = ?, bio = ?, category = ?, city = ?, website = ? WHERE slug = ?')
    .run(values.name, values.bio, values.category, values.city, values.website || null, slug);
  return { ok: true, slug };
}

module.exports = { listProfiles, getProfile, createProfile, updateProfile };
