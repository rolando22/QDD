#!/usr/bin/env node
import { constants } from 'node:fs';
import { access, mkdir, writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { basename, extname, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const [targetArgument, outputArgument] = process.argv.slice(2);
const preflight = targetArgument === '--preflight';

if (!preflight && (!targetArgument || extname(targetArgument).toLowerCase() !== '.html')) {
  console.error('Usage: node scripts/check_html_layout.mjs <local-html> [output-dir] | --preflight');
  process.exit(2);
}

const targetPath = preflight ? null : resolve(targetArgument);
try {
  if (!preflight) await access(targetPath);
} catch {
  console.error(`ERROR: local HTML does not exist: ${targetPath}`);
  process.exit(2);
}

let chromium;
try {
  ({ chromium } = await import('playwright'));
} catch {
  try {
    ({ chromium } = createRequire(import.meta.url)('playwright'));
  } catch {
    console.error(
      'ERROR: playwright is required in the calling project or through NODE_PATH.',
    );
    process.exit(2);
  }
}

const executablePath = process.env.PLAYWRIGHT_EXECUTABLE_PATH || chromium.executablePath();
let executableAvailable = false;
try {
  await access(executablePath, constants.X_OK);
  executableAvailable = true;
} catch {}

if (preflight) {
  console.log(JSON.stringify({
    status: executableAvailable ? 'AVAILABLE' : 'BLOCKED',
    executablePath,
    launchCheck: 'NOT_RUN',
  }, null, 2));
  process.exit(executableAvailable ? 0 : 2);
}
if (!executableAvailable) {
  console.error(`BLOCKED: configured browser executable is unavailable: ${executablePath}`);
  process.exit(2);
}

const outputDirectory = outputArgument ? resolve(outputArgument) : null;
if (outputDirectory) await mkdir(outputDirectory, { recursive: true });

const viewports = [
  { name: 'desktop', width: 1440, height: 900 },
  { name: 'tablet', width: 1024, height: 768 },
  { name: 'mobile', width: 390, height: 844 },
];
const launchOptions = { headless: true };
if (process.env.PLAYWRIGHT_EXECUTABLE_PATH) {
  launchOptions.executablePath = process.env.PLAYWRIGHT_EXECUTABLE_PATH;
}

const browser = await chromium.launch(launchOptions);
const page = await browser.newPage();
const runtimeErrors = [];
page.on('console', (message) => {
  if (message.type() === 'error') runtimeErrors.push(`console: ${message.text()}`);
});
page.on('pageerror', (error) => runtimeErrors.push(`page: ${error.message}`));

const results = [];
for (const viewport of viewports) {
  await page.setViewportSize({ width: viewport.width, height: viewport.height });
  await page.goto(pathToFileURL(targetPath).toString(), { waitUntil: 'load' });
  await page.evaluate(async () => {
    if (document.fonts?.ready) await document.fonts.ready;
  });

  const result = await page.evaluate(({ width }) => {
    const visible = (element) => {
      const style = getComputedStyle(element);
      const rect = element.getBoundingClientRect();
      return (
        style.display !== 'none' &&
        style.visibility !== 'hidden' &&
        Number(style.opacity) > 0 &&
        rect.width > 0 &&
        rect.height > 0
      );
    };
    const label = (element) =>
      element.id
        ? `#${element.id}`
        : `${element.tagName.toLowerCase()}${
            element.classList.length ? `.${[...element.classList].slice(0, 2).join('.')}` : ''
          }`;
    const scrollableAncestor = (element) => {
      let parent = element.parentElement;
      while (parent && parent !== document.body) {
        if (/(auto|scroll)/.test(getComputedStyle(parent).overflowX)) return true;
        parent = parent.parentElement;
      }
      return false;
    };
    const textElements = [
      ...document.querySelectorAll('h1,h2,h3,h4,p,li,a,button,label'),
    ].filter((element) => visible(element) && element.textContent.trim());
    const clippedText = textElements
      .filter((element) => {
        const style = getComputedStyle(element);
        return (
          (element.scrollWidth > element.clientWidth + 1 &&
            /(hidden|clip)/.test(style.overflowX)) ||
          (element.scrollHeight > element.clientHeight + 1 &&
            /(hidden|clip)/.test(style.overflowY))
        );
      })
      .map(label);
    const outsideViewport = [...document.querySelectorAll('body *')]
      .filter((element) => {
        if (!visible(element) || scrollableAncestor(element)) return false;
        const rect = element.getBoundingClientRect();
        return rect.left < -1 || rect.right > width + 1;
      })
      .slice(0, 30)
      .map(label);
    const brokenImages = [...document.images]
      .filter((image) => visible(image) && (!image.complete || image.naturalWidth === 0))
      .map(label);
    const unnamedControls = [
      ...document.querySelectorAll('button,a[href],input,select,textarea'),
    ]
      .filter(visible)
      .filter((element) => {
        const name =
          element.getAttribute('aria-label') ||
          element.getAttribute('title') ||
          element.textContent ||
          element.getAttribute('value');
        return !String(name || '').trim();
      })
      .map(label);
    const imagesWithoutAlt = [...document.querySelectorAll('img:not([alt])')]
      .filter(visible)
      .map(label);
    const remoteResources = [
      ...document.querySelectorAll(
        'script[src],link[href],img[src],video[src],audio[src],iframe[src],source[src]',
      ),
    ]
      .map((element) => element.getAttribute('src') || element.getAttribute('href'))
      .filter((source) => /^https?:\/\//i.test(source || ''));
    const landmarks = {
      title: Boolean(document.title.trim()),
      language: Boolean(document.documentElement.lang),
      main: Boolean(document.querySelector('main')),
      h1: document.querySelectorAll('h1').length === 1,
    };
    return {
      pageOverflowPx: Math.max(
        0,
        Math.round(
          Math.max(document.documentElement.scrollWidth, document.body?.scrollWidth || 0) -
            width,
        ),
      ),
      clippedText,
      outsideViewport,
      brokenImages,
      unnamedControls,
      imagesWithoutAlt,
      remoteResources,
      landmarks,
    };
  }, viewport);

  if (outputDirectory) {
    await page.screenshot({
      path: resolve(outputDirectory, `${viewport.name}-${basename(targetPath)}.png`),
      fullPage: true,
      scale: 'css',
    });
  }
  results.push({ viewport, ...result });
}
await browser.close();

const issues = [
  ...runtimeErrors,
  ...results.flatMap((result) =>
    result.pageOverflowPx ? [`${result.viewport.name}: horizontal overflow`] : [],
  ),
  ...results.flatMap((result) =>
    result.clippedText.map((item) => `${result.viewport.name}: clipped text ${item}`),
  ),
  ...results.flatMap((result) =>
    result.outsideViewport.map(
      (item) => `${result.viewport.name}: outside viewport ${item}`,
    ),
  ),
  ...results.flatMap((result) =>
    result.brokenImages.map((item) => `${result.viewport.name}: broken image ${item}`),
  ),
  ...results.flatMap((result) =>
    result.unnamedControls.map(
      (item) => `${result.viewport.name}: unnamed control ${item}`,
    ),
  ),
  ...results.flatMap((result) =>
    result.imagesWithoutAlt.map(
      (item) => `${result.viewport.name}: image missing alt ${item}`,
    ),
  ),
  ...results.flatMap((result) =>
    result.remoteResources.map((item) => `${result.viewport.name}: remote resource ${item}`),
  ),
  ...results.flatMap((result) =>
    Object.entries(result.landmarks)
      .filter(([, passed]) => !passed)
      .map(([name]) => `${result.viewport.name}: invalid ${name} landmark`),
  ),
];
const report = {
  status: issues.length ? 'FAIL' : 'PASS',
  target: targetPath,
  issues: [...new Set(issues)],
  results,
};
const rendered = `${JSON.stringify(report, null, 2)}\n`;
if (outputDirectory) {
  await writeFile(resolve(outputDirectory, 'layout-report.json'), rendered);
}
process.stdout.write(rendered);
process.exit(issues.length ? 1 : 0);
