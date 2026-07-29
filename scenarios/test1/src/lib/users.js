// In-memory user + session store. Stands in for the Postgres/Supabase table a
// real deploy would use. Passwords are never stored in plaintext — we keep a
// scrypt hash with a per-user random salt.
const crypto = require('crypto');

const usersByEmail = new Map(); // email(lowercased) -> user
const usersById = new Map();    // id -> user
const sessions = new Map();     // token -> { userId, at }

function normalizeEmail(email) {
  return String(email || '').trim().toLowerCase();
}

function hashPassword(password, salt = crypto.randomBytes(16).toString('hex')) {
  const derived = crypto.scryptSync(String(password), salt, 64).toString('hex');
  return `${salt}:${derived}`;
}

function verifyPassword(password, stored) {
  const [salt, expected] = String(stored).split(':');
  if (!salt || !expected) return false;
  const derived = crypto.scryptSync(String(password), salt, 64).toString('hex');
  const a = Buffer.from(derived, 'hex');
  const b = Buffer.from(expected, 'hex');
  return a.length === b.length && crypto.timingSafeEqual(a, b);
}

function createUser({ email, password, name }) {
  const normalized = normalizeEmail(email);
  if (usersByEmail.has(normalized)) {
    const err = new Error('email already registered');
    err.code = 'EMAIL_TAKEN';
    throw err;
  }
  const user = {
    id: crypto.randomUUID(),
    email: normalized,
    name: String(name || '').trim(),
    passwordHash: hashPassword(password),
    at: Date.now(),
  };
  usersByEmail.set(normalized, user);
  usersById.set(user.id, user);
  return user;
}

function authenticate(email, password) {
  const user = usersByEmail.get(normalizeEmail(email));
  if (!user) return null;
  return verifyPassword(password, user.passwordHash) ? user : null;
}

function getUserById(id) {
  return usersById.get(id) || null;
}

function updateProfile(id, { name, email }) {
  const user = usersById.get(id);
  if (!user) return null;
  const normalized = normalizeEmail(email);
  const existing = usersByEmail.get(normalized);
  if (existing && existing.id !== id) {
    const err = new Error('email already registered');
    err.code = 'EMAIL_TAKEN';
    throw err;
  }
  if (normalized !== user.email) {
    usersByEmail.delete(user.email);
    user.email = normalized;
    usersByEmail.set(normalized, user);
  }
  user.name = String(name || '').trim();
  return user;
}

// --- sessions ---
function createSession(userId) {
  const token = crypto.randomBytes(32).toString('hex');
  sessions.set(token, { userId, at: Date.now() });
  return token;
}

function getSession(token) {
  const session = token && sessions.get(token);
  if (!session) return null;
  return getUserById(session.userId);
}

function destroySession(token) {
  if (token) sessions.delete(token);
}

module.exports = {
  normalizeEmail,
  createUser,
  authenticate,
  getUserById,
  updateProfile,
  createSession,
  getSession,
  destroySession,
};
