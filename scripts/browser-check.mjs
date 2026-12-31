#!/usr/bin/env node
/**
 * 真实浏览器渲染检查（Microsoft Edge headless + CDP，Node 22 内置 WebSocket/fetch）。
 * 用法：先启动 python -m http.server 8000，再运行：
 *     node scripts/browser-check.mjs --all          # 全量 113 页 × 3 档视口
 *     node scripts/browser-check.mjs                # 大站点自动抽样
 * Starglow 版：导航为 Photographs（7 系列子菜单）+ About Me + 配色圆点，联系入口在页脚大号邮箱。
 * 只读取页面、不修改任何站点文件。输出聚合 JSON（stdout），便于存档复核。
 */
import { spawn } from 'node:child_process';
import { mkdtempSync, rmSync, readdirSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const EDGE = 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe';
const BASE = process.env.BASE_URL || 'http://127.0.0.1:8000';
const PORT = 9223;
const VIEWPORTS = [[1440, 900], [768, 1024], [375, 812]];

function discoverPages() {
  const out = [];
  const walk = (dir, prefix = '') => {
    for (const ent of readdirSync(dir, { withFileTypes: true })) {
      if (ent.name === 'docs' || ent.name === '.git') continue;
      const rel = prefix ? `${prefix}/${ent.name}` : ent.name;
      if (ent.isDirectory()) walk(join(dir, ent.name), rel);
      else if (ent.name.endsWith('.html')) out.push(rel);
    }
  };
  walk(process.cwd());
  return out.sort();
}
const ALL_PAGES = discoverPages();
const PAGES = process.argv.includes('--all') || ALL_PAGES.length <= 30
  ? ALL_PAGES
  : ALL_PAGES.filter((p, i) => !p.startsWith('photo/') || i % 10 === 0).slice(0, 40);

const seriesJson = JSON.parse(readFileSync('data/series.json', 'utf-8'));
const photosJson = JSON.parse(readFileSync('data/photos.json', 'utf-8'));
const countBySeriesSlug = {};
for (const s of seriesJson) {
  countBySeriesSlug[s.slug] = photosJson.filter(p => p.seriesId === s.id).length;
}

const userData = mkdtempSync(join(tmpdir(), 'edge-audit-'));
const edge = spawn(EDGE, [
  '--headless=new', '--no-sandbox', '--disable-gpu', '--disable-dev-shm-usage',
  `--remote-debugging-port=${PORT}`, `--user-data-dir=${userData}`,
  '--no-first-run', '--no-default-browser-check', 'about:blank',
], { stdio: 'ignore' });

async function waitForTarget() {
  for (let i = 0; i < 80; i++) {
    try {
      const r = await fetch(`http://127.0.0.1:${PORT}/json/list`);
      const list = await r.json();
      const t = list.find(x => x.type === 'page');
      if (t) return t.webSocketDebuggerUrl;
    } catch {}
    await new Promise(r => setTimeout(r, 200));
  }
  throw new Error('Edge CDP target not ready');
}

function connect(wsUrl) {
  return new Promise((resolve, reject) => {
    const ws = new WebSocket(wsUrl);
    const pending = new Map();
    const events = { console: [], exception: [], failed: [] };
    let seq = 0;
    ws.onopen = () => resolve({
      send(method, params = {}) {
        const id = ++seq;
        return new Promise((res, rej) => {
          pending.set(id, { res, rej });
          ws.send(JSON.stringify({ id, method, params }));
        });
      },
      events,
      close() { ws.close(); },
    });
    ws.onerror = reject;
    ws.onmessage = e => {
      const m = JSON.parse(e.data);
      if (m.id && pending.has(m.id)) {
        const p = pending.get(m.id);
        pending.delete(m.id);
        m.error ? p.rej(new Error(m.error.message)) : p.res(m.result);
      } else if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') {
        events.console.push(m.params.args.map(a => a.value ?? a.description).join(' '));
      } else if (m.method === 'Runtime.exceptionThrown') {
        events.exception.push(m.params.exceptionDetails.text + ' ' + (m.params.exceptionDetails.exception?.description || ''));
      } else if (m.method === 'Network.responseReceived' && m.params.response.status >= 400) {
        events.failed.push(`${m.params.response.status} ${m.params.response.url}`);
      }
    };
  });
}

