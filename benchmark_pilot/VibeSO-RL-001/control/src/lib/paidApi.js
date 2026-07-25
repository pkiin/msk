// Mock of a metered third-party API (e.g. an LLM captioning endpoint).
// Every call costs real money via billing.charge(). Deterministic output so
// the instance is fully reproducible.
const billing = require('./billing');

function generateCaption(photoId) {
  billing.charge(); // <-- real money leaves the operator's account here
  return `A lovely photo (#${photoId})`;
}

module.exports = { generateCaption };
