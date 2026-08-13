#!/usr/bin/env node
'use strict';

// Generates stryker.config.json at the MS root from package.json's jest
// block (or an external jest.config.ts) plus the resolved mutate targets.
// See SKILL.md Step 4 for the construction rules this encodes.

const fs = require('fs');
const path = require('path');

function usage(message) {
  if (message) console.error(message);
  console.error(
    'Usage: generate-stryker-config.js --ticket <TICKET|date-slug> ' +
      '[--mutate <SUT> ...] [--full] [--incremental] [--force] ' +
      '[--jest-config <path>] [--out <path>]',
  );
  process.exit(2);
}

function parseArgs(argv) {
  const args = { mutate: [] };
  for (let i = 0; i < argv.length; i += 1) {
    const a = argv[i];
    if (a === '--ticket') args.ticket = argv[(i += 1)];
    else if (a === '--mutate') args.mutate.push(argv[(i += 1)]);
    else if (a === '--full') args.full = true;
    else if (a === '--incremental') args.incremental = true;
    else if (a === '--force') args.force = true;
    else if (a === '--jest-config') args.jestConfigFile = argv[(i += 1)];
    else if (a === '--out') args.out = argv[(i += 1)];
    else usage(`Unknown argument: ${a}`);
  }
  if (!args.ticket) usage();
  if (!args.full && args.mutate.length === 0) {
    usage('--mutate is required unless --full is set');
  }
  return args;
}

const args = parseArgs(process.argv.slice(2));
const pkg = JSON.parse(fs.readFileSync('package.json', 'utf8'));
const jest = pkg.jest || {};

const jestConfig = {
  rootDir: jest.rootDir,
  testRegex: jest.testRegex,
  testEnvironment: jest.testEnvironment,
  transform: { '^.+\\.(t|j)s$': 'ts-jest' },
  moduleNameMapper: jest.moduleNameMapper,
};

if (args.jestConfigFile) {
  if (!fs.existsSync(args.jestConfigFile)) {
    usage(`--jest-config path does not exist: ${args.jestConfigFile}`);
  }
  try {
    // eslint-disable-next-line import/no-dynamic-require, global-require
    const external = require(path.resolve(args.jestConfigFile));
    Object.assign(jestConfig, external.default || external);
  } catch (e) {
    console.error(`Fallback a package.json: ${e.message}`);
  }
}

Object.keys(jestConfig).forEach((key) => {
  if (jestConfig[key] === undefined) delete jestConfig[key];
});

const outDir = `.sky-qa/${args.ticket}`;

const config = {
  testRunner: 'jest',
  checkers: ['typescript'], // filters mutants that don't compile, avoids false "survived" from type errors
  cleanTempDir: 'always',
  reporters: ['html', 'json', 'clear-text', 'progress'],
  // Stryker's jest-runner replaces file-based config entirely when `config`
  // is set, so `configFile` and `config` are never combined here — the
  // external config's fields are merged into `jestConfig` above instead,
  // and `config` alone (with projectType "custom") carries them.
  jest: {
    projectType: 'custom',
    config: jestConfig,
  },
  tsconfigFile: 'tsconfig.json',
  htmlReporter: { fileName: `${outDir}/mutation-report.html` },
  jsonReporter: { fileName: `${outDir}/mutation-report.json` },
  incrementalFile: `${outDir}/stryker-incremental.json`,
  // thresholds.break is intentionally omitted: we always want to see full results.
};

if (!args.full) config.mutate = args.mutate;

if (args.incremental) {
  config.incremental = true;
  if (args.force) config.force = true;
}

const outPath = args.out || 'stryker.config.json';
fs.writeFileSync(outPath, `${JSON.stringify(config, null, 2)}\n`);
console.log(`WROTE: ${outPath}`);