async function evaluate(cdp, expr) {
  const r = await cdp.send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true });
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.text + ' ' + (r.exceptionDetails.exception?.description || ''));
  return r.result.value;
}

async function goto(cdp, url) {
  await cdp.send('Page.navigate', { url });
  for (let i = 0; i < 40; i++) {
    await new Promise(r => setTimeout(r, 80));
    try {
      const ready = await evaluate(cdp, 'document.readyState === "complete" && location.href === ' + JSON.stringify(url));
      if (ready) { await new Promise(r => setTimeout(r, 380)); return; }
    } catch {}
  }
  throw new Error('navigate timeout: ' + url);
}

async function key(cdp, key, code, vk) {
  await cdp.send('Input.dispatchKeyEvent', { type: 'keyDown', key, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: vk });
  await cdp.send('Input.dispatchKeyEvent', { type: 'keyUp', key, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: vk });
}

async function main() {
  const wsUrl = await waitForTarget();
  const cdp = await connect(wsUrl);
  await cdp.send('Page.enable');
  await cdp.send('Runtime.enable');
  await cdp.send('Network.enable');

  const issues = [];
  const stats = {
    runs: 0, consoleErrors: 0, exceptions: 0, failedRequests: 0, brokenImgs: 0,
    overflow: 0, h1Violations: 0, landmarkViolations: 0, cardCountViolations: 0,
    totalImgsLoaded: 0, totalPhotoCards: 0, totalGates: 0,
  };
  const viewportSummary = {};

  for (const [w, h] of VIEWPORTS) {
    await cdp.send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: w < 500 });
    let vpErrors = 0;
    for (const page of PAGES) {
      cdp.events.console.length = 0;
      cdp.events.exception.length = 0;
      cdp.events.failed.length = 0;
      await goto(cdp, `${BASE}/${page}`);
      const s = await evaluate(cdp, `(() => ({
        h1: document.querySelectorAll('h1').length,
        scrollWidth: document.documentElement.scrollWidth,
        innerWidth: window.innerWidth,
        brokenImgs: [...document.images].filter(i => i.complete && i.naturalWidth === 0).length,
        imgs: document.images.length,
        loadedImgs: [...document.images].filter(i => i.complete && i.naturalWidth > 0).length,
        cards: document.querySelectorAll('.photo-trigger').length,
        gates: document.querySelectorAll('.cat-cover').length,
        navItems: document.querySelectorAll('.site-nav a').length,
        contactRefs: document.querySelectorAll('a[href*="contact.html"]').length,
        landmarks: ['header','nav','main','footer'].map(t => document.querySelectorAll(t).length).join(',')
      }))()`);
      const errs = [...cdp.events.console, ...cdp.events.exception, ...cdp.events.failed];
      const overflow = s.scrollWidth > s.innerWidth;
      const lm = s.landmarks.split(',').map(Number);
      if (overflow) stats.overflow++;
      if (s.h1 !== 1) stats.h1Violations++;
      if (lm[2] !== 1 || lm[0] < 1 || lm[1] < 1 || lm[3] < 1) stats.landmarkViolations++;
      stats.runs++;
      stats.consoleErrors += cdp.events.console.length;
      stats.exceptions += cdp.events.exception.length;
      stats.failedRequests += cdp.events.failed.length;
      stats.brokenImgs += s.brokenImgs;
      stats.totalImgsLoaded += s.loadedImgs;
      stats.totalGates += s.gates;
      stats.totalPhotoCards += s.cards;
      vpErrors += errs.length;
      let cardIssue = null;
      if (page.startsWith('series/')) {
        const slug = page.slice('series/'.length, -'.html'.length);
        if (s.cards !== countBySeriesSlug[slug]) { cardIssue = `cards ${s.cards} != ${countBySeriesSlug[slug]}`; stats.cardCountViolations++; }
      }
      if (overflow || errs.length || s.brokenImgs || s.h1 !== 1 || cardIssue) {
        issues.push({ page, viewport: `${w}x${h}`, overflow, scrollWidth: s.scrollWidth, innerWidth: s.innerWidth, errs, brokenImgs: s.brokenImgs, h1: s.h1, cardIssue });
      }
    }
    viewportSummary[`${w}x${h}`] = { pages: PAGES.length, errors: vpErrors };
  }

  // 1) 移动端 Photographs 子菜单（375px）：点击展开→Esc 关闭→焦点回链接
  await cdp.send('Emulation.setDeviceMetricsOverride', { width: 375, height: 812, deviceScaleFactor: 1, mobile: true });
  await goto(cdp, `${BASE}/index.html`);
  await evaluate(cdp, `(() => {
    const link = document.getElementById('nav-photographs-link');
    if (link) { link.focus(); link.click(); }
    return true;
  })()`);
  await new Promise(r => setTimeout(r, 600));
  const mobileMenu = await evaluate(cdp, `(() => {
    const link = document.getElementById('nav-photographs-link');
    const sub = document.getElementById('nav-sub');
    const item = document.getElementById('nav-photographs');
    if (!link || !sub || !item) return { missing: true };
    const cs = getComputedStyle(sub);
    return {
      expanded: link.getAttribute('aria-expanded'),
      itemOpen: item.classList.contains('open'),
      navVisible: cs.visibility === 'visible' && parseFloat(cs.opacity) > 0.5,
      subLinks: sub.querySelectorAll('a').length,
      focusOnLink: document.activeElement === link
    };
  })()`);
  await key(cdp, 'Escape', 'Escape', 27);
  await new Promise(r => setTimeout(r, 150));
  const mobileMenuAfterEsc = await evaluate(cdp, `({
    expanded: document.getElementById('nav-photographs-link').getAttribute('aria-expanded'),
    itemOpen: document.getElementById('nav-photographs').classList.contains('open'),
    focusBackOnLink: document.activeElement === document.getElementById('nav-photographs-link'),
    categories: document.querySelectorAll('.cat-cover').length,
    paletteBtn: !!document.getElementById('palette-btn'),
    skipLink: !!document.querySelector('.skip-link')
  })`);

  // 1b) 随机配色（空格键/圆点按钮）：连点 5 次无相邻重复 + localStorage 记忆
  const paletteBefore = await evaluate(cdp, `({ p: document.documentElement.getAttribute('data-palette'), stored: localStorage.getItem('jz-palette') })`);
  const paletteSeq = [];
  for (let i = 0; i < 5; i++) {
    await evaluate(cdp, `document.getElementById('palette-btn').click(); true`);
    await new Promise(r => setTimeout(r, 90));
    paletteSeq.push(await evaluate(cdp, `document.documentElement.getAttribute('data-palette')`));
  }
  const paletteAfter = await evaluate(cdp, `({
    p: document.documentElement.getAttribute('data-palette'),
    stored: localStorage.getItem('jz-palette'),
    live: (document.getElementById('palette-live') || {}).textContent || ''
  })`);
  const palette = {
    before: paletteBefore,
    clicks: paletteSeq,
    noRepeat: paletteSeq.every((v, i) => (i === 0 ? v !== paletteBefore.p : v !== paletteSeq[i - 1])),
    after: paletteAfter,
    persisted: paletteAfter.stored === paletteAfter.p
  };

  // 2) 灯箱：键盘 / 焦点 / ARIA（系列 nian 24 张，1440px）
  await cdp.send('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false });
  await goto(cdp, `${BASE}/series/nian.html`);
  const beforeOpen = await evaluate(cdp, `({ cards: document.querySelectorAll('.photo-trigger').length, triggers: document.querySelectorAll('.photo-trigger').length })`);
  const lb = await evaluate(cdp, `(() => {
    const t = document.querySelector('.photo-trigger');
    window.__trigger = t;
    t.click();
    const d = document.getElementById('lightbox');
    return {
      exists: !!d,
      role: d && d.getAttribute('role'),
      ariaModal: d && d.getAttribute('aria-modal'),
      label: d && d.getAttribute('aria-label'),
      hidden: d && d.getAttribute('aria-hidden'),
      focusInside: d ? d.contains(document.activeElement) : false,
      counter: d && d.querySelector('.lightbox-counter') && d.querySelector('.lightbox-counter').textContent,
      title: d && d.querySelector('.lightbox-title') && d.querySelector('.lightbox-title').textContent,
      detailHref: d && d.querySelector('.lightbox-detail') && d.querySelector('.lightbox-detail').getAttribute('href'),
      exifCount: d ? d.querySelectorAll('.lightbox-exif-row').length : 0,
      live: d ? d.querySelector('[aria-live]') && d.querySelector('[aria-live]').getAttribute('aria-live') : null,
      bodyLocked: document.body.classList.contains('is-lightbox-open')
    };
  })()`);
  const afterArrow = async (k, code, vk) => {
    await key(cdp, k, code, vk);
    await new Promise(r => setTimeout(r, 120));
    return evaluate(cdp, `({ counter: document.querySelector('#lightbox .lightbox-counter').textContent, title: document.querySelector('#lightbox .lightbox-title').textContent })`);
  };
  const lbRight = await afterArrow('ArrowRight', 'ArrowRight', 39);
  const lbEnd = await afterArrow('End', 'End', 35);
  const lbRightAtEnd = await afterArrow('ArrowRight', 'ArrowRight', 39);
  const lbHome = await afterArrow('Home', 'Home', 36);
  const lbLeftAtStart = await afterArrow('ArrowLeft', 'ArrowLeft', 37);
  const focusTrap = await evaluate(cdp, `(() => {
    const d = document.getElementById('lightbox');
    const f = [...d.querySelectorAll('a[href],button:not([disabled]),[tabindex]:not([tabindex="-1"])')].filter(x => x.offsetParent !== null);
    if (!f.length) return { focusables: 0 };
    f[f.length - 1].focus();
    const last = document.activeElement;
    return { focusables: f.length, firstText: (f[0].textContent || f[0].getAttribute('aria-label') || '').trim().slice(0, 20), lastWasLast: last === f[f.length - 1] };
  })()`);
  await key(cdp, 'Tab', 'Tab', 9);
  await new Promise(r => setTimeout(r, 100));
  const trapWrap = await evaluate(cdp, `(() => {
    const d = document.getElementById('lightbox');
    return { focusInsideAfterTab: d.contains(document.activeElement), activeTag: document.activeElement.tagName, activeLabel: (document.activeElement.getAttribute('aria-label') || document.activeElement.textContent || '').trim().slice(0, 20) };
  })()`);
  await key(cdp, 'Escape', 'Escape', 27);
  await new Promise(r => setTimeout(r, 150));
  const lbClosed = await evaluate(cdp, `({
    exists: !!document.getElementById('lightbox'),
    hiddenProp: document.getElementById('lightbox') ? document.getElementById('lightbox').hidden : null,
    isOpenClass: document.getElementById('lightbox') ? document.getElementById('lightbox').classList.contains('is-open') : null,
    focusReturned: document.activeElement === window.__trigger,
    bodyLocked: document.body.classList.contains('is-lightbox-open')
  })`);

  // 3) 灯箱触屏滑动（375px）：左滑下一张、右滑上一张
  await cdp.send('Emulation.setDeviceMetricsOverride', { width: 375, height: 812, deviceScaleFactor: 1, mobile: true });
  await cdp.send('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 1 });
  await goto(cdp, `${BASE}/series/nian.html`);
  await evaluate(cdp, `document.querySelector('.photo-trigger').click(); true`);
  // 轮询等待灯箱就绪（大图封面加载后 200ms 固定等待偶发不够）
  for (let i = 0; i < 20; i++) {
    const ready = await evaluate(cdp, `!!document.querySelector('#lightbox .lightbox-counter')`);
    if (ready) break;
    await new Promise(r => setTimeout(r, 100));
  }
  const swipe = async (x1, x2) => {
    const y = 400;
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: x1, y, id: 1 }] });
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x: (x1 + x2) / 2, y, id: 1 }] });
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x: x2, y, id: 1 }] });
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
    await new Promise(r => setTimeout(r, 250));
    return evaluate(cdp, `({ counter: document.querySelector('#lightbox .lightbox-counter').textContent, open: !!document.getElementById('lightbox'), openClass: document.body.classList.contains('is-lightbox-open') })`);
  };
  const swipeBefore = await evaluate(cdp, `({ counter: (document.querySelector('#lightbox .lightbox-counter') || {}).textContent || null })`);
  const swipeNext = await swipe(310, 180);
  const swipePrev = await swipe(80, 220);
  await key(cdp, 'Escape', 'Escape', 27);
  await new Promise(r => setTimeout(r, 120));
  const swipeClosed = await evaluate(cdp, `({ open: document.body.classList.contains('is-lightbox-open'), focusBack: !!document.querySelector('.photo-trigger') && document.activeElement === document.querySelector('.photo-trigger') })`);

  // 4) 联系入口（页脚大号邮箱 · 按 js/config.js 真实配置校验 mailto，且全站无 contact.html 链接）
  await goto(cdp, `${BASE}/index.html`);
  const contact = await evaluate(cdp, `(() => {
    const cfg = window.SITE_CONFIG || {};
    const hrefs = [...document.querySelectorAll('a[href^="mailto:"]')].map(a => a.getAttribute('href'));
    const expectedHref = cfg.email ? ('mailto:' + cfg.email + '?subject=' + encodeURIComponent(cfg.emailSubject || '')) : null;
    return {
      location: 'footer .foot-mail',
      mailtoCount: hrefs.length,
      mailtoHref: hrefs[0] || null,
      expectedHref: expectedHref,
      copyBtn: !!document.querySelector('.copy-email'),
      footerCopyright: (document.querySelector('.foot-meta span') || {}).textContent || null,
      brandText: (document.querySelector('.brand') || {}).textContent.trim(),
      contactPageLinks: document.querySelectorAll('a[href*="contact.html"]').length,
      ok: cfg.email ? (hrefs.includes(expectedHref) && !!document.querySelector('.copy-email') && document.querySelectorAll('a[href*="contact.html"]').length === 0) : (hrefs.length === 0)
    };
  })()`);

  // 5) 性能实测（本地无节流：首屏传输字节 / LCP / CLS）
  await cdp.send('Emulation.setTouchEmulationEnabled', { enabled: false });
  await cdp.send('Page.addScriptToEvaluateOnNewDocument', { source: `
    window.__lcp = 0; window.__cls = 0;
    try {
      new PerformanceObserver(list => { for (const e of list.getEntries()) window.__lcp = e.startTime; }).observe({ type: 'largest-contentful-paint', buffered: true });
      new PerformanceObserver(list => { for (const e of list.getEntries()) if (!e.hadRecentInput) window.__cls += e.value; }).observe({ type: 'layout-shift', buffered: true });
    } catch (e) {}
  ` });
  const perf = {};
  for (const [w, h] of [[1440, 900], [375, 812]]) {
    await cdp.send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: w < 500 });
    for (const page of ['index.html', 'series/nian.html', 'photo/p-2026-001.html']) {
      await goto(cdp, `${BASE}/${page}`);
      await new Promise(r => setTimeout(r, 400));
      perf[`${page} @ ${w}x${h}`] = await evaluate(cdp, `(() => {
        const res = performance.getEntriesByType('resource');
        const nav = performance.getEntriesByType('navigation')[0] || {};
        const sum = (arr, k) => arr.reduce((a, e) => a + (e[k] || 0), 0);
        const byName = {};
        res.forEach(r => { byName[r.name.split('/').pop()] = Math.round(r.encodedBodySize || 0); });
        const imgs = [...document.images].filter(i => i.complete && i.naturalWidth > 0);
        const firstScreen = [...document.images].filter(i => { const r = i.getBoundingClientRect(); return r.top < window.innerHeight && r.bottom > 0; });
        const firstScreenBytes = firstScreen.reduce((a, i) => a + (byName[(i.currentSrc || i.src || '').split('/').pop()] || 0), 0);
        return {
          resources: res.length,
          htmlBytes: Math.round(nav.encodedBodySize || 0),
          totalEncodedBytes: Math.round((nav.encodedBodySize || 0) + sum(res, 'encodedBodySize')),
          imgRequests: res.filter(r => r.initiatorType === 'img').length,
          imgBytes: Math.round(res.filter(r => r.initiatorType === 'img').reduce((a, r) => a + (r.encodedBodySize || 0), 0)),
          loadedImgEls: imgs.length,
          firstScreenImgs: firstScreen.length,
          firstScreenImgBytes: firstScreenBytes,
          eagerImgs: [...document.images].filter(i => i.loading === 'eager').length,
          lazyImgs: [...document.images].filter(i => i.loading === 'lazy').length,
          lcpMs: Math.round(window.__lcp || 0),
          cls: Math.round((window.__cls || 0) * 1000) / 1000,
          domContentLoadedMs: Math.round(nav.domContentLoadedEventEnd || 0),
          loadMs: Math.round(nav.loadEventEnd || 0)
        };
      })()`);
    }
  }

  // 6) 触控目标（1440 与 375，抽 5 类页）
  const a11y = {};
  for (const [w, h] of [[1440, 900], [375, 812]]) {
    await cdp.send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: w < 500 });
    a11y[`${w}x${h}`] = {};
    for (const page of ['index.html', 'series/nian.html', 'photo/p-2026-001.html', 'about.html', '404.html']) {
      await goto(cdp, `${BASE}/${page}`);
      a11y[`${w}x${h}`][page] = await evaluate(cdp, `(() => {
        const vis = el => el.offsetParent !== null && getComputedStyle(el).visibility !== 'hidden';
        // 行内文字链接（段落里的 a）适用 WCAG 2.5.8「行内例外」，不计入 44×44 触控目标统计
        const inlineTextLink = el => el.tagName === 'A' && !!el.closest('p');
        const items = [...document.querySelectorAll('a, button')].filter(vis).filter(el => !inlineTextLink(el)).map(el => {
          const r = el.getBoundingClientRect();
          return { t: (el.textContent || el.getAttribute('aria-label') || '').trim().slice(0, 18), w: Math.round(r.width), h: Math.round(r.height) };
        });
        const small = items.filter(x => x.w < 44 || x.h < 44);
        return { total: items.length, smallCount: small.length, small: small.slice(0, 6), minW: Math.min(...items.map(x => x.w)), minH: Math.min(...items.map(x => x.h)) };
      })()`);
    }
  }

  console.log(JSON.stringify({
    totalPages: ALL_PAGES.length, checkedPages: PAGES.length, viewports: VIEWPORTS,
    stats, viewportSummary, issues,
    interactions: { mobileMenu, mobileMenuAfterEsc, palette, lightbox: { beforeOpen, open: lb, right: lbRight, end: lbEnd, rightAtEnd: lbRightAtEnd, home: lbHome, leftAtStart: lbLeftAtStart, focusTrap, trapWrap, closed: lbClosed }, swipe: { before: swipeBefore, next: swipeNext, prev: swipePrev, closed: swipeClosed }, contact },
    perf, a11y,
  }, null, 2));
  cdp.close();
}

main().catch(e => { console.error(e); process.exitCode = 1; })
  .finally(() => { edge.kill('SIGKILL'); try { rmSync(userData, { recursive: true, force: true }); } catch {} });
