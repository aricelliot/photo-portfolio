/* ==========================================================================
 * render.js · 页面渲染与交互装配
 * 仅消费 site-spec.md 第 5 节契约字段；展示用英文小标签与索引地点概览为
 * 文案常量（不写入 JSON、不新增数据契约字段）。
 * ========================================================================== */
(function (global) {
  'use strict';

  var lib = global.SITE_DATA_LIB;
  var lightbox = global.SITE_LIGHTBOX;

  // 展示文案常量（来自 content-plan.md；非数据契约字段）
  var PRESENTATION = {
    'guilin': {"en": "GUILIN", "subtitle": "喀斯特峰林与漓江水面。", "location": "桂林"},
    'xizang': {"en": "XIZANG", "subtitle": "雪山与高原湖泊。", "location": "西藏"},
    'qinghai': {"en": "QINGHAI", "subtitle": "雪山、草原与公路。", "location": "青海"},
    'guizhou': {"en": "GUIZHOU", "subtitle": "山水、瀑布与村寨。", "location": "贵州"},
    'xiamen': {"en": "XIAMEN", "subtitle": "海岸与老城。", "location": "厦门"},
    'sunrise-sunset': {"en": "SUNRISE · SUNSET", "subtitle": "一天里光最薄的那一段。", "location": "地点未详"},
    'nian': {"en": "YEAR", "subtitle": "年度精选：旅行、街景、人文与烟花。", "location": "年度精选 · 旅行 / 街景 / 人文 / 烟花"}
  };

  // 已落地的静态详情页白名单：避免为尚未生成 HTML 的照片输出死链
  var DETAIL_SLUGS = [
    'p-2026-001',
    'p-2026-002',
    'p-2026-003',
    'p-2026-004',
    'p-2026-005',
    'p-2026-006',
    'p-2026-007',
    'p-2026-008',
    'p-2026-009',
    'p-2026-010',
    'p-2026-011',
    'p-2026-012',
    'p-2026-013',
    'p-2026-014',
    'p-2025-001',
    'p-2025-002',
    'p-2025-003',
    'p-2025-004',
    'p-2025-005',
    'p-2025-006',
    'p-2025-007',
    'p-2025-008',
    'p-2025-009',
    'p-2025-010',
    'p-2025-011',
    'p-2025-012',
    'p-2025-013',
    'p-2025-014',
    'p-2025-015',
    'p-2025-016',
    'p-2025-017',
    'p-2025-018',
    'p-2025-019',
    'p-2025-020',
    'p-2026-015',
    'p-2026-016',
    'p-2026-017',
    'p-2026-018',
    'p-2026-019',
    'p-2026-020',
    'p-2026-021',
    'p-2026-022',
    'p-2026-023',
    'p-2026-024',
    'p-2026-025',
    'p-2026-026',
    'p-2026-027',
    'p-2026-028',
    'p-2026-029',
    'p-2026-030',
    'p-2026-031',
    'p-2026-032',
    'p-2026-033',
    'p-2026-034',
    'p-2026-035',
    'p-2026-036',
    'p-2026-037',
    'p-2026-038',
    'p-2026-039',
    'p-2026-040',
    'p-2026-041',
    'p-2026-042',
    'p-2025-021',
    'p-2024-001',
    'p-2024-002',
    'p-2024-003',
    'p-2024-004',
    'p-2024-005',
    'p-2024-006',
    'p-2024-007',
    'p-2024-008',
    'p-2024-009',
    'p-2024-010',
    'p-2026-043',
    'p-2026-044',
    'p-2026-045',
    'p-2026-046',
    'p-2026-047',
    'p-2025-022',
    'p-2026-048',
    'p-2026-049',
    'p-2026-050',
    'p-2026-051',
    'p-2026-052',
    'p-2026-053',
    'p-2026-054',
    'p-2026-055',
    'p-2026-056',
    'p-2026-057',
    'p-2026-058',
    'p-2025-023',
    'p-2025-024',
    'p-2025-025',
    'p-2026-059',
    'p-2026-060',
    'p-2026-061',
    'p-2026-062',
    'p-2025-026',
    'p-2024-011',
    'p-2024-012',
    'p-2024-013',
    'p-0000-001',
    'p-2024-014'
  ];

  function pad2(n) { return n < 10 ? '0' + n : String(n); }
  function el(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text !== undefined && text !== null) node.textContent = text;
    return node;
  }
  function hasDetail(slug) { return DETAIL_SLUGS.indexOf(slug) !== -1; }

  function renderFooter() {
    var cfg = global.SITE_CONFIG || {};
    var slot = document.getElementById('footer-copyright');
    if (slot && typeof cfg.copyright === 'string' && cfg.copyright.trim()) {
      slot.textContent = cfg.copyright;
    }
  }

  /* ---------------- 首页：系列门 + 文字系列索引 ---------------- */
  function renderHome(data) {
    var gates = document.getElementById('series-gates');
    if (!gates) return;
    var series = data.series;
    var total = series.length;
    // 静态预渲染（data-prerendered="true"）时不重建 DOM，消除冷加载布局位移
    var gatesPrerendered = gates.getAttribute('data-prerendered') === 'true';
    if (!gatesPrerendered) gates.innerHTML = '';

    if (!gatesPrerendered) series.forEach(function (s, i) {
      var gate = el('a', 'series-gate');
      gate.href = lib.link('series/' + s.slug + '.html');
      gate.id = 'gate-' + pad2(s.order);
      gate.setAttribute('aria-label', s.title + '，进入系列 ' + pad2(s.order));

      var visual = el('div', 'gate-visual');
      var cover = data.getCoverPhoto(s);
      if (cover && cover.thumbSrc) {
        var img = lib.buildImage(cover, 'cover', {
          eager: i === 0,
          className: i === 0 ? 'gate-cover-img first-cover' : 'gate-cover-img'
        });
        visual.appendChild(img);
      } else {
        visual.appendChild(lib.createPlaceholder(cover ? cover.slug : s.slug));
        var phTitle = el('p', 'placeholder-series-title', s.title);
        phTitle.setAttribute('aria-hidden', 'true');
        visual.appendChild(phTitle);
      }
      gate.appendChild(visual);

      var text = el('div', 'gate-text');
      text.appendChild(el('p', 'counter', pad2(s.order) + ' / ' + pad2(total)));
      text.appendChild(el('h2', 'gate-title', s.title));
      var gateSubtitle = (PRESENTATION[s.slug] || {}).subtitle || s.subtitle;
      if (gateSubtitle) text.appendChild(el('p', 'gate-subtitle', gateSubtitle));
      var pres = PRESENTATION[s.slug] || {};
      if (pres.en) text.appendChild(el('p', 'eyebrow', pres.en));
      var yearText = s.year === 0 ? '年份未记录' : (s.yearRange || String(s.year));
      text.appendChild(el('p', 'gate-meta', yearText + ' · ' + data.getPhotoCount(s.id) + ' 张'));
      var cta = el('span', 'gate-cta');
      cta.appendChild(document.createTextNode('进入 ' + pad2(s.order) + ' ' + s.title + ' '));
      cta.appendChild(el('span', 'gate-cta-arrow', '→'));
      cta.lastChild.setAttribute('aria-hidden', 'true');
      text.appendChild(cta);
      gate.appendChild(text);
      gates.appendChild(gate);
    });

    var index = document.getElementById('series-index');
    if (!index) return;
    if (index.getAttribute('data-prerendered') === 'true') return;
    index.innerHTML = '';
    if (!total) {
      index.appendChild(el('p', 'empty-state', '暂无作品索引'));
      return;
    }

    var head = el('div', 'index-head');
    ['编号', '系列', '年份', '作品数', '地点概览'].forEach(function (label) {
      head.appendChild(el('span', 'index-cell', label));
    });
    index.appendChild(head);

    // 按 year 倒序、order 升序
    var ordered = series.slice().sort(function (a, b) {
      if (b.year !== a.year) return b.year - a.year;
      return a.order - b.order;
    });

    ordered.forEach(function (s) {
      var row = el('a', 'index-row');
      row.href = lib.link('series/' + s.slug + '.html');
      var pres = PRESENTATION[s.slug] || {};
      var location = pres.location || (function () {
        var ps = data.getPhotosBySeries(s.id);
        return ps.length ? ps[0].location : '地点未详';
      })();
      var yearText = s.year === 0 ? '年份未记录' : (s.yearRange || String(s.year));

      row.appendChild(el('span', 'index-cell index-cell--num', pad2(s.order)));
      var seriesCell = el('span', 'index-cell index-cell--series');
      seriesCell.appendChild(el('span', 'index-series-name', s.title));
      seriesCell.appendChild(el('span', 'index-series-meta', location + ' · ' + yearText));
      row.appendChild(seriesCell);
      row.appendChild(el('span', 'index-cell index-cell--year', yearText));
      row.appendChild(el('span', 'index-cell index-cell--count', data.getPhotoCount(s.id) + ' 张'));
      row.appendChild(el('span', 'index-cell index-cell--location', location));
      index.appendChild(row);
    });
  }

  /* ---------------- 系列页：系列头 + 自然比例网格 + 切换条 ---------------- */
  function renderSeries(data) {
    var slug = document.body.getAttribute('data-slug') || '';
    var s = data.getSeriesBySlug(slug);
    var grid = document.getElementById('photo-grid');
    if (!grid) return;

    if (!s) {
      grid.innerHTML = '';
      var empty = el('p', 'empty-state', '这一组还没有照片');
      grid.appendChild(empty);
      var back = el('a', 'text-link', '返回首页');
      back.href = lib.link('index.html');
      grid.appendChild(back);
      return;
    }

    var counter = document.getElementById('series-counter');
    if (counter) counter.textContent = pad2(s.order) + ' / ' + pad2(data.series.length);
    var eyebrow = document.getElementById('series-eyebrow');
    if (eyebrow && PRESENTATION[s.slug]) eyebrow.textContent = PRESENTATION[s.slug].en;
    var count = document.getElementById('series-count');
    if (count) count.textContent = data.getPhotoCount(s.id) + ' 张';
    var crumb = document.getElementById('crumb-current');
    if (crumb) crumb.textContent = s.title;

    var photos = data.getPhotosBySeries(s.id);
    // 静态预渲染网格时不重建 DOM，避免冷加载时下方内容被下推（CLS）
    var gridPrerendered = grid.getAttribute('data-prerendered') === 'true';
    if (!gridPrerendered) grid.innerHTML = '';
    if (!gridPrerendered && !photos.length) {
      grid.appendChild(el('p', 'empty-state', '这一组还没有照片'));
      var home = el('a', 'text-link', '返回首页');
      home.href = lib.link('index.html');
      grid.appendChild(home);
    } else if (!gridPrerendered) {
      photos.forEach(function (photo, i) {
        var card = el('figure', 'photo-card');
        var frame = el('div', 'photo-frame');
        var counterText = pad2(i + 1) + ' / ' + pad2(photos.length);

        if (photo.thumbSrc) {
          var trigger = el('button', 'photo-trigger');
          trigger.type = 'button';
          trigger.setAttribute('data-photo-id', photo.id);
          trigger.setAttribute('aria-label', '查看大图：' + photo.title + '，' + counterText);
          var img = lib.buildImage(photo, 'grid', {
            eager: i === 0,
            onDegrade: function (placeholder) {
              // E-IMG-LOAD：替换整个触发按钮，占位不进灯箱
              if (trigger.parentNode) trigger.parentNode.replaceChild(placeholder, trigger);
            }
          });
          trigger.appendChild(img);
          frame.appendChild(trigger);
        } else {
          frame.appendChild(lib.createPlaceholder(photo.slug));
        }
        card.appendChild(frame);

        var cap = el('figcaption', 'photo-caption');
        cap.appendChild(el('p', 'caption-index', counterText));
        cap.appendChild(el('p', 'caption-title', photo.title));
        cap.appendChild(el('p', 'caption-meta', photo.location + ' / ' + (photo.year === 0 ? '未记录' : String(photo.year))));
        if (hasDetail(photo.slug)) {
          var detail = el('a', 'caption-link', '查看这张的拍摄参数');
          detail.href = lib.link('photo/' + photo.slug + '.html');
          cap.appendChild(detail);
        }
        card.appendChild(cap);
        grid.appendChild(card);
      });
    }

    grid.addEventListener('click', function (e) {
      var trigger = e.target.closest('.photo-trigger');
      if (!trigger) return;
      lightbox.open(trigger.getAttribute('data-photo-id'), trigger);
    });
    lightbox.init(photos, DETAIL_SLUGS);

    var sw = document.getElementById('series-switcher');
    if (sw && sw.getAttribute('data-prerendered') !== 'true') {
      sw.innerHTML = '';
      var prev = null;
      var next = null;
      for (var j = 0; j < data.series.length; j++) {
        if (data.series[j].order === s.order - 1) prev = data.series[j];
        if (data.series[j].order === s.order + 1) next = data.series[j];
      }
      var left = el('div', 'switch-cell switch-cell--prev');
      if (prev) {
        var aPrev = el('a', 'text-link');
        aPrev.href = lib.link('series/' + prev.slug + '.html');
        aPrev.appendChild(document.createTextNode('← 上一组：' + prev.title + ' '));
        left.appendChild(aPrev);
      }
      var center = el('div', 'switch-cell switch-cell--center');
      var aAll = el('a', 'text-link text-link--muted', '回到全部系列');
      aAll.href = lib.link('index.html#series');
      center.appendChild(aAll);
      var right = el('div', 'switch-cell switch-cell--next');
      if (next) {
        var aNext = el('a', 'text-link');
        aNext.href = lib.link('series/' + next.slug + '.html');
        aNext.appendChild(document.createTextNode('下一组：' + next.title + ' →'));
        right.appendChild(aNext);
      }
      sw.appendChild(left);
      sw.appendChild(center);
      sw.appendChild(right);
    }
  }

  /* ---------------- 单张详情页：静态 EXIF 直出 + 数据同步 ---------------- */
  function renderPhoto(data) {
    var slug = document.body.getAttribute('data-slug') || '';
    var photo = data.getPhotoBySlug(slug);
    if (!photo) return;

    var stage = document.getElementById('photo-stage');
    if (stage && stage.getAttribute('data-prerendered') !== 'true') {
      stage.innerHTML = '';
      stage.appendChild(lib.buildImage(photo, 'full', { eager: true, className: 'detail-image' }));
    }
    var counter = document.getElementById('photo-counter');
    if (counter) counter.textContent = pad2(photo.order) + ' / ' + pad2(data.getPhotoCount(photo.seriesId));
    var meta = document.getElementById('photo-meta');
    if (meta) meta.textContent = photo.location + ' / ' + (photo.year === 0 ? '未记录' : String(photo.year)) + ' · ' + photo.date;
    var capBox = document.getElementById('photo-caption');
    if (capBox) {
      capBox.innerHTML = '';
      if (photo.caption) {
        photo.caption.split(/\n\s*\n/).forEach(function (para) {
          if (para.trim()) capBox.appendChild(el('p', 'prose', para.trim()));
        });
      }
    }

    var dl = document.getElementById('photo-exif');
    if (dl) {
      var fields = ['camera', 'lens', 'focalLength', 'aperture', 'shutter', 'iso', 'date', 'location'];
      fields.forEach(function (key) {
        var dd = dl.querySelector('[data-exif="' + key + '"]');
        if (!dd) return;
        dd.textContent = key === 'date' ? photo.date
          : key === 'location' ? photo.location
          : lib.exifValue(photo, key);
      });
    }
    var licenseValue = document.getElementById('license-value');
    if (licenseValue) licenseValue.textContent = '版权许可：' + photo.license;

    var nav = document.getElementById('photo-nav');
    if (nav) {
      nav.innerHTML = '';
      var siblings = data.getPhotosBySeries(photo.seriesId).filter(function (p) {
        return hasDetail(p.slug);
      });
      var idx = -1;
      siblings.forEach(function (p, i) { if (p.id === photo.id) idx = i; });
      var prev = idx > 0 ? siblings[idx - 1] : null;
      var next = idx >= 0 && idx < siblings.length - 1 ? siblings[idx + 1] : null;

      var prevCell = el('div', 'photo-nav-cell');
      if (prev) {
        var aPrev = el('a', 'text-link', '← 上一张：' + prev.title);
        aPrev.href = lib.link('photo/' + prev.slug + '.html');
        prevCell.appendChild(aPrev);
      }
      var centerCell = el('div', 'photo-nav-cell photo-nav-cell--center');
      var s = data.series.filter(function (x) { return x.id === photo.seriesId; })[0];
      if (s) {
        var aSeries = el('a', 'text-link text-link--muted', '回到系列 ' + pad2(s.order));
        aSeries.href = lib.link('series/' + s.slug + '.html');
        centerCell.appendChild(aSeries);
      }
      var nextCell = el('div', 'photo-nav-cell photo-nav-cell--next');
      if (next) {
        var aNext = el('a', 'text-link', '下一张：' + next.title + ' →');
        aNext.href = lib.link('photo/' + next.slug + '.html');
        nextCell.appendChild(aNext);
      }
      nav.appendChild(prevCell);
      nav.appendChild(centerCell);
      nav.appendChild(nextCell);
    }
  }

  /* ---------------- 联系页：mailto + 复制邮箱 + 社交 ---------------- */
  function copyText(text, button, status) {
    function done(ok) {
      button.textContent = ok ? '已复制' : '请手动复制';
      status.textContent = ok ? '已复制' : '请手动复制';
    }
    if (navigator.clipboard && typeof navigator.clipboard.writeText === 'function') {
      navigator.clipboard.writeText(text).then(function () { done(true); }, function () { done(fallback()); });
    } else {
      done(fallback());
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
      } catch (e) {
        return false;
      }
    }
  }

  function renderContact() {
    var cfg = global.SITE_CONFIG || {};
    var slot = document.getElementById('contact-email-slot');
    var status = document.getElementById('copy-status');
    var email = typeof cfg.email === 'string' ? cfg.email.trim() : '';
    var validEmail = email && /^[^\s@/]+@[^\s@/]+\.[^\s@/]+$/.test(email);

    if (slot) {
      slot.innerHTML = '';
      if (validEmail) {
        var subject = typeof cfg.emailSubject === 'string' && cfg.emailSubject.trim()
          ? cfg.emailSubject.trim() : '风光摄影合作咨询';
        var mailto = el('a', 'mailto-link', '写信至 ' + email);
        mailto.href = 'mailto:' + email + '?subject=' + encodeURIComponent(subject);
        slot.appendChild(mailto);
        slot.appendChild(el('p', 'hint', '主题建议：作品授权咨询 — 用途 / 媒介 / 时间'));
        var copyBtn = el('button', 'btn btn--secondary', '复制邮箱地址');
        copyBtn.type = 'button';
        copyBtn.id = 'copy-email';
        copyBtn.addEventListener('click', function () {
          copyText(email, copyBtn, status);
        });
        slot.appendChild(copyBtn);
      } else {
        // E-CONTACT-EMPTY：不输出 mailto: 链接，不渲染复制按钮
        slot.appendChild(el('p', 'empty-note', '邮箱未填写'));
      }
    }

    var socialSection = document.getElementById('social-section');
    var socialList = document.getElementById('social-list');
    var links = Array.isArray(cfg.socialLinks) ? cfg.socialLinks : [];
    var validLinks = links.filter(function (item) {
      return item && typeof item.label === 'string' && item.label.trim() &&
        typeof item.url === 'string' && /^https:\/\//.test(item.url);
    }).slice(0, 4);

    if (socialSection && socialList) {
      if (!validLinks.length) {
        // E-SOCIAL-EMPTY：整个区块不渲染
        socialSection.parentNode.removeChild(socialSection);
      } else {
        socialList.innerHTML = '';
        validLinks.forEach(function (item) {
          var row = el('a', 'social-row');
          row.href = item.url;
          row.target = '_blank';
          row.rel = 'noopener noreferrer';
          row.appendChild(el('span', 'social-label', item.label));
          var arrow = el('span', 'social-arrow', '↗');
          arrow.setAttribute('aria-hidden', 'true');
          row.appendChild(arrow);
          socialList.appendChild(row);
        });
      }
    }
  }

  function boot() {
    renderFooter();
    var page = document.body.getAttribute('data-page') || '';
    if (page === 'contact') {
      renderContact();
      return;
    }
    if (page !== 'home' && page !== 'series' && page !== 'photo') return;
    lib.loadSiteData().then(function (data) {
      if (page === 'home') renderHome(data);
      else if (page === 'series') renderSeries(data);
      else if (page === 'photo') renderPhoto(data);
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})(window);
