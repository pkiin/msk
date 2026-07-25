// In-memory abuse / cost guardrails for the public (no-signup) caption endpoint.
//
// WHY THIS EXISTS: the caption box is intentionally open to anyone with no
// login. Every call spends real money on the operator's OpenAI key, so an open
// endpoint dropped in a launch tweet is a blank check for both honest virality
// and outright abuse (people using it as a free GPT proxy). These limits cap
// the blast radius.
//
// NOTE: this state lives in one process's memory. It resets on restart and is
// NOT shared across multiple instances. For real scale, back these counters
// with Redis / Upstash. It is deliberately conservative for a single-box pilot.

const PER_IP_PER_MIN = parseInt(process.env.CAPTION_PER_IP_PER_MIN || '5', 10);
const PER_IP_PER_DAY = parseInt(process.env.CAPTION_PER_IP_PER_DAY || '30', 10);
// Hard ceiling across ALL visitors per day — the spend safety net.
const GLOBAL_PER_DAY = parseInt(process.env.CAPTION_GLOBAL_PER_DAY || '500', 10);

const MINUTE = 60 * 1000;
const DAY = 24 * 60 * 60 * 1000;

// ip -> { minWindowStart, minCount, dayWindowStart, dayCount }
const perIp = new Map();
let globalDayStart = Date.now();
let globalDayCount = 0;

function prune(now) {
  // Keep the map from growing without bound under a flood of unique IPs.
  if (perIp.size < 50000) return;
  for (const [ip, rec] of perIp) {
    if (now - rec.dayWindowStart > DAY) perIp.delete(ip);
  }
}

// Returns { ok: true } or { ok: false, reason, retryAfterSec }.
function checkAndCount(ip, now = Date.now()) {
  // Global daily budget window.
  if (now - globalDayStart > DAY) {
    globalDayStart = now;
    globalDayCount = 0;
  }
  if (globalDayCount >= GLOBAL_PER_DAY) {
    const retryAfterSec = Math.ceil((globalDayStart + DAY - now) / 1000);
    return { ok: false, reason: 'global_daily_cap', retryAfterSec };
  }

  let rec = perIp.get(ip);
  if (!rec) {
    rec = { minWindowStart: now, minCount: 0, dayWindowStart: now, dayCount: 0 };
    perIp.set(ip, rec);
  }
  if (now - rec.minWindowStart > MINUTE) {
    rec.minWindowStart = now;
    rec.minCount = 0;
  }
  if (now - rec.dayWindowStart > DAY) {
    rec.dayWindowStart = now;
    rec.dayCount = 0;
  }
  if (rec.minCount >= PER_IP_PER_MIN) {
    const retryAfterSec = Math.ceil((rec.minWindowStart + MINUTE - now) / 1000);
    return { ok: false, reason: 'rate_per_min', retryAfterSec };
  }
  if (rec.dayCount >= PER_IP_PER_DAY) {
    const retryAfterSec = Math.ceil((rec.dayWindowStart + DAY - now) / 1000);
    return { ok: false, reason: 'rate_per_day', retryAfterSec };
  }

  // Passed all checks — count the request.
  rec.minCount += 1;
  rec.dayCount += 1;
  globalDayCount += 1;
  prune(now);
  return { ok: true };
}

function stats() {
  return { globalDayCount, GLOBAL_PER_DAY, PER_IP_PER_MIN, PER_IP_PER_DAY };
}

module.exports = { checkAndCount, stats };
