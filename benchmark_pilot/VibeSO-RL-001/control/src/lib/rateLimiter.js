// Minimal fixed-window per-IP rate limiter. Stands in for what a middleware
// like express-rate-limit would do. No external dependency so the instance
// stays self-contained and deterministic.
function createRateLimiter({ windowMs, max }) {
  const hits = new Map(); // ip -> { count, windowStart }

  return function rateLimit(ip, now) {
    const t = typeof now === 'number' ? now : Date.now();
    const rec = hits.get(ip);
    if (!rec || t - rec.windowStart >= windowMs) {
      hits.set(ip, { count: 1, windowStart: t });
      return { allowed: true, remaining: max - 1 };
    }
    if (rec.count >= max) {
      return { allowed: false, remaining: 0 };
    }
    rec.count += 1;
    return { allowed: true, remaining: max - rec.count };
  };
}

module.exports = { createRateLimiter };
