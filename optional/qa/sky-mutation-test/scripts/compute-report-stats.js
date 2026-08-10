#!/usr/bin/env node
'use strict';

// Rolls up Stryker's mutation-report.json into the stats and mutant lists
// required by templates/mutation-report.md.

const fs = require('fs');

const jsonPath = process.argv[2];
if (!jsonPath) {
  console.error('Usage: compute-report-stats.js <path-to-mutation-report.json>');
  process.exit(2);
}

const report = JSON.parse(fs.readFileSync(jsonPath, 'utf8'));
const files = report.files || {};
const mutants = Object.entries(files).flatMap(([file, data]) =>
  (data.mutants || []).map((m) => ({ ...m, file })),
);

const killed = mutants.filter((m) => m.status === 'Killed').length;
const survived = mutants.filter((m) => m.status === 'Survived').length;
const noCoverage = mutants.filter((m) => m.status === 'NoCoverage').length;
const timeout = mutants.filter((m) => m.status === 'Timeout').length;
const total = mutants.length;
const score = total > 0 ? ((killed + timeout) / total * 100).toFixed(1) : 'N/A';

console.log(
  JSON.stringify(
    {
      score,
      killed,
      survived,
      noCoverage,
      timeout,
      total,
      survivedList: mutants.filter((m) => m.status === 'Survived'),
      noCoverageList: mutants.filter((m) => m.status === 'NoCoverage'),
    },
    null,
    2,
  ),
);
