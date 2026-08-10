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
const compileError = mutants.filter((m) => m.status === 'CompileError').length;
const runtimeError = mutants.filter((m) => m.status === 'RuntimeError').length;
const ignored = mutants.filter((m) => m.status === 'Ignored').length;
const pending = mutants.filter((m) => m.status === 'Pending').length;
const total = mutants.length;

// Stryker's mutation score is detected / valid, where valid excludes
// CompileError, RuntimeError, Ignored, and Pending — not detected / total.
// See https://stryker-mutator.io mutation-testing-metrics definitions.
const valid = killed + survived + noCoverage + timeout;
const score = valid > 0 ? ((killed + timeout) / valid * 100).toFixed(1) : 'N/A';

console.log(
  JSON.stringify(
    {
      score,
      killed,
      survived,
      noCoverage,
      timeout,
      valid,
      total,
      compileError,
      runtimeError,
      ignored,
      pending,
      survivedList: mutants.filter((m) => m.status === 'Survived'),
      noCoverageList: mutants.filter((m) => m.status === 'NoCoverage'),
    },
    null,
    2,
  ),
);
