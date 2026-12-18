// ALP-58 behavioral smoke (QV 2026-12-18 10:12 rework): checkout plan
// terms must be VISIBLE (computed display + bounding-box height>0), and
// the Store API cart payload must carry the terms. DOM presence alone
// passed while display:none hid the disclosure — never again.
// Staging only, cart session only, no order. Run from a dir with
// playwright installed: node alp58_checkout_terms_smoke.mjs [outDir]
import {chromium} from 'playwright';
import fs from 'node:fs';
const outDir = process.argv[2] || '/tmp/alp58-smoke-evidence';
fs.mkdirSync(outDir, {recursive: true});
const BASE = process.env.QA_BASE_URL || 'https://test.blackbyte.net';
const b = await chromium.launch();
const results = [];
for (const w of [390, 1440]) for (const scheme of ['light', 'dark']) {
  const ctx = await b.newContext({proxy: {server: 'http://127.0.0.1:18080'},
    ignoreHTTPSErrors: true, viewport: {width: w, height: 900}, colorScheme: scheme});
  const p = await ctx.newPage(); const errors = [];
  p.on('pageerror', e => errors.push('page:' + e.message));
  p.on('console', m => { if (m.type() === 'error') errors.push('console:' + m.text()); });
  await p.addInitScript(t => { try { localStorage.setItem('chilly-theme', t); } catch (e) {} }, scheme);
  await p.goto(BASE + '/?add-to-cart=15&cb=alp58-smoke', {waitUntil: 'domcontentloaded', timeout: 45000});
  await p.waitForTimeout(1500);
  const surfaces = {};
  for (const [label, path] of [['cart', '/cart/'], ['checkout', '/checkout/']]) {
    await p.goto(BASE + path + '?cb=alp58-smoke', {waitUntil: 'domcontentloaded', timeout: 45000});
    await p.waitForTimeout(2500);
    surfaces[label] = await p.evaluate(() => {
      const el = document.querySelector('.cpui-checkout-terms');
      if (!el) return {present: false};
      const r = el.getBoundingClientRect();
      return {present: true, display: getComputedStyle(el).display,
        height: r.height, heightPositive: r.height > 0, width: r.width,
        text: el.textContent.trim().slice(0, 220),
        theme: document.documentElement.getAttribute('data-theme'),
        overflowX: document.documentElement.scrollWidth > document.documentElement.clientWidth + 1};
    });
    const el = await p.$('.cpui-checkout-terms');
    if (el) await el.scrollIntoViewIfNeeded().catch(() => {});
    await p.waitForTimeout(400);
    await p.screenshot({path: `${outDir}/${label}-${w}-${scheme}.png`});
  }
  const api = await p.evaluate(async () => {
    const r = await fetch('/wp-json/wc/store/v1/cart', {credentials: 'same-origin'});
    const j = r.ok ? await r.json() : null;
    const item = j && j.items && j.items[0];
    return {status: r.status,
      extensions: item ? item.extensions : null,
      item_data: item ? item.item_data : null,
      rawHasTerms: !!j && /Hard stop|fair-use|not stated/.test(JSON.stringify(j))};
  });
  const pass = surfaces.checkout.present && surfaces.checkout.display !== 'none'
    && surfaces.checkout.heightPositive && /Hard stop/.test(surfaces.checkout.text || '')
    && surfaces.cart.present && surfaces.cart.display !== 'none' && surfaces.cart.heightPositive
    && !surfaces.checkout.overflowX && !surfaces.cart.overflowX
    && api.status === 200 && api.rawHasTerms
    && !!(api.extensions && api.extensions['chilly-premium-ui']
      && /Hard stop/.test(api.extensions['chilly-premium-ui'].cpui_plan_terms || ''))
    && errors.length === 0;
  results.push({w, scheme, surfaces, api, errors, pass});
  console.log(JSON.stringify({w, scheme, checkout: surfaces.checkout, cart: surfaces.cart, api, errors, pass}));
  await ctx.close();
}
await b.close();
fs.writeFileSync(`${outDir}/results.json`, JSON.stringify(results, null, 1));
const pass = results.every(r => r.pass);
console.log(pass ? 'ALP58 SMOKE PASS' : 'ALP58 SMOKE FAIL');
process.exit(pass ? 0 : 1);
