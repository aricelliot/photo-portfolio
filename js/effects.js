/* ==========================================================================
 * effects.js · Starglow 视觉动效与 5 套 AA 校正配色
 * 配色索引 localStorage("jz-palette") 记忆；preloader / data-split / reveal /
 * data-parallax / 自定义光标；prefers-reduced-motion 与 saveData 全量降级。
 * ========================================================================== */
(function () {
  'use strict';

  var root = document.documentElement;
  var prefersReduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var saveData = root.getAttribute('data-save-data') === '1';
  var noMotion = prefersReduced || saveData;
  var PALETTE_NAMES = ['深墨蓝', '暖棕', '浅米白', '墨绿', '墨紫'];
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };

  /* ---------------- 5 套 AA 校正配色（排除当前色等概率随机） ---------------- */
  function currentPalette() {
    var v = root.getAttribute('data-palette') || '0';
    return /^[0-4]$/.test(v) ? v : '0';
  }
  function applyPalette(next) {
    root.setAttribute('data-palette', next);
    try { localStorage.setItem('jz-palette', next); } catch (e) { /* 忽略存储受限 */ }
    var live = document.getElementById('palette-live');
    if (live) {
      live.textContent = '已切换配色：' + PALETTE_NAMES[Number(next)] + '（' + (Number(next) + 1) + ' / 5）';
    }
  }
  function randomPalette() {
    var cur = currentPalette();
    var pool = ['0', '1', '2', '3', '4'].filter(function (v) { return v !== cur; });
    applyPalette(pool[Math.floor(Math.random() * pool.length)]);
  }
  var paletteBtn = $('#palette-btn');
  if (paletteBtn) paletteBtn.addEventListener('click', randomPalette);

  document.addEventListener('keydown', function (e) {
    if (e.code !== 'Space' || e.metaKey || e.ctrlKey || e.altKey) return;
    var t = e.target;
    if (t && t.closest && t.closest("input, textarea, select, button, a, [role='button'], [contenteditable='true']")) return;
    if (window.SITE_LIGHTBOX && typeof window.SITE_LIGHTBOX.isOpen === 'function' && window.SITE_LIGHTBOX.isOpen()) return;
    e.preventDefault();
    randomPalette();
  });

  /* ---------------- Preloader（仅 html.js 启用，<=1200ms 退场 / 1800ms 上限） ---------------- */
  function hidePreloader() {
    var p = $('.preloader');
    if (!p || p.classList.contains('done')) return;
    p.classList.add('done');
    document.body.classList.add('loaded');
    setTimeout(function () { if (p.parentNode) p.parentNode.removeChild(p); }, 900);
  }
  if (!noMotion && $('.preloader')) {
    var heroImg = $('.hero-media img');
    if (heroImg && heroImg.complete && heroImg.naturalWidth > 0) hidePreloader();
    else if (heroImg) heroImg.addEventListener('load', hidePreloader, { once: true });
    document.addEventListener('DOMContentLoaded', function () { setTimeout(hidePreloader, 900); });
    setTimeout(hidePreloader, 1800);
  }

  /* ---------------- data-split 文字拆行 ---------------- */
  function tokenize(text) {
    return text.split(/\s+/).reduce(function (acc, t) {
      if (/[\u4e00-\u9fff]/.test(t) && t.length > 8) {
        var chunks = t.match(/[^，。！？；：、]+[，。！？；：、]?/g);
        if (chunks) {
          chunks.forEach(function (c) { if (c) acc.push(c); });
          return acc;
        }
      }
      if (t) acc.push(t);
      return acc;
    }, []);
  }
  function splitText(el) {
    if (!el || el.getAttribute('data-done') === '1') return;
    el.setAttribute('data-done', '1');
    var words = tokenize(el.textContent.trim());
    if (!words.length) return;
    var frag = document.createDocumentFragment();
    words.forEach(function (word, i) {
      var w = document.createElement('span');
      w.className = 'w';
      var wi = document.createElement('span');
      wi.className = 'wi';
      wi.textContent = word;
      w.appendChild(wi);
      w.style.setProperty('--i', i);
      frag.appendChild(w);
      if (i < words.length - 1) frag.appendChild(document.createTextNode(' '));
    });
    el.textContent = '';
    el.appendChild(frag);
  }

  /* ---------------- reveal / clip-path 揭幕（只观察一次） ---------------- */
  var io = null;
  if (!noMotion && 'IntersectionObserver' in window) {
    io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('in');
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -7% 0px' });
  }
  function observe(el) {
    if (io) io.observe(el);
    else el.classList.add('in');
  }
  function initReveals() {
    $$('[data-split]').forEach(splitText);
    $$('[data-split], .reveal, .reveal-img, .cat-cover').forEach(observe);
  }

  /* ---------------- data-parallax（仅 transform，不影响文档流） ---------------- */
  var pxEls = [];
  var ticking = false;
  function applyParallax() {
    ticking = false;
    var vh = window.innerHeight;
    pxEls.forEach(function (el) {
      var r = el.getBoundingClientRect();
      if (r.bottom < -100 || r.top > vh + 100) return;
      var speed = parseFloat(el.getAttribute('data-parallax')) || 0.2;
      var offset = (r.top + r.height / 2 - vh / 2) * -speed;
      el.style.transform = 'translate3d(0, ' + offset.toFixed(1) + 'px, 0)';
    });
  }
  function onParallaxScroll() {
    if (!ticking) { ticking = true; window.requestAnimationFrame(applyParallax); }
  }
  if (!noMotion) {
    pxEls = $$('[data-parallax]');
    window.addEventListener('scroll', onParallaxScroll, { passive: true });
    window.addEventListener('resize', onParallaxScroll, { passive: true });
    onParallaxScroll();
  }

  /* ---------------- 自定义光标（仅 fine pointer + hover + 非 reduced-motion） ---------------- */
  if (!noMotion && window.matchMedia && window.matchMedia('(pointer: fine) and (hover: hover)').matches) {
    var dot = $('.cursor-dot');
    var ring = $('.cursor-ring');
    if (dot && ring) {
      var mx = window.innerWidth / 2, my = window.innerHeight / 2, rx = mx, ry = my;
      document.addEventListener('mousemove', function (e) {
        mx = e.clientX; my = e.clientY;
        dot.style.transform = 'translate(' + mx + 'px, ' + my + 'px) translate(-50%, -50%)';
      });
      (function loop() {
        rx += (mx - rx) * 0.16;
        ry += (my - ry) * 0.16;
        ring.style.transform = 'translate(' + rx + 'px, ' + ry + 'px) translate(-50%, -50%)';
        window.requestAnimationFrame(loop);
      })();
      document.addEventListener('mouseover', function (e) {
        document.body.classList.toggle('cursor-grow', !!(e.target && e.target.closest && e.target.closest('a, button, .g-item, .lightbox')));
      });
      document.addEventListener('mouseleave', function () { document.body.classList.add('cursor-hide'); });
      document.addEventListener('mouseenter', function () { document.body.classList.remove('cursor-hide'); });
    }
  }

  function boot() { initReveals(); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
