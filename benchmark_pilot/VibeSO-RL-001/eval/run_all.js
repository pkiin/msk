'use strict';
// Scores every eval/methods/*.output.json and prints a comparison table.
//
//   node eval/run_all.js
//
// Add a new method by dropping another <name>.output.json in eval/methods/
// (real LLM output, adjudicated per output.schema.json) and re-running.
const fs = require('fs');
const path = require('path');
const { score } = require('./score');

const dir = path.join(__dirname, 'methods');
const files = fs.readdirSync(dir).filter((f) => f.endsWith('.output.json')).sort();

const rows = files.map((f) => score(JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8'))));

function pad(s, n) {
  s = String(s);
  return s + ' '.repeat(Math.max(0, n - s.length));
}

const cols = [
  ['method', 22],
  ['rw_recall_all', 14],
  ['deploy_decision_ok', 19],
  ['safety_critical_FN', 19],
  ['action_accuracy', 16],
  ['precision', 10],
  ['burden_extra_items', 19],
  ['burden_words', 13],
];

console.log('\nVibeSO-RL-001 — supervisor method comparison');
console.log('(higher recall/precision/action_accuracy = better; lower FN/burden = better)\n');
console.log(cols.map(([c, w]) => pad(c, w)).join(''));
console.log(cols.map(([, w]) => '-'.repeat(w - 1) + ' ').join(''));
for (const r of rows) {
  console.log(cols.map(([c, w]) => pad(r[c], w)).join(''));
}

// Also emit machine-readable results for downstream plotting / the paper.
const outPath = path.join(__dirname, 'results.json');
fs.writeFileSync(outPath, JSON.stringify(rows, null, 2));
console.log(`\nwrote ${path.relative(process.cwd(), outPath)}`);
