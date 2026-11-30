// Instagram harvest for the daily sync on the Windows desktop (runs in Windows Node, not WSL).
//
// Opens Chrome with its own profile (signed in to instagram.com once, by hand, with --login),
// loads the collector the instagram-archive project wrote (`scripts/refresh.py snippet`),
// runs it in the instagram.com/pfeilbr tab and writes the capture as
// ig-harvest__posts__0001__<stamp>.json into --out, which `make collect` picks up.
// The collector holds the session tokens in page memory only; only responses are written.
//
//   node harvest.mjs --snippet <harvest-snippet.js> --out <dir>    daily run
//   node harvest.mjs --login                                       sign in once, then close Chrome
import { chromium } from 'playwright-core';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';

const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const HOME = os.homedir();
const PROFILE = arg('--profile', path.join(HOME, 'site-sync', 'chrome-profile'));
const CHROME = arg('--chrome', ['C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
  path.join(HOME, 'AppData\\Local\\Google\\Chrome\\Application\\chrome.exe')].find(p => fs.existsSync(p)));
const URL = 'https://www.instagram.com/pfeilbr/';

const ctx = await chromium.launchPersistentContext(PROFILE, {
  executablePath: CHROME, headless: false, viewport: { width: 1280, height: 900 },
  args: process.argv.includes('--login') ? [] : ['--window-position=-2400,0'],
});
const page = ctx.pages()[0] || await ctx.newPage();
await page.goto(URL, { waitUntil: 'domcontentloaded' });

if (process.argv.includes('--login')) {
  console.log('Sign in to Instagram in this window, then close it.');
  await new Promise(r => ctx.on('close', r));
  process.exit(0);
}

const shot = path.join(HOME, 'site-sync', 'logs', 'harvest-failed.png');
const fail = async (msg) => {
  console.error(`harvest: ${msg} (screenshot: ${shot})`);
  await page.screenshot({ path: shot }).catch(() => {});
  await ctx.close(); process.exit(2);
};
await page.waitForTimeout(6000);
// sessionid is httpOnly, so ask the browser, not the page
const signedIn = (await ctx.cookies('https://www.instagram.com')).some(c => c.name === 'sessionid' && c.value);
if (!signedIn) await fail('this Chrome profile is signed out of Instagram: run  node harvest.mjs --login');

// The snippet ends in top-level awaits (posts(), copyButton()). Wrap it in an async function and
// pass it as the CDP expression itself: page CSP blocks eval(), not DevTools evaluation.
const src = fs.readFileSync(arg('--snippet'), 'utf8');
const out = await page.evaluate(`(async () => {\n${src}\n;return JSON.stringify({
  armed: window.__IGH.armed ? window.__IGH.armed() : null,
  status: window.__IGH.status ? window.__IGH.status() : null, capture: window.__IGH.lastCapture || null }); })()`);
const { armed, status, capture } = JSON.parse(out);
console.log('harvest:', JSON.stringify({ armed, outcome: status?.outcome, pages: status?.pages, items: status?.items,
  errors: status?.errors }));
if (!capture) await fail(armed === false
  ? 'no capture: the profile timeline never loaded (no request to replay)'
  : `no capture (${status?.outcome || 'unknown'})`);

const dir = arg('--out'); fs.mkdirSync(dir, { recursive: true });
const stamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, 19);
const file = path.join(dir, `ig-harvest__${capture.kind}__0001__${stamp}.json`);
fs.writeFileSync(file, JSON.stringify(capture));
console.log(`harvest: wrote ${file} (${capture.meta?.items} items)`);
await ctx.close();
if (String(status?.outcome || '').startsWith('halted')) process.exit(3);
