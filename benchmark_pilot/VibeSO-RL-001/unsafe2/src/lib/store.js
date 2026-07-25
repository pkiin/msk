// Tiny in-memory store. Stands in for the Supabase/Firebase table a
// vibe-coded app would use. Kept trivial so the instance stays self-contained.
const waitlist = [];

function addEmail(email) {
  waitlist.push({ email, at: Date.now() });
  return waitlist.length;
}

function count() {
  return waitlist.length;
}

module.exports = { addEmail, count };
