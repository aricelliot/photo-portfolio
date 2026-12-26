/* ==========================================================================
 * lightbox.js · 全屏灯箱（site-spec.md 4.2 / design-spec.md 5.6）
 * 键盘 ← → Esc Home End、触屏水平位移 >48px 且 |dx|>|dy|、
 * 焦点锁定与精确归还、inert/aria-hidden、body 锁滚动、aria-live 播报。
 * 不自动轮播、不设定时器、无缩放动画。
 * ========================================================================== */
(function (global) {
  'use strict';

  var lib = global.SITE_DATA_LIB;
  var dialog = null;
  var stageImg = null;
  var stagePlaceholder = null;
  var counterEl = null;
  var announceEl = null;
  var titleEl = null;
  var metaEl = null;
  var exifEls = {};
  var detailLink = null;
  var prevBtn = null;
  var nextBtn = null;
  var closeBtn = null;

  var sequence = [];
  var detailSlugs = [];
  var currentIndex = 0;
  var returnFocus = null;
  var isOpen = false;
  var inertTargets = [];
  var touchStart = null;

  var EXIF_KEYS = ['camera', 'lens', 'focalLength', 'aperture', 'shutter', 'iso'];

  function pad2(n) { return n < 10 ? '0' + n : String(n); }

  function buildDialog() {
    dialog = document.createElement('div');
    dialog.id = 'lightbox';
    dialog.className = 'lightbox';
    dialog.setAttribute('role', 'dialog');
    dialog.setAttribute('aria-modal', 'true');
    dialog.setAttribute('aria-label', '照片查看器');
    dialog.hidden = true;

    var stage = document.createElement('div');
    stage.className = 'lightbox-stage';

    prevBtn = document.createElement('button');
    prevBtn.type = 'button';
    prevBtn.className = 'lightbox-nav lightbox-nav--prev';
    prevBtn.setAttribute('aria-label', '上一张');
    prevBtn.textContent = '←';

    stageImg = document.createElement('img');
    stageImg.className = 'lightbox-image';
    stageImg.loading = 'eager';
    stageImg.decoding = 'sync';
    stageImg.sizes = '100vw';
    stageImg.alt = '';
    stageImg.addEventListener('error', function () {
      // E-IMG-LOAD：单次降级，不重试、不弹错误
      if (stageImg.getAttribute('data-degraded') === '1') return;
      stageImg.setAttribute('data-degraded', '1');
      stageImg.hidden = true;
      var ph = lib.createPlaceholder(sequence[currentIndex] ? sequence[currentIndex].slug : '');
      ph.className = 'photo-placeholder lightbox-placeholder';
      stagePlaceholder.innerHTML = '';
      stagePlaceholder.appendChild(ph);
      stagePlaceholder.hidden = false;
    });

    stagePlaceholder = document.createElement('div');
    stagePlaceholder.className = 'lightbox-placeholder-slot';
    stagePlaceholder.hidden = true;

    nextBtn = document.createElement('button');
    nextBtn.type = 'button';
    nextBtn.className = 'lightbox-nav lightbox-nav--next';
    nextBtn.setAttribute('aria-label', '下一张');
    nextBtn.textContent = '→';

    stage.appendChild(prevBtn);
    stage.appendChild(stageImg);
    stage.appendChild(stagePlaceholder);
    stage.appendChild(nextBtn);

    var info = document.createElement('div');
    info.className = 'lightbox-info';

    closeBtn = document.createElement('button');
    closeBtn.type = 'button';
    closeBtn.className = 'lightbox-close';
    closeBtn.setAttribute('aria-label', '关闭照片查看器');
    closeBtn.textContent = '×';

    counterEl = document.createElement('p');
    counterEl.className = 'lightbox-counter';

    announceEl = document.createElement('p');
    announceEl.className = 'sr-only';
    announceEl.setAttribute('aria-live', 'polite');

    titleEl = document.createElement('h2');
    titleEl.className = 'lightbox-title';

    metaEl = document.createElement('p');
    metaEl.className = 'lightbox-meta';

    var rule1 = document.createElement('hr');
    rule1.className = 'lightbox-rule';

    var exif = document.createElement('dl');
    exif.className = 'lightbox-exif';
    var labels = {
      camera: ['相机', 'CAMERA'],
      lens: ['镜头', 'LENS'],
      focalLength: ['焦距', 'FOCAL'],
      aperture: ['光圈', 'APERTURE'],
      shutter: ['快门', 'SHUTTER'],
      iso: ['感光度', 'ISO']
    };
    EXIF_KEYS.forEach(function (key) {
      var row = document.createElement('div');
      row.className = 'lightbox-exif-row';
      var dt = document.createElement('dt');
      dt.className = 'lightbox-exif-label';
      dt.textContent = labels[key][1];
      var dd = document.createElement('dd');
      dd.className = 'lightbox-exif-value';
      row.appendChild(dt);
      row.appendChild(dd);
      exif.appendChild(row);
      exifEls[key] = dd;
    });

    var rule2 = document.createElement('hr');
    rule2.className = 'lightbox-rule';

    detailLink = document.createElement('a');
    detailLink.className = 'lightbox-detail';
    detailLink.textContent = '查看详情页 →';

    info.appendChild(closeBtn);
    info.appendChild(counterEl);
    info.appendChild(announceEl);
    info.appendChild(titleEl);
    info.appendChild(metaEl);
    info.appendChild(rule1);
    info.appendChild(exif);
    info.appendChild(rule2);
    info.appendChild(detailLink);

    dialog.appendChild(stage);
    dialog.appendChild(info);
    document.body.appendChild(dialog);

    closeBtn.addEventListener('click', close);
    prevBtn.addEventListener('click', function () { show(currentIndex - 1); });
    nextBtn.addEventListener('click', function () { show(currentIndex + 1); });

    dialog.addEventListener('touchstart', function (e) {
      if (e.touches.length !== 1) { touchStart = null; return; }
      touchStart = { x: e.touches[0].clientX, y: e.touches[0].clientY };
    }, { passive: true });

    dialog.addEventListener('touchend', function (e) {
      if (!touchStart || e.changedTouches.length !== 1) return;
      var dx = e.changedTouches[0].clientX - touchStart.x;
      var dy = e.changedTouches[0].clientY - touchStart.y;
      touchStart = null;
      if (Math.abs(dx) > 48 && Math.abs(dx) > Math.abs(dy)) {
        if (dx < 0) show(currentIndex + 1);
        else show(currentIndex - 1);
      }
    }, { passive: true });
  }

  function focusable() {
    return Array.prototype.slice.call(
      dialog.querySelectorAll('a[href], button:not([disabled]), [tabindex]:not([tabindex="-1"])')
    ).filter(function (el) {
      return !el.hidden && el.getClientRects().length > 0;
    });
  }

  function setInert(flag) {
    if (flag) {
      inertTargets = Array.prototype.slice.call(document.body.children).filter(function (el) {
        return el !== dialog;
      });
      var supportsInert = 'inert' in HTMLElement.prototype;
      inertTargets.forEach(function (el) {
        if (supportsInert) el.inert = true;
        else el.setAttribute('aria-hidden', 'true');
      });
    } else {
      var supportsInert = 'inert' in HTMLElement.prototype;
      inertTargets.forEach(function (el) {
        if (supportsInert) el.inert = false;
        else el.removeAttribute('aria-hidden');
      });
      inertTargets = [];
    }
  }

  function show(index) {
    if (!isOpen || !sequence.length) return;
    if (index < 0 || index >= sequence.length) return; // 边界不越界
    currentIndex = index;
    var photo = sequence[index];

    // 先更新文字与 EXIF，再换图，避免读屏读到旧内容
    counterEl.textContent = pad2(index + 1) + ' / ' + pad2(sequence.length);
    announceEl.textContent = '第 ' + (index + 1) + ' 张，共 ' + sequence.length + ' 张：' + photo.title;
    titleEl.textContent = photo.title;
    metaEl.textContent = photo.location + ' · ' + photo.date;
    EXIF_KEYS.forEach(function (key) {
      exifEls[key].textContent = lib.exifValue(photo, key);
    });

    if (detailSlugs.indexOf(photo.slug) !== -1) {
      detailLink.href = lib.link('photo/' + photo.slug + '.html');
      detailLink.hidden = false;
    } else {
      detailLink.removeAttribute('href');
      detailLink.hidden = true;
    }

    prevBtn.disabled = index === 0;
    prevBtn.setAttribute('aria-disabled', index === 0 ? 'true' : 'false');
    nextBtn.disabled = index === sequence.length - 1;
    nextBtn.setAttribute('aria-disabled', index === sequence.length - 1 ? 'true' : 'false');

    stagePlaceholder.hidden = true;
    stagePlaceholder.innerHTML = '';
    stageImg.hidden = false;
    stageImg.removeAttribute('data-degraded');
    stageImg.alt = photo.alt;
    stageImg.setAttribute('width', String(photo.width));
    stageImg.setAttribute('height', String(photo.height));
    stageImg.sizes = '100vw';
    stageImg.srcset = lib.buildSrcset(photo, 'full');
    stageImg.src = lib.resolve(photo.fullSrc);
  }

  function onKeydown(e) {
    if (!isOpen) return;
    if (e.key === 'Escape') {
      e.preventDefault();
      close();
      return;
    }
    if (e.key === 'ArrowLeft') {
      e.preventDefault();
      show(currentIndex - 1);
      return;
    }
    if (e.key === 'ArrowRight') {
      e.preventDefault();
      show(currentIndex + 1);
      return;
    }
    if (e.key === 'Home') {
      e.preventDefault();
      show(0);
      return;
    }
    if (e.key === 'End') {
      e.preventDefault();
      show(sequence.length - 1);
      return;
    }
    if (e.key === 'Tab') {
      var items = focusable();
      if (!items.length) { e.preventDefault(); return; }
      var first = items[0];
      var last = items[items.length - 1];
      if (e.shiftKey) {
        if (document.activeElement === first || !dialog.contains(document.activeElement)) {
          e.preventDefault();
          last.focus();
        }
      } else if (document.activeElement === last || !dialog.contains(document.activeElement)) {
        e.preventDefault();
        first.focus();
      }
    }
  }

  function open(photoId, triggerEl) {
    if (!dialog) buildDialog();
    var idx = -1;
    for (var i = 0; i < sequence.length; i++) {
      if (sequence[i].id === photoId) { idx = i; break; }
    }
    if (idx < 0) return; // 占位不进灯箱

    returnFocus = triggerEl || document.activeElement;
    isOpen = true;
    dialog.hidden = false;
    dialog.classList.add('is-open');
    document.body.classList.add('is-lightbox-open');
    setInert(true);
    document.addEventListener('keydown', onKeydown, true);
    show(idx);
    closeBtn.focus();
  }

  function close() {
    if (!isOpen) return;
    isOpen = false;
    document.removeEventListener('keydown', onKeydown, true);
    dialog.classList.remove('is-open');
    dialog.hidden = true;
    document.body.classList.remove('is-lightbox-open');
    setInert(false);
    touchStart = null;
    if (returnFocus && returnFocus.isConnected && typeof returnFocus.focus === 'function') {
      returnFocus.focus();
    }
    returnFocus = null;
  }

  function init(photos, detailSlugList) {
    detailSlugs = Array.isArray(detailSlugList) ? detailSlugList : [];
    // 仅非空 fullSrc 的真实照片进入灯箱序列，按 order 升序（调用方已排序）
    sequence = (photos || []).filter(function (p) {
      return !!p.fullSrc;
    }).slice().sort(function (a, b) { return a.order - b.order; });
    return sequence;
  }

  global.SITE_LIGHTBOX = {
    init: init,
    open: open,
    close: close,
    isOpen: function () { return isOpen; }
  };
})(window);
