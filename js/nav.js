/* ==========================================================================
 * nav.js · 当前页标记、移动端菜单、返回顶部、首页系列门跳转
 * ========================================================================== */
(function () {
  'use strict';

  function prefersReducedMotion() {
    return window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  }

  function syncCurrentPage() {
    var page = document.body.getAttribute('data-page') || '';
    var key = (page === 'home' || page === 'series' || page === 'photo') ? 'works' : page;
    var links = document.querySelectorAll('[data-nav]');
    for (var i = 0; i < links.length; i++) {
      if (links[i].getAttribute('data-nav') === key) {
        links[i].setAttribute('aria-current', 'page');
      } else {
        links[i].removeAttribute('aria-current');
      }
    }
  }

  function initMenu() {
    var toggle = document.getElementById('menu-toggle');
    var nav = document.getElementById('site-nav');
    if (!toggle || !nav) return;
    var open = false;

    function setOpen(next, returnFocus) {
      open = next;
      toggle.setAttribute('aria-expanded', next ? 'true' : 'false');
      nav.classList.toggle('is-open', next);
      if (!next && returnFocus) toggle.focus();
    }

    toggle.addEventListener('click', function () {
      setOpen(!open, false);
    });

    nav.addEventListener('click', function (e) {
      if (e.target.closest('a')) setOpen(false, false);
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && open) {
        e.preventDefault();
        setOpen(false, true);
      }
    });

    window.addEventListener('resize', function () {
      if (open && window.innerWidth > 720) setOpen(false, false);
    });
  }

  function initBackToTop() {
    var btn = document.getElementById('back-to-top');
    if (!btn) return;
    function update() {
      var visible = window.scrollY > 2 * window.innerHeight;
      btn.classList.toggle('is-visible', visible);
      btn.tabIndex = visible ? 0 : -1;
      btn.setAttribute('aria-hidden', visible ? 'false' : 'true');
    }
    update();
    window.addEventListener('scroll', update, { passive: true });
    window.addEventListener('resize', update, { passive: true });
    btn.addEventListener('click', function () {
      window.scrollTo({ top: 0, behavior: prefersReducedMotion() ? 'auto' : 'smooth' });
    });
  }

  function initBrowseSeries() {
    var btn = document.getElementById('browse-series');
    if (!btn) return;
    btn.addEventListener('click', function (e) {
      var target = document.querySelector('.series-gate') || document.getElementById('series');
      if (!target) return;
      e.preventDefault();
      var behavior = prefersReducedMotion() ? 'auto' : 'smooth';
      target.scrollIntoView({ behavior: behavior, block: 'start' });
      if (typeof target.focus === 'function') target.focus({ preventScroll: true });
    });
  }

  function boot() {
    syncCurrentPage();
    initMenu();
    initBackToTop();
    initBrowseSeries();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
