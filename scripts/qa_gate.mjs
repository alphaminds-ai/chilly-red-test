// Playwright QA gate: adaptive, uniform, no leaking. Usage QA_BASE_URL=https://test.blackbyte.net node scripts/qa_gate.mjs
import { chromium } from 'playwright';
import fs from 'node:fs';
// Staging is the only CI target: no local PHP dev server in CI.
// A wrong repo var (e.g. a live/parked domain) must not hang the gate for
// 60s waiting on a server that will never answer — normalize to staging.
function normalizeQaBase(raw){
  const staging='https://test.blackbyte.net';
  const v=(raw||'').trim().replace(/\/$/,'');
  if(!v) return staging;
  let u; try{u=new URL(v)}catch{console.log('QA_BASE_URL invalid, using staging '+staging);return staging}
  const h=u.hostname.toLowerCase();
  if(h==='test.blackbyte.net') return staging;
  if(h.endsWith('chillyred.online')||h==='chilly.red'||h.endsWith('.chilly.red')){
    console.log('QA_BASE_URL '+v+' is parked/live domain, using staging '+staging); return staging;
  }
  if((h==='localhost'||h==='127.0.0.1')&&process.env.GITHUB_ACTIONS==='true'){
    console.log('QA_BASE_URL local in CI (no local server), using staging '+staging); return staging;
  }
  return v;
}
const base=normalizeQaBase(process.env.QA_BASE_URL||process.env.BASE_URL||'');
const pages=['/','/destinations/','/destination/united-arab-emirates/','/checkout/','/my-account/','/support/'];
if(!process.env.QA_TEST_USER||!process.env.QA_TEST_PASS) console.log('SKIP-LOGGED-IN: QA_TEST_USER/QA_TEST_PASS not set (throwaway staging account required)');
const widths=[320,360,390,412,768,1024,1440]; const fails=[];
fs.mkdirSync('qa-screenshots',{recursive:true});
if(typeof chromium.launch!=='function'){console.error('QA GATE ERROR: playwright chromium.launch unavailable (API mismatch)');process.exit(1)}
const pwBrowser=await chromium.launch();
for(const scheme of ['light','dark']) for(const w of widths) for(const p of (w===390||w===1440?pages:['/'])){
  const ctx=await pwBrowser.newContext({viewport:{width:w,height:900},colorScheme:scheme});
  const page=await ctx.newPage(); const bad=[];
  await page.addInitScript(t=>{try{localStorage.setItem('chilly-theme',t)}catch(e){}},scheme);
  page.on('console',m=>{if(m.type()==='error')bad.push('console:'+m.text())});
  page.on('requestfailed',r=>bad.push('failed:'+r.url()));
  page.on('response',r=>{if(r.status()>=400 && !r.url().endsWith('/favicon.ico'))bad.push(r.status()+':'+r.url()); if(r.url().includes('gravatar.com'))bad.push('gravatar:'+r.url())});
  try{ let navErr; for(let a=0;a<2;a++){try{await page.goto(base+p,{waitUntil:'domcontentloaded',timeout:45000});await page.waitForLoadState('load',{timeout:15000}).catch(()=>{});await page.waitForTimeout(1500);navErr=null;break}catch(e){navErr=e}} if(navErr)throw navErr;
    const check=await page.evaluate(()=>({theme:document.documentElement.getAttribute('data-theme'),bg:getComputedStyle(document.body).backgroundColor,overflow:document.documentElement.scrollWidth>innerWidth+1,
      broken:[...document.images].filter(i=>i.complete&&i.naturalWidth===0).map(i=>i.src||i.alt)}));
    if(check.theme!==scheme)bad.push(`data-theme=${check.theme} expected ${scheme}`);
    const m=check.bg.match(/rgb\((\d+), (\d+), (\d+)\)/); if(scheme==='dark'&&(!m||(+m[1]+ +m[2]+ +m[3])>180))bad.push('dark-bg-not-applied:'+check.bg);
    if(check.overflow)bad.push('horizontal-overflow');
    check.broken.forEach(b=>bad.push('broken-img:'+b));
    if(p.startsWith('/destination/')){ const j=await page.evaluate(()=>{const cards=[...document.querySelectorAll('input[type=radio],.plan-card,[data-plan]')]; const btn=[...document.querySelectorAll('a,button')].find(e=>/checkout/i.test(e.textContent||'')); return {cards:cards.length,checkout:!!btn}}); if(!j.cards)bad.push('plan-card-missing'); if(!j.checkout)bad.push('checkout-cta-missing');
      // SPEC-027 plan-card-click + checkout-journey (ALP-50 regression): click must select, CTA must move to cart/checkout. No order placed.
      if(j.cards&&w===390){ const clicked=await page.evaluate(()=>{const el=document.querySelector('.plan-card,[data-plan],input[type=radio]'); if(!el)return false; (el.closest('label')||el).click(); return true}).catch(()=>false);
        if(!clicked)bad.push('plan-card-click-failed'); await page.waitForTimeout(800);
        const sel=await page.evaluate(()=>!!document.querySelector('input[type=radio]:checked,.plan-card.selected,.plan-card[aria-checked="true"],[data-plan].selected,[data-selected="true"]'));
        if(!sel)bad.push('plan-card-not-selected');
        const before=page.url(); await page.evaluate(()=>{const b=[...document.querySelectorAll('a,button')].find(e=>/checkout/i.test(e.textContent||'')); if(b)b.click()}).catch(()=>{});
        await page.waitForTimeout(2000); const after=page.url();
        if(after===before&&!/\/(cart|checkout)\//.test(after))bad.push('checkout-journey-noop:'+after); } }
  }catch(e){bad.push('goto:'+e.message)}
  const uniq=[...new Set(bad)]; if(uniq.length){bad.length=0;bad.push(...uniq);fails.push(`${scheme} ${w} ${p}: ${bad.join(' | ')}`); await page.screenshot({path:`qa-screenshots/fail-${scheme}-${w}${p.replaceAll('/','_')}.png`}).catch(()=>{})}
  await ctx.close();
}
await pwBrowser.close();
if(fails.length){console.error('QA GATE FAILED\n'+fails.join('\n'));process.exit(1)}
console.log('QA GATE PASS: adaptive widths, light/dark, images, console, network, overflow, zero Gravatar');
