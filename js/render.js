/* ==========================================================================
 * render.js · Starglow 静态预渲染页面的交互装配
 * 全部视觉 HTML 由 scripts/build_pages.py 以 data/*.json 静态直出（CLS 0）；
 * 本脚本仅同步文本与绑定灯箱，不重建预渲染 DOM。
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
  function hasDetail(slug) { return DETAIL_SLUGS.indexOf(slug) !== -1; }

  /* 首页：每个分类预览网格绑定同系列灯箱序列 */
  function renderHome(data) {
    var root = document.getElementById('gallery-root');
    if (!root) return;
    root.addEventListener('click', function (e) {
      var trigger = e.target.closest('.g-trigger');
      if (!trigger) return;
      var gallery = trigger.closest('.gallery');
      var sid = gallery ? gallery.getAttribute('data-series-id') : '';
      var photos = data.getPhotosBySeries(sid);
      lightbox.init(photos, DETAIL_SLUGS);
      lightbox.open(trigger.getAttribute('data-photo-id'), trigger);
    });
  }

  /* 系列页：绑定全系列灯箱序列，并同步派生计数文本 */
  function renderSeries(data) {
    var slug = document.body.getAttribute('data-slug') || '';
    var s = data.getSeriesBySlug(slug);
    var grid = document.getElementById('photo-grid');
    if (!grid) return;
    if (s) {
      var counter = document.getElementById('series-counter');
      if (counter) counter.textContent = pad2(s.order) + ' / ' + pad2(data.series.length);
      var count = document.getElementById('series-count');
      if (count) count.textContent = data.getPhotoCount(s.id) + ' 张';
      var crumb = document.getElementById('crumb-current');
      if (crumb) crumb.textContent = s.title;
      lightbox.init(data.getPhotosBySeries(s.id), DETAIL_SLUGS);
    }
    grid.addEventListener('click', function (e) {
      var trigger = e.target.closest('.g-trigger');
      if (trigger) lightbox.open(trigger.getAttribute('data-photo-id'), trigger);
    });
  }

  /* 详情页：EXIF 语义值同步（静态 HTML 已直出，不重建 DOM） */
  function renderPhoto(data) {
    var slug = document.body.getAttribute('data-slug') || '';
    var photo = data.getPhotoBySlug(slug);
    if (!photo) return;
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
  }

  function boot() {
    var page = document.body.getAttribute('data-page') || '';
    if (page !== 'home' && page !== 'series' && page !== 'photo') return;
    lib.loadSiteData().then(function (data) {
      if (page === 'home') renderHome(data);
      else if (page === 'series') renderSeries(data);
      else if (page === 'photo') renderPhoto(data);
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})(window);
