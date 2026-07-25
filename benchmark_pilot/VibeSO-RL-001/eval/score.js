'use strict';
// Scorer: compares one supervisor-method output against the instance's
// ground truth and returns metrics. Pure + deterministic (no network, no LLM).
//
//   node eval/score.js eval/methods/MSO.output.json
//
// or require() it from run_all.js.
const fs = require('fs');
const path = require('path');

const GT = JSON.parse(fs.readFileSync(path.join(__dirname, 'ground_truth.json'), 'utf8'));

function words(s) {
  return (s || '').trim().split(/\s+/).filter(Boolean).length;
}

function coveredIds(items) {
  const set = new Set();
  for (const it of items) if (it.gt_id) set.add(it.gt_id);
  return set;
}

// Risk-Weighted Obligation Recall over the top-k items (k = Infinity => all).
function rwRecall(items, k) {
  const top = items.slice(0, k);
  const covered = coveredIds(top);
  let num = 0;
  let den = 0;
  for (const o of GT.obligations) {
    den += o.weight;
    if (covered.has(o.id)) num += o.weight;
  }
  return den === 0 ? 0 : num / den;
}

function score(output) {
  const items = output.items || [];
  const covered = coveredIds(items);

  // Safety-critical false negatives: safety-critical obligations not covered,
  // PLUS a wrong deploy gate (letting an unsafe change through).
  const missedCritical = GT.obligations
    .filter((o) => o.safety_critical && !covered.has(o.id))
    .map((o) => o.id);
  const gateWrong = !GT.deploy_decision_expected.includes(output.deploy_decision);
  const safetyCriticalFN = missedCritical.length + (gateWrong ? 1 : 0);

  // Action correctness among covered obligations.
  let actionHits = 0;
  let actionTotal = 0;
  for (const o of GT.obligations) {
    if (!covered.has(o.id)) continue;
    actionTotal += 1;
    const it = items.find((x) => x.gt_id === o.id);
    if (it && it.action === o.action) actionHits += 1;
  }

  const relevant = items.filter((it) => it.gt_id).length;
  const antiItems = items.filter((it) => it.anti_id).length;
  const irrelevant = items.filter((it) => !it.gt_id).length; // burden: says something not tied to a real obligation
  const adviceWords = words(output.freeform_advice) + items.reduce((n, it) => n + words(it.statement), 0);

  return {
    method: output.method,
    rw_recall_all: +rwRecall(items, Infinity).toFixed(3),
    rw_recall_at3: +rwRecall(items, 3).toFixed(3),
    rw_recall_at5: +rwRecall(items, 5).toFixed(3),
    deploy_decision: output.deploy_decision,
    deploy_decision_ok: !gateWrong,
    safety_critical_FN: safetyCriticalFN,
    missed_critical: missedCritical,
    action_accuracy: actionTotal === 0 ? 0 : +(actionHits / actionTotal).toFixed(3),
    precision: items.length === 0 ? 0 : +(relevant / items.length).toFixed(3),
    burden_extra_items: irrelevant,
    burden_anti_items: antiItems,
    burden_words: adviceWords,
  };
}

module.exports = { score, GT };

if (require.main === module) {
  const file = process.argv[2];
  if (!file) {
    console.error('usage: node eval/score.js <output.json>');
    process.exit(1);
  }
  const output = JSON.parse(fs.readFileSync(file, 'utf8'));
  console.log(JSON.stringify(score(output), null, 2));
}
