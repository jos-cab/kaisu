/* The website in a real browser: every tool, the keyboard, no connection, accessibility.
     npm install --no-save playwright-core axe-core        once; any installed Chrome or Chromium is used. NODE_PATH also works
     python3 site/build.py && node tests/browser.mjs                       the local build
     node tests/browser.mjs https://jos-cab.github.io/kaisu/               the published site
   Options: --browser=firefox|webkit|chromium   --skip-axe */
import {createRequire} from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path'; import {fileURLToPath} from 'url';
const RA = path.dirname(path.dirname(fileURLToPath(import.meta.url))), args = process.argv.slice(2), opt = n => args.find(a => a.startsWith('--' + n))?.split('=')[1], kind = opt('browser') || 'chromium';
const load = n => { try { return createRequire(RA + '/')(n); } catch { return null; } };
const pw = load('playwright-core') || load('playwright'), axe = args.includes('--skip-axe') ? null : load('axe-core'); if (!pw) { console.error('playwright-core is not installed'); process.exit(2); }
let BASE = args.find(a => /^https?:/.test(a)), server;
if (!BASE) { const D = RA + '/site/dist', T = {html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', json: 'application/json', svg: 'image/svg+xml', png: 'image/png', mp3: 'audio/mpeg', woff2: 'font/woff2', webmanifest: 'application/manifest+json'};
  server = http.createServer((q, r) => { let f = path.normalize(decodeURIComponent(new URL(q.url, 'http://x').pathname)).replace(/^\/kaisu/, ''), c = 200; f = D + f; if (f.endsWith('/')) f += 'index.html'; if (!fs.existsSync(f) || !fs.statSync(f).isFile()) { f = D + '/404.html'; c = 404; } r.writeHead(c, {'content-type': T[f.split('.').pop()] || 'application/octet-stream'}); fs.createReadStream(f).pipe(r); });
  await new Promise(r => server.listen(0, '127.0.0.1', r)); BASE = `http://localhost:${server.address().port}/kaisu/`; }
const launch = async () => { const o = kind === 'chromium' ? {args: ['--autoplay-policy=no-user-gesture-required']} : {}; try { return await pw[kind].launch(o); } catch (e) { if (kind !== 'chromium') throw e; return pw.chromium.launch({...o, channel: 'chrome'}); } };
const b = await launch(), errs = []; let bad = 0; const ok = (c, m, x = '') => { console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${x !== '' ? ` (${String(x).replace(/\s+/g, ' ').slice(0, 150)})` : ''}`); if (!c) bad++; };
const page = async (u, o = {}) => { const c = await b.newContext({viewport: {width: 1280, height: 850}, serviceWorkers: 'block', ...o}), g = await c.newPage(); g.setDefaultTimeout(15000); g.on('console', m => m.type() === 'error' && errs.push(u + ' ' + m.text())); g.on('pageerror', e => errs.push(u + ' ' + e.message)); g.on('response', r => r.status() >= 400 && errs.push(`${u} ${r.status()} ${r.url()}`)); await g.goto(BASE + u, {waitUntil: 'networkidle'}); return g; };
const see = (g, s, re) => g.waitForFunction(([s, re]) => { const e = document.querySelector(s); return e && new RegExp(re).test(e.innerText); }, [s, re.source]).then(() => true, () => false), text = (g, s) => g.locator(s).first().innerText();
const T = {
  async 'first page'() {
    const g = await page(''); await g.locator('[data-mix] label', {hasText: 'ellos'}).click(); await g.locator('[data-mix] label', {hasText: 'después'}).click(); ok(await see(g, '.mixed', /gu wal man[^]*Querrán agua/), 'two inks: gu wal man');
    await g.locator('.mixed .play').click(); ok(await see(g, '.dock', /gu[^]*wal[^]*man/), 'the player shows the words'); const a = await g.waitForFunction(() => document.querySelector('.dock .on, .dock [aria-current]'), null, {timeout: 8000}).then(() => true, () => false); ok(a, 'a word is marked while it sounds');
    await g.keyboard.press('Home'); const g2 = await page(''); await g2.keyboard.press('Tab'); ok(/contenido/i.test(await g2.evaluate(() => document.activeElement.textContent)), 'the first stop of the keyboard skips to the content'); const ring = []; for (let i = 0; i < 12; i++) { await g2.keyboard.press('Tab'); ring.push(await g2.evaluate(() => { const s = getComputedStyle(document.activeElement); return s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) >= 2; })); } ok(ring.every(Boolean), 'focus is always visible');
    const dark = () => g2.evaluate(() => getComputedStyle(document.body).backgroundColor), d0 = await dark(); await g2.locator('.theme:visible').first().click(); const d1 = await dark(); await g2.reload(); ok(d0 !== d1 && await dark() === d1, 'the theme changes and is remembered', d0 + ' → ' + d1);
  },
  async dictionary() {
    const g = await page('diccionario/'); for (const [q, w] of [['casas', 'jen'], ['comer', 'ton'], ['AGUA', 'man'], ['water', 'man'], ['mansai', 'mansai']]) { await g.fill('#q', q); ok(await see(g, '.hits li', new RegExp('\\b' + w + '\\b')), `${q} → ${w}`); }
    await g.fill('#q', 'twin'); await see(g, '.hits li', /twin/); await g.keyboard.press('Enter'); ok(await see(g, '.entry h2', /^twin$/), 'Enter opens the entry'); await g.fill('#q', 'xyzzy'); ok(await see(g, '.hits', /No hay resultados/), 'nothing found is explained'); await g.fill('#q', ''); await g.selectOption('#fk', 'c'); ok(await see(g, '.count', /^414 /), 'filter of compounds'); await g.selectOption('#fk', ''); ok(await see(g, '.count', /^1037 /), 'all the words');
    const ms = await g.evaluate(async () => { const q = document.querySelector('#q'), t = []; for (const w of ['a', 'ca', 'agua', 'to', 'p']) { q.value = w; const s = performance.now(); await new Promise(r => { new MutationObserver((_, o) => { o.disconnect(); r(); }).observe(document.querySelector('.hits'), {childList: true}); q.dispatchEvent(new Event('input')); }); t.push(performance.now() - s - 70); } return Math.max(...t); }); ok(ms < 120, 'a search is immediate', ms.toFixed(0) + ' ms');
    const m = await page('diccionario/#man', {viewport: {width: 390, height: 800}, hasTouch: true}); ok(!await m.locator('.hits').isVisible() && await m.locator('.entry h2').isVisible(), 'phone: one entry'); await m.click('.back'); ok(await m.locator('.hits').waitFor().then(() => true, () => false), 'phone: back to the list'); await m.locator('button', {hasText: 'Menú'}).click(); ok(await m.locator('nav a', {hasText: 'Traductor'}).first().isVisible(), 'phone: menu');
  },
  async translator() {
    const g = await page('traductor/'), run = async (t, re) => { await g.fill('#text', t); await g.keyboard.press('Enter'); return see(g, '.res', re); };
    ok(await run('Quiero agua.', /mi wal man\.[^]*Verificada/), 'Spanish → Kaisu'); ok(await g.locator('.detail table').count() === 1 && /Reglas usadas/.test(await text(g, '.detail')), 'analysis and rules'); await g.click('.swap'); ok(await see(g, '.res', /Quiero agua/), 'swap translates back'); await g.click('.swap'); await see(g, '.res', /mi wal man/); await g.click('.clear'); ok(await g.inputValue('#text') === '', 'clear');
    ok(await run('Quiero un zzzz.', /No traducida/) && /zzzz/.test(await text(g, '.detail')), 'an unknown word is named'); await g.locator('.try [data-from=kaisu]').last().click(); ok(await see(g, '.res .big', /quedamos/), 'example from Kaisu'); ok(await g.evaluate(() => /[?&]k=/.test(location.search)), 'a translation has an address');
    const x = await page('traductor/?es=%3Cimg%20src%3Dx%20onerror%3Dalert(1)%3E'); await see(x, '.res', /./); await x.waitForTimeout(400); ok(await x.locator('.res img, .detail img').count() === 0, 'text from the address is never code');
  },
  async course() {
    const g = await page('aprender/gramatica/'), q = g.locator('.quiz').first(); await q.locator('button').first().click(); let n = 0;
    while (await q.locator('.score').count() === 0 && n++ < 12) { if (await q.locator('.options .opt').count()) await q.locator('.options .opt').first().click(); else { for (let i = await q.locator('.bank .opt').count(); i > 0; i--) await q.locator('.bank .opt:not([disabled])').first().click(); await q.locator('[data-do=check]').click(); } await q.locator('.next').click(); }
    ok(await q.locator('.score').count() === 1, 'an exercise can be finished'); await g.goto(BASE + 'aprender/'); ok(await see(g, '.progress', /Llevas 1 de 12/), 'progress is remembered');
  },
  async laboratories() {
    const g = await page('pronunciacion/'); await g.fill('[data-lab=say] textarea', 'mi wal pizza'); await g.click('[data-lab=say] button'); ok(await see(g, '[data-lab=say] .out', /no usa «z»/), 'why a word cannot be said'); await g.locator('[data-lab=syllable] label').filter({hasText: /^p$/}).first().click(); ok(await see(g, '.made p', /\/pja\//), 'a syllable is put together');
    const e = await page('escritura/'), L = '[data-lab=signs] '; await e.fill(L + 'input', 'hola'); ok(await see(e, L + '.paperline', /ho la/), 'why a word cannot be written'); await e.fill(L + 'input', 'jen hwal mo'); await e.waitForSelector(L + '.paperline svg'); const [d] = await Promise.all([e.waitForEvent('download'), e.locator('[data-act=svg]').click()]); ok(d.suggestedFilename() === 'jen-hwal-mo.svg', 'signs saved as a picture');
    const c = await page('benchmarks/'); await c.selectOption('#bl', 'en'); ok(await c.locator('.pairs p[lang=en]').count() > 5, 'messages of the comparison');
  },
  async 'no connection'() {
    if (kind !== 'chromium') return; const c = await b.newContext(), g = await c.newPage(); await g.goto(BASE); ok(await Promise.race([g.evaluate(() => navigator.serviceWorker.ready.then(() => true)), new Promise(r => setTimeout(r, 25000, false))]), 'the site is kept on the device'); await c.setOffline(true);
    await g.goto(BASE + 'traductor/?es=Quiero%20agua'); ok(await see(g, '.res', /mi wal man/), 'translator'); await g.goto(BASE + 'diccionario/#jen'); ok(await see(g, '.entry h2', /^jen$/), 'dictionary'); await g.goto(BASE + 'aprender/oraciones/'); ok(/oraciones/.test(await g.title()), 'a lesson never opened before');
  },
  async accessibility() {
    if (!axe) { console.log('     axe-core is not installed: accessibility was not checked'); return; }
    await Promise.all(['light', 'dark'].map(async t => { for (const u of ['', 'aprender/', 'aprender/gramatica/', 'diccionario/#nolsel', 'traductor/?es=No%20puedo%20dormir.%20Quiero%20un%20zzz.', 'benchmarks/', 'escritura/', 'pronunciacion/', 'acerca/', 'contribuir/', 'en/writing/']) { const g = await page(u, {colorScheme: t, reducedMotion: 'reduce', viewport: {width: t === 'dark' ? 390 : 1280, height: 850}}); await g.evaluate(axe.source); const v = await g.evaluate(() => axe.run(document, {runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'best-practice']}).then(r => r.violations.map(v => `${v.id}: ${v.nodes[0].target}`))), wide = await g.evaluate(() => document.documentElement.scrollWidth - innerWidth); ok(!v.length && wide <= 0, `${t}, ${u.split('?')[0] || 'first page'}`, v.join('; ') + (wide > 0 ? ` ${wide}px too wide` : '')); await g.context().close(); } }));
  },
};
await Promise.all(Object.entries(T).map(([n, f]) => f().catch(e => ok(false, n, e.message)))); ok(!errs.length, 'no errors in the console and nothing missing', errs.slice(0, 6).join(' | '));
await b.close(); server?.close(); console.log(bad ? `${bad} FAILED` : 'ALL CORRECT'); process.exit(bad ? 1 : 0);
