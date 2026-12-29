/* ==========================================================================
 * nav.js · Starglow 顶栏：Photographs 7 系列子菜单（悬停/点击/滚动高亮）+
 * About Me + 44×44 配色圆点同步、返回顶部、邮箱复制。
 * ========================================================================== */
(function () {
  'use strict';

  function prefersReducedMotion() {
    return window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  }

  function initHeadScroll() {
    var head = document.getElementById('site-head');
    if (!head) return;
    function update() { head.classList.toggle('scrolled', window.scrollY > 40); }
    update();
    window.addEventListener('scroll', update, { passive: true });
  }

  function syncCurrentPage() {
    var page = document.body.getAttribute('data-page') || '';
    var key = (page === 'about') ? 'about' : 'works';
    var links = document.querySelectorAll('[data-nav]');
    for (var i = 0; i < links.length; i++) {
      if (links[i].getAttribute('data-nav') === key) {
        links[i].classList.add('is-active');
        links[i].setAttribute('aria-current', 'page');
      } else {
        links[i].classList.remove('is-active');
        links[i].removeAttribute('aria-current');
      }
    }
  }

  function initSubmenu() {
    var item = document.getElementById('nav-photographs');
    var link = document.getElementById('nav-photographs-link');
    var sub = document.getElementById('nav-sub');
    if (!item || !link || !sub) return;
    var isMobile = function () { return window.matchMedia('(max-width: 900px)').matches; };

    function close(returnFocus) {
      item.classList.remove('open');
      link.setAttribute('aria-expanded', 'false');
      if (returnFocus) link.focus();
    }

    link.addEventListener('click', function (e) {
      if (isMobile()) {
        e.preventDefault();
        var willOpen = !item.classList.contains('open');
        item.classList.toggle('open', willOpen);
        link.setAttribute('aria-expanded', willOpen ? 'true' : 'false');
      }
    });
    item.addEventListener('mouseenter', function () { if (!isMobile()) link.setAttribute('aria-expanded', 'true'); });
    item.addEventListener('mouseleave', function () { if (!isMobile()) link.setAttribute('aria-expanded', 'false'); });
    item.addEventListener('focusin', function () { link.setAttribute('aria-expanded', 'true'); });
    item.addEventListener('focusout', function (e) {
      if (!item.contains(e.relatedTarget) && !item.classList.contains('open')) {
        link.setAttribute('aria-expanded', 'false');
      }
    });
    document.addEventListener('click', function (e) {
      if (!item.contains(e.target)) close(false);
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && item.classList.contains('open')) {
        e.preventDefault();
        close(true);
      }
    });
    sub.addEventListener('click', function (e) {
      if (e.target.closest('a')) close(false);
    });
    window.addEventListener('resize', function () {
      if (!isMobile()) close(false);
    });

    var covers = document.querySelectorAll('.cat-cover[data-slug]');
    if (covers.length && 'IntersectionObserver' in window) {
      var spy = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          var slug = entry.target.getAttribute('data-slug');
          var items = sub.querySelectorAll('a[data-slug]');
          for (var i = 0; i < items.length; i++) {
            var hit = items[i].getAttribute('data-slug') === slug;
            items[i].classList.toggle('is-active', hit);
            if (hit) items[i].setAttribute('aria-current', 'location');
            else items[i].removeAttribute('aria-current');
          }
        });
      }, { rootMargin: '-35% 0px -55% 0px' });
      for (var j = 0; j < covers.length; j++) spy.observe(covers[j]);
    }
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

  function copyText(text, button, status) {
    function finish(ok) {
      button.textContent = ok ? '已复制' : '请手动复制';
      if (status) status.textContent = ok ? '已复制邮箱地址' : '请手动复制';
    }
    function fallback() {
      try {
        var ta = document.createElement('textarea');
        ta.value = text;
        ta.setAttribute('readonly', '');
        ta.style.position = 'fixed';
        ta.style.left = '-9999px';
        document.body.appendChild(ta);
        ta.select();
        var ok = document.execCommand('copy');
        document.body.removeChild(ta);
        return ok;
      } catch (e) { return false; }
    }
    if (navigator.clipboard && typeof navigator.clipboard.writeText === 'function') {
      navigator.clipboard.writeText(text).then(function () { finish(true); }, function () { finish(fallback()); });
    } else {
      finish(fallback());
    }
  }

  function initCopyButtons() {
    var cfg = window.SITE_CONFIG || {};
    var email = typeof cfg.email === 'string' ? cfg.email.trim() : '';
    var status = document.getElementById('copy-status');
    var buttons = document.querySelectorAll('.copy-email');
    for (var i = 0; i < buttons.length; i++) {
      buttons[i].addEventListener('click', function () {
        if (email) copyText(email, this, status);
      });
    }
  }

  function boot() {
    initHeadScroll();
    syncCurrentPage();
    initSubmenu();
    initBackToTop();
    initCopyButtons();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
