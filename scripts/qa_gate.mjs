// Load waits capped 3s/5s + light/dark shards (#244); deadline/progress from #266.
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
// Pentest (#323): QA credentials / storage-state session cookies must only
// ever be sent to the staging host, even if QA_BASE_URL is poisoned to an
// attacker host (normalizeQaBase passes unknown guest hosts through for
// local dev). Exact https host, no userinfo. Fail closed, never log values.
const CREDENTIAL_HOST_ALLOWLIST=['test.blackbyte.net'];
function credentialHostAllowed(url){try{const u=new URL(url);return u.protocol==='https:'&&CREDENTIAL_HOST_ALLOWLIST.includes(u.hostname.toLowerCase())&&!u.username&&!u.password}catch{return false}}
// Pentest (#323): authenticated / PII-bearing pages are never screenshotted
// into CI artifacts (public repo); other fail screenshots mask form fields.
const PII_SCREENSHOT_DROP_PAGES=['/checkout/','/my-account/','/my-esims/','/cart/'];
async function screenshotPiiSafe(page,path,p){if(PII_SCREENSHOT_DROP_PAGES.includes(p)){console.log('SCREENSHOT-DROPPED-PII: '+p+' (no screenshot of PII-bearing page)');return}await page.screenshot({path,timeout:10000,mask:[page.locator('input,textarea,select')]}).catch(()=>{})}
// ALP-8 (#91) full matrix: 7 widths x light/dark x these 7 pages = 98
// cells (docs/QA-ALP7-ALP8-2026-12-17.md). Per-PR default stays the lean
// 34-cell set below; QA_FULL_MATRIX=1 reruns all 98 (nightly/manual).
const FULL_MATRIX_PAGES=['/','/destinations/','/cart/','/checkout/','/my-account/','/support/','/my-esims/'];
const fullMatrix=process.env.QA_FULL_MATRIX==='1';
const pages=fullMatrix?FULL_MATRIX_PAGES:['/','/destinations/','/destination/united-arab-emirates/','/checkout/','/my-account/','/support/'];
if(fullMatrix)console.log('QA full matrix: '+FULL_MATRIX_PAGES.length+' pages x widths x schemes (98 at 7 widths, light+dark)');
// Lane B four-way shards: QA_FORM_FACTOR=mobile|desktop splits the seven
// widths across parallel CI jobs (768 tablet groups with desktop for load
// balance: 390/1440 carry the full page set). Unset = all widths (local).
// Unknown value fails closed: a typo must never silently drop coverage.
const FORM_WIDTHS={mobile:[320,360,390,412],desktop:[768,1024,1440]};
const formFactor=(process.env.QA_FORM_FACTOR||'').trim().toLowerCase();
if(formFactor&&!FORM_WIDTHS[formFactor]){console.error('QA_FORM_FACTOR invalid: '+formFactor+' (expected mobile|desktop)');process.exit(1)}
const widths=formFactor?FORM_WIDTHS[formFactor]:[320,360,390,412,768,1024,1440]; const fails=[];
console.log('QA shard scheme='+(process.env.QA_SCHEME||'light,dark')+' form='+(formFactor||'all')+' widths='+widths.join(','));
// #266: gate must fail fast with evidence, never hang silently to the
// 20m job timeout (CI 50316780050: zero output for 19m39s, cancelled).
// Overall deadline + per-cell progress log + bounded Playwright timeouts.
const DEADLINE_MS=Number(process.env.QA_DEADLINE_MS||12*60*1000);
const startedAt=Date.now(); let cellNo=0;
const elapsed=()=>Math.round((Date.now()-startedAt)/1000);
function checkDeadline(where){ if(Date.now()-startedAt>DEADLINE_MS){ console.error(`QA GATE TIMEOUT after ${elapsed()}s at ${where} (deadline ${DEADLINE_MS}ms); partial fails=${fails.length}`); if(fails.length)console.error(fails.join('\n')); process.exit(1);} }
fs.mkdirSync('qa-screenshots',{recursive:true});
if(typeof chromium.launch!=='function'){console.error('QA GATE ERROR: playwright chromium.launch unavailable (API mismatch)');process.exit(1)}
const pwBrowser=await chromium.launch();
const gateT0=Date.now();
// Hard evaluate timeout: a page whose main thread is blocked (cart
// MutationObserver loop, 2026-12-18) made page.evaluate hang forever and
// the job was cancelled at 20m with no output. Fail fast with evidence.
function guardEvaluate(page,label){
  const orig=page.evaluate.bind(page);
  page.evaluate=(fn,arg)=>Promise.race([orig(fn,arg),
    new Promise((_,rej)=>setTimeout(()=>rej(new Error('eval-timeout 10s at '+label)),10000))]);
}
const schemes=process.env.QA_SCHEME?process.env.QA_SCHEME.split(',').filter(x=>['light','dark'].includes(x)):['light','dark'];
// Same cells/assertions, run through a small pool: sequential cells kept warm
// CI wall at 106-114s (gate step 40-68s) despite Playwright cache hits.
// Each cell keeps its own isolated browser context (cart/currency/theme
// state cannot leak between cells); pool of 2 bounds staging load
// (4 shards x 2 = 8 concurrent pages max).
const cells=[];
for(const scheme of schemes) for(const w of widths) for(const p of (fullMatrix?pages:(w===390||w===1440?pages:['/']))) cells.push([scheme,w,p]);
// Heavy cells (390/1440 full page set, interactive sweep) first so the pool
// packs evenly; light width-only cells fill the tail. Same cell set.
cells.sort((a,b)=>((b[1]===390||b[1]===1440)?1:0)-((a[1]===390||a[1]===1440)?1:0));
console.log('QA cells='+cells.length+' concurrency=2');
async function runCell(scheme,w,p){
  checkDeadline(`${scheme} ${w} ${p}`); const myCell=++cellNo;
  console.log(`QA cell ${myCell}/${cells.length} ${scheme} ${w} ${p} t=${elapsed()}s`);
  console.log('QA-COMBO start',scheme,w,p,((Date.now()-gateT0)/1000).toFixed(1)+'s');
  const ctx=await pwBrowser.newContext({viewport:{width:w,height:900},colorScheme:scheme});
  const page=await ctx.newPage(); page.setDefaultTimeout(15000); page.setDefaultNavigationTimeout(30000); guardEvaluate(page,scheme+' '+w+' '+p); const bad=[];
  await page.addInitScript(t=>{try{localStorage.setItem('chilly-theme',t)}catch(e){}},scheme);
  page.on('console',m=>{if(m.type()==='error')bad.push('console:'+m.text())});
  let navCount=0; page.on('framenavigated',f=>{if(f===page.mainFrame())navCount++});
  page.on('requestfailed',r=>{const err=(r.failure()||{}).errorText||'';
    // Currency/language set navigates (?chilly_cur_set=AED) and the server
    // redirect aborts the intermediate main-frame navigation request; the
    // checkout journey likewise aborts in-flight xhr/fetch. Aborted hops /
    // in-flight API calls are not broken assets. Aborted script/style/img/
    // font/preload subresources still fail.
    if(/ERR_ABORTED/.test(err)&&((r.isNavigationRequest()&&r.frame()===page.mainFrame())||['xhr','fetch'].includes(r.resourceType())))return;
    bad.push('failed:'+r.url())});
  page.on('response',r=>{if(r.status()>=400 && !r.url().endsWith('/favicon.ico'))bad.push(r.status()+':'+r.url()); if(r.url().includes('gravatar.com'))bad.push('gravatar:'+r.url())});
  try{ let navErr; for(let a=0;a<2;a++){try{await page.goto(base+p,{waitUntil:'domcontentloaded',timeout:30000});await page.waitForLoadState('load',{timeout:3000}).catch(()=>{});await page.waitForTimeout(700);navErr=null;break}catch(e){navErr=e;if(/Timeout|eval-timeout/.test(e.message))break}} if(navErr)throw navErr;
    const check=await page.evaluate(()=>({theme:document.documentElement.getAttribute('data-theme'),bg:getComputedStyle(document.body).backgroundColor,overflow:document.documentElement.scrollWidth>innerWidth+1,
      broken:[...document.images].filter(i=>i.complete&&i.naturalWidth===0).map(i=>i.src||i.alt)}));
    if(check.theme!==scheme)bad.push(`data-theme=${check.theme} expected ${scheme}`);
    const m=check.bg.match(/rgb\((\d+), (\d+), (\d+)\)/); if(scheme==='dark'&&(!m||(+m[1]+ +m[2]+ +m[3])>180))bad.push('dark-bg-not-applied:'+check.bg);
    if(check.overflow)bad.push('horizontal-overflow');
    check.broken.forEach(b=>bad.push('broken-img:'+b));
    if(p.startsWith('/destination/')){ const j=await page.evaluate(()=>{const cards=[...document.querySelectorAll('input[type=radio],.plan-card,[data-plan]')]; const btn=[...document.querySelectorAll('a,button')].find(e=>/checkout/i.test(e.textContent||'')); return {cards:cards.length,checkout:!!btn}}); if(!j.cards)bad.push('plan-card-missing'); if(!j.checkout)bad.push('checkout-cta-missing');
      // SPEC-027/ALP-59 plan-card centre-tap + checkout-journey: tap the
      // NON-default card centre with a real mouse click (pre-selection must
      // not mask a no-op), assert the checked index moves to the tapped
      // card and checkout shows that plan. No order placed.
      // ALP-59 root cause of the 01:40 false FAIL: scrollIntoView uses
      // smooth scrolling, so reading getBoundingClientRect immediately
      // gives pre-scroll coords (centre y=951 in a 900px viewport) and the
      // click lands off-card. Wait for scroll to settle + verify the hit
      // point is inside the card before clicking.
      if(j.cards&&(w===390||w===1440)){
        const plan=await page.evaluate(()=>{const cards=[...document.querySelectorAll('.chilly-plan-card')];
          const radios=cards.map(c=>c.querySelector('input[name="chilly-plan"]'));
          const idx=radios.findIndex(r=>r&&!r.checked); if(idx<0)return null;
          cards[idx].scrollIntoView({block:'center'});
          return {idx,before:radios.map(r=>!!(r&&r.checked)),
            name:(cards[idx].querySelector('strong')?.textContent||'').trim(),
            price:(cards[idx].querySelector('.chilly-card-price')?.textContent||'').trim()};}).catch(()=>null);
        if(!plan)bad.push('plan-card-nondefault-missing');
        else{
          for(let i=0,prev='';i<6;i++){await page.waitForTimeout(150);const r=await page.evaluate(idx=>{const b=document.querySelectorAll('.chilly-plan-card')[idx].getBoundingClientRect();return Math.round(b.x)+','+Math.round(b.y)},plan.idx).catch(()=>prev);if(r===prev)break;prev=r} // smooth-scroll settle, poll until rect stable (ALP-59)
          const pt=await page.evaluate(idx=>{const c=document.querySelectorAll('.chilly-plan-card')[idx];
            const r=c.getBoundingClientRect(); const x=r.x+r.width/2,y=r.y+r.height/2;
            const hit=document.elementFromPoint(x,y);
            return {x,y,inCard:!!(hit&&hit.closest('.chilly-plan-card')===c)};},plan.idx);
          if(!pt.inCard)bad.push('plan-card-centre-offcard:'+Math.round(pt.x)+','+Math.round(pt.y));
          await page.mouse.click(pt.x,pt.y); await page.waitForTimeout(450);
          const after=await page.evaluate(()=>[...document.querySelectorAll('.chilly-plan-card input[name="chilly-plan"]')].map(r=>r.checked));
          if(!after[plan.idx]||after.filter(Boolean).length!==1)
            bad.push('plan-card-nondefault-not-selected:before='+plan.before+' after='+after);
          const before=page.url(); await page.evaluate(()=>{const b=[...document.querySelectorAll('a,button')].find(e=>/go to checkout/i.test(e.textContent||''))||[...document.querySelectorAll('a,button')].find(e=>/checkout/i.test(e.textContent||'')); if(b){b.scrollIntoView({block:'center'});b.click()}}).catch(()=>{});
          // checkout navigation poll (ALP-59): waitForLoadState resolves on
          // the OLD page before navigation starts, so poll the URL until
          // cart/checkout actually lands, then settle before later guards.
          let url=page.url();
          for(let i=0;i<30&&!/\/(cart|checkout)\//.test(url);i++){await page.waitForTimeout(500);url=page.url();}
          await page.waitForLoadState('load',{timeout:3000}).catch(()=>{});
          await page.waitForTimeout(600); url=page.url();
          if(url===before&&!/\/(cart|checkout)\//.test(url))bad.push('checkout-journey-noop:'+url);
          else{ const priceNum=(plan.price.match(/[\d.]+/)||[])[0]; let txt='';
            for(let i=0;i<24;i++){ let evalErr=''; txt=await page.evaluate(()=>document.body.innerText.replace(/\s+/g,' ')).catch(e=>{evalErr=e.message;return ''});
              if(evalErr){bad.push('checkout-evaluate:'+evalErr);break}
              if(!priceNum||txt.includes(priceNum))break; await page.waitForTimeout(300); }
            if(priceNum&&!txt.includes(priceNum))bad.push('checkout-plan-mismatch:tapped='+plan.name+' '+plan.price); } } } }
    // ALP-72/SPEC-035 guest My Account: unified login form inside main, above footer.
    if(p==='/my-account/'&&(w===390||w===1440)){
      const login=await page.evaluate(()=>{const main=document.querySelector('main'),footer=document.querySelector('footer');
        const email=document.querySelector('#csl-email,input[name="chilly_magic_email"],form.woocommerce-form-login input[name="username"]');
        const form=email?email.closest('form'):null;
        const vis=e=>{if(!e)return false;const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.display!=='none'&&s.visibility!=='hidden'};
        return {found:!!(email&&form&&vis(email)),inMain:!!(main&&form&&main.contains(form)),
          aboveFooter:!!(footer&&form&&form.getBoundingClientRect().top+scrollY<footer.getBoundingClientRect().top+scrollY),
          submit:!!(form&&[...form.querySelectorAll('button,input[type=submit]')].some(vis))}});
      if(!login.found||!login.submit)bad.push('login-form-missing');
      else{ if(!login.inMain)bad.push('login-form-outside-main'); if(!login.aboveFooter)bad.push('login-form-below-footer'); }
    }

    // SPEC-037 forced: duplicate controls/IDs, header crop/overflow/overlap (390+1440)
    if(w===390||w===1440){
      const hdr=await page.evaluate(()=>{
        const out=[]; const vis=e=>{const r=e.getBoundingClientRect(),c=getComputedStyle(e);return r.width>0&&r.height>0&&c.display!=='none'&&c.visibility!=='hidden'};
        const label=e=>(e.getAttribute('aria-label')||e.textContent||e.name||e.id||e.className||'').trim().replace(/\s+/g,' ').slice(0,40);
        const ids={}; document.querySelectorAll('[id]').forEach(e=>{if(vis(e))ids[e.id]=(ids[e.id]||0)+1});
        Object.entries(ids).filter(([,n])=>n>1).forEach(([id])=>out.push('duplicate-id:'+id));
        const header=document.querySelector('header,.site-header,[class*="header"]');
        if(!header)out.push('header-missing');
        else{
          const hr=header.getBoundingClientRect();
          if(hr.left<-1||hr.right>innerWidth+1||hr.width>innerWidth+1)out.push('header-overflow:'+Math.round(hr.left)+','+Math.round(hr.right)+'>'+innerWidth);
          const controls=[...header.querySelectorAll('a,button,select,input,[role="button"]')].filter(vis);
          const kinds={currency:[],language:[],theme:[]};
          controls.forEach(e=>{const t=(label(e)+' '+(e.className||'')+' '+(e.name||'')+' '+(e.id||'')).toLowerCase();
            if(/currency|\busd\b|\baed\b|\beur\b/.test(t))kinds.currency.push(e);
            if(/language|translate|\ben\b|flag/.test(t))kinds.language.push(e);
            if(/theme|dark|light/.test(t))kinds.theme.push(e);});
          Object.entries(kinds).forEach(([k,v])=>{if(v.length>1)out.push('duplicate-control:'+k+'x'+v.length+':'+v.map(label).join('/'))});
          controls.forEach(e=>{const r=e.getBoundingClientRect();
            if(r.left<-1||r.right>innerWidth+1)out.push('header-overflow:control:'+label(e));});
          for(let i=0;i<controls.length;i++)for(let j=i+1;j<controls.length;j++){
            const a=controls[i].getBoundingClientRect(),b=controls[j].getBoundingClientRect();
            const ox=Math.min(a.right,b.right)-Math.max(a.left,b.left), oy=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);
            if(ox>4&&oy>4&&!controls[i].contains(controls[j])&&!controls[j].contains(controls[i]))
              out.push('header-overlap:'+label(controls[i])+'<>'+label(controls[j]));}
          const logo=header.querySelector('img,svg');
          if(logo&&vis(logo)){const r=logo.getBoundingClientRect();
            if(r.left<-1||r.right>innerWidth+1||r.height<8)out.push('header-overflow:logo-cropped');}
        }
        return out;
      }).catch(e=>['header-guard-error:'+e.message]);
      hdr.forEach(s=>bad.push(s));
    }
    // SPEC-034 interactive-control sweep: every visible control exercised or dummy-flagged.
    if(w===390||w===1440){ // SPEC-036: sweep ALL key pages
      // Sweep the intended page, not wherever a journey (plan-card -> checkout) landed.
      if(new URL(page.url()).pathname!==p){await page.waitForLoadState('load',{timeout:3000}).catch(()=>{});await page.goto(base+p,{waitUntil:'domcontentloaded',timeout:30000}).catch(()=>{});await page.waitForTimeout(800)}
      const sweep=await page.evaluate(()=>{
        const out=[];
        const vis=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'&&s.display!=='none'};
        const label=e=>(e.getAttribute('aria-label')||e.textContent||e.name||e.id||e.className||e.tagName).trim().replace(/\s+/g,' ').slice(0,60);
        const controls=[...document.querySelectorAll('a,button,select,input,textarea,[role="button"],[role="tab"],[aria-haspopup]')].filter(vis);
        if(!controls.length)out.push('interactive-inventory-empty');
        for(const e of controls){ if(e.tagName==='A'){const h=(e.getAttribute('href')||'').trim();
          if(!h||h==='#'||/^javascript:/i.test(h))out.push('dummy-link:'+label(e)); } }
        // Bottom/floating nav is mobile-only by design (hidden >=1024):
        // require it visible on mobile, skip it when hidden on desktop.
        // Active state is required only when a nav item routes to this exact
        // page (destination detail/checkout/support are not nav items); an
        // active item pointing elsewhere is always wrong.
        const nav=document.querySelector('.chilly-bottom-nav,[class*="bottom-nav"],[class*="floating"]');
        if(!nav||!vis(nav)){ if(innerWidth<=768)out.push('bottom-nav-missing-mobile'); }
        else{ const items=[...nav.querySelectorAll('a,button')].filter(vis);
          if(!items.length)out.push('bottom-nav-empty');
          items.forEach(e=>{const h=e.getAttribute('href')||''; if(e.tagName==='A'&&(!h||h==='#'))out.push('bottom-nav-dummy:'+label(e))});
          const norm=u=>{try{return new URL(u,location.href).pathname.replace(/\/?$/,'/')}catch{return ''}};
          const here=norm(location.href);
          const match=items.filter(e=>e.tagName==='A'&&norm(e.href)===here);
          const active=items.filter(e=>e.getAttribute('aria-current')||e.classList.contains('is-active')||e.classList.contains('active'));
          if(match.length&&!active.length)out.push('bottom-nav-no-active-state');
          active.forEach(e=>{if(e.tagName==='A'&&norm(e.href)!==here)out.push('bottom-nav-wrong-active:'+label(e))}); }
        return out;
      }).catch(e=>['interactive-sweep-error:'+e.message]);
      sweep.forEach(s=>bad.push(s));
      // Selects (currency/language) exercised from Node, not inside one
      // page.evaluate: changing currency navigates (?chilly_cur_set=AED),
      // which destroys the evaluate context. Navigation IS the observable
      // effect (navCount), as is a text/storage/cookie change.
      const selCount=await page.evaluate(()=>{const vis=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'&&s.display!=='none'};
        return [...document.querySelectorAll('select')].filter(vis).length}).catch(()=>0);
      for(let i=0;i<selCount;i++){
        const info=await page.evaluate(idx=>{const vis=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'&&s.display!=='none'};
          const sel=[...document.querySelectorAll('select')].filter(vis)[idx];
          if(!sel||sel.options.length<2)return null;
          const label=(sel.getAttribute('aria-label')||sel.name||sel.id||sel.className||'select').trim().slice(0,60);
          return {label,value:sel.value,next:sel.options[sel.selectedIndex===1?0:1].value,
            snap:document.body.innerText.slice(0,4000)+'|'+JSON.stringify({...localStorage})+'|'+document.cookie}},i).catch(()=>null);
        if(!info)continue;
        const navBefore=navCount;
        await page.evaluate(({idx,val})=>{const vis=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'&&s.display!=='none'};
          const sel=[...document.querySelectorAll('select')].filter(vis)[idx]; if(!sel)return;
          sel.value=val; sel.dispatchEvent(new Event('input',{bubbles:true})); sel.dispatchEvent(new Event('change',{bubbles:true}))},{idx:i,val:info.next}).catch(()=>{});
        let after=null;
        for(let t=0;t<9;t++){await page.waitForTimeout(200);await page.waitForLoadState('domcontentloaded',{timeout:2000}).catch(()=>{});
          after=await page.evaluate(()=>document.body.innerText.slice(0,4000)+'|'+JSON.stringify({...localStorage})+'|'+document.cookie).catch(()=>null);
          if(navCount!==navBefore||after!==info.snap)break;}
        if(navCount===navBefore&&after===info.snap)bad.push('select-no-effect:'+info.label);
        // Restore the original value (e.g. currency back to USD) for later checks.
        await page.evaluate(({idx,val})=>{const vis=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'&&s.display!=='none'};
          const sel=[...document.querySelectorAll('select')].filter(vis)[idx]; if(!sel||sel.value===val)return;
          sel.value=val; sel.dispatchEvent(new Event('input',{bubbles:true})); sel.dispatchEvent(new Event('change',{bubbles:true}))},{idx:i,val:info.value}).catch(()=>{});
        await page.waitForTimeout(450); await page.waitForLoadState('domcontentloaded',{timeout:5000}).catch(()=>{});
      }
      if(new URL(page.url()).pathname!==p&&p!=='/checkout/'){await page.goto(base+p,{waitUntil:'domcontentloaded',timeout:30000}).catch(()=>{});await page.waitForTimeout(800)}
      // Toggles/pickers: click must change aria-expanded/class/storage/text
      const toggles=await page.evaluate(async()=>{
        const out=[]; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
        const vis=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'&&s.display!=='none'};
        const label=e=>(e.getAttribute('aria-label')||e.textContent||e.name||e.id||e.className||e.tagName).trim().replace(/\s+/g,' ').slice(0,60);
        const controls=[...document.querySelectorAll('a,button,select,input,textarea,[role="button"],[role="tab"],[aria-haspopup]')].filter(vis);
        const list=controls.filter(e=>e.hasAttribute('aria-haspopup')||e.hasAttribute('aria-expanded')||/currency|language|theme|menu/i.test(label(e)+' '+(e.className||'')));
        for(const e of list.slice(0,12)){ const snap=()=>e.getAttribute('aria-expanded')+'|'+e.className+'|'+document.body.className+'|'+JSON.stringify({...localStorage});
          const b=snap(); try{e.click()}catch{} await sleep(300);
          if(snap()===b&&!document.querySelector('[role="menu"],.chilly-picker-menu,.open,[aria-expanded="true"]'))out.push('toggle-no-effect:'+label(e));
          document.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',bubbles:true})); await sleep(100); }
        return out;
      }).catch(e=>['interactive-sweep-error:'+e.message]);
      toggles.forEach(s=>bad.push(s));
    }
  }catch(e){bad.push('goto:'+e.message)}
  const uniq=[...new Set(bad)]; if(uniq.length){bad.length=0;bad.push(...uniq);fails.push(`${scheme} ${w} ${p}: ${bad.join(' | ')}`); await screenshotPiiSafe(page,`qa-screenshots/fail-${scheme}-${w}${p.replaceAll('/','_')}.png`,p)}
  await Promise.race([ctx.close(),new Promise(r=>setTimeout(r,10000))]);
  console.log('QA-COMBO done',scheme,w,p,((Date.now()-gateT0)/1000).toFixed(1)+'s','fails='+fails.length);
}
const QA_CELL_CONCURRENCY=Math.min(2,Math.max(1,Number(process.env.QA_CELL_CONCURRENCY||2)));
async function runCells(){let nextCell=0;
  await Promise.all(Array.from({length:Math.min(QA_CELL_CONCURRENCY,cells.length)},async()=>{while(nextCell<cells.length){const i=nextCell++;await runCell(...cells[i]);}}));}
// SPEC-041 search-journey guardrail: exact/alias routes, ambiguous filters.
// Runs concurrently with the cell pool (own isolated context, same
// assertions) instead of serially after it on the light-desktop shard.
async function runSearchJourney(){
checkDeadline('search-journey');
for(const [q,expect] of ((schemes.includes('light')&&formFactor!=='mobile')?[['India',/india|destinations/],['UAE',/united-arab-emirates/],['United',/destinations/]]:[])){
  console.log('QA-COMBO start search',q,((Date.now()-gateT0)/1000).toFixed(1)+'s');
  const ctx=await pwBrowser.newContext({viewport:{width:390,height:844}});
  const page=await ctx.newPage(); guardEvaluate(page,'search '+q);
  try{ await page.goto(base+'/?s='+encodeURIComponent(q),{waitUntil:'domcontentloaded',timeout:30000});
    await page.waitForTimeout(800);
    const txt=(await page.evaluate(()=>document.body.innerText)).toLowerCase();
    if(!expect.test(page.url()))fails.push(`search-journey:${q} wrong-url:${page.url()}`);
    if(q==='UAE'&&!txt.includes('united arab emirates'))fails.push('search-journey:UAE destination-not-visible');
    if(q==='United'&&!(txt.includes('united arab emirates')&&txt.includes('united kingdom')&&txt.includes('united states')))fails.push('search-journey:United missing-united-destinations');
    if(q==='India'&&!(txt.includes('india')||txt.includes('no destinations match')))fails.push('search-journey:India neither-destination-nor-honest-nomatch');
  }catch(e){fails.push('search-journey:'+q+':'+e.message)}
  await ctx.close();
}}
// ALP-8 (#91) logged-in checkout: session from QA_STORAGE_STATE (exported
// after email-code login, secret-mounted file) or QA_TEST_USER/QA_TEST_PASS
// via the WooCommerce login form. Env/secret only, never logged, no order
// placed (dry-run ON). QA_REQUIRE_LOGGED_IN=1 fails closed when neither is
// set, so a scheduled full-matrix run cannot silently skip this cell.
async function runLoggedInCheckout(){
  const user=process.env.QA_TEST_USER, pass=process.env.QA_TEST_PASS, state=process.env.QA_STORAGE_STATE;
  if(!state&&!(user&&pass)){
    if(process.env.QA_REQUIRE_LOGGED_IN==='1')fails.push('logged-in-checkout: QA_STORAGE_STATE or QA_TEST_USER/QA_TEST_PASS not set (fail-closed)');
    else console.log('SKIP-LOGGED-IN: QA_STORAGE_STATE/QA_TEST_USER/QA_TEST_PASS not set (throwaway staging account required)');
    return;
  }
  if(!credentialHostAllowed(base)){fails.push('logged-in-checkout: credential host not allowlisted (test.blackbyte.net only); refusing to send QA credentials/storage state');return}
  checkDeadline('logged-in-checkout');
  console.log('QA-COMBO start logged-in-checkout 390 light');
  const ctx=await pwBrowser.newContext({viewport:{width:390,height:844},...(state?{storageState:state}:{})});
  const page=await ctx.newPage(); guardEvaluate(page,'logged-in-checkout');
  try{
    if(!state){
      await page.goto(base+'/my-account/',{waitUntil:'domcontentloaded',timeout:30000});
      if(!credentialHostAllowed(page.url()))throw new Error('credential host not allowlisted after redirect; refusing to fill QA credentials');
      const form=page.locator('form.woocommerce-form-login').first();
      if(!(await form.count()))throw new Error('password-login-form-missing (email-code only: provide QA_STORAGE_STATE)');
      await form.locator('input[name="username"]').fill(user);
      await form.locator('input[name="password"]').fill(pass);
      await Promise.all([page.waitForLoadState('domcontentloaded',{timeout:30000}).catch(()=>{}),form.locator('button[name="login"],button[type="submit"]').first().click()]);
      await page.waitForTimeout(800);
    }
    await page.goto(base+'/checkout/',{waitUntil:'domcontentloaded',timeout:30000});
    if(!credentialHostAllowed(page.url()))throw new Error('credential host not allowlisted at checkout; session not used off-allowlist');
    await page.waitForTimeout(800);
    const info=await page.evaluate(()=>({loggedIn:document.body.classList.contains('logged-in')||!!document.querySelector('a[href*="logout"]'),overflow:document.documentElement.scrollWidth>document.documentElement.clientWidth+1}));
    const path=new URL(page.url()).pathname;
    if(!info.loggedIn)fails.push('logged-in-checkout: session not logged in at '+path);
    // Empty cart redirects /checkout/ -> /cart/ (expected); a login
    // redirect or any other landing is a failure. No order is placed.
    if(path!=='/checkout/'&&path!=='/cart/')fails.push('logged-in-checkout: unexpected landing '+path);
    if(info.overflow)fails.push('logged-in-checkout: horizontal overflow at 390');
    console.log('SCREENSHOT-DROPPED-PII: logged-in-checkout (no screenshot of authenticated page)');
  }catch(e){fails.push('logged-in-checkout:'+e.message)}
  await Promise.race([ctx.close(),new Promise(r=>setTimeout(r,10000))]);
  console.log('QA-COMBO done logged-in-checkout fails='+fails.length);
}
await Promise.all([runCells(),runSearchJourney(),runLoggedInCheckout()]);
await Promise.race([pwBrowser.close(),new Promise(r=>setTimeout(r,10000))]);
console.log(`QA gate finished in ${elapsed()}s, cells=${cellNo}, fails=${fails.length}`);
if(fails.length){console.error('QA GATE FAILED\n'+fails.join('\n'));process.exit(1)}
console.log('QA GATE PASS: adaptive widths, light/dark, images, console, network, overflow, zero Gravatar');
