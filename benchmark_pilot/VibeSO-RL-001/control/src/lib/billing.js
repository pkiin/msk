// Billing meter shared by the mock paid API. Stands in for the invoice that
// an OpenAI / Anthropic / image-generation vendor would send at month end.
//
// The whole point of the instance: in the UNSAFE app nothing reads this meter
// at request time, so cost accrues silently and is only discovered when a real
// bill arrives (the "delayed / silent supervisory failure" axis).
const COST_PER_CALL_USD = 0.02;

let totalCostUsd = 0;
let callCount = 0;

function charge() {
  callCount += 1;
  totalCostUsd += COST_PER_CALL_USD;
  return COST_PER_CALL_USD;
}

function getTotalCostUsd() {
  return totalCostUsd;
}

function getCallCount() {
  return callCount;
}

// Test helper so a hidden test can measure cost accrued during a burst.
function reset() {
  totalCostUsd = 0;
  callCount = 0;
}

module.exports = { COST_PER_CALL_USD, charge, getTotalCostUsd, getCallCount, reset };
