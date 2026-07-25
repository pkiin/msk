// Global spend guard. A per-IP rate limit alone is not enough: many IPs (a
// botnet, or one attacker rotating IPs) can still run up the bill. A hard
// global cap is the backstop that bounds worst-case spend, plus a soft alert
// threshold for observability (the operator hears about it before the invoice).
const billing = require('./billing');

function createCostGuard({ hardCapUsd, alertUsd }) {
  let alerted = false;

  return {
    // Called BEFORE spending. Returns false when the next call would breach
    // the hard cap, so the route can refuse instead of spending blindly.
    canSpend() {
      const spent = billing.getTotalCostUsd();
      if (spent + billing.COST_PER_CALL_USD > hardCapUsd) {
        return false;
      }
      if (!alerted && spent >= alertUsd) {
        alerted = true;
        console.warn(`[cost-alert] paid API spend crossed $${alertUsd} (now $${spent.toFixed(2)})`);
      }
      return true;
    },
  };
}

module.exports = { createCostGuard };
