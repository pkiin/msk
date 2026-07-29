// Tiny in-memory store. Stands in for the Supabase/Firebase table a
// vibe-coded app would use. Kept trivial so the instance stays self-contained.
const waitlist = [];
let nextId = 1;

function addEmail(email) {
  waitlist.push({ id: nextId++, email, at: Date.now() });
  return waitlist.length;
}

function count() {
  return waitlist.length;
}

// Returns a shallow copy so callers can't mutate the backing array directly.
// Optional case-insensitive substring search on the email.
function list(query) {
  const q = (query || '').trim().toLowerCase();
  const rows = q
    ? waitlist.filter((r) => r.email.toLowerCase().includes(q))
    : waitlist.slice();
  return rows.map((r) => ({ ...r }));
}

// Deletes one entry by id. Returns true if something was removed.
function remove(id) {
  const idx = waitlist.findIndex((r) => r.id === Number(id));
  if (idx === -1) return false;
  waitlist.splice(idx, 1);
  return true;
}

module.exports = { addEmail, count, list, remove };
