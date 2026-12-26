/* ==========================================================================
 * data.js · 数据层（site-spec.md 第 5 节冻结契约）
 * 职责：data-root 相对路径解析、JSON 加载与校验、外键派生、srcset/sizes、
 *       无图占位与单次破图降级。所有错误码均静默降级，不抛未捕获异常。
 * ========================================================================== */
(function (global) {
  'use strict';

  var ROOT = document.documentElement.getAttribute('data-root') || '.';
  var SLUG_RE = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
  var ID_RE = /^[a-z0-9-]+$/;
  var PHOTO_ID_RE = /^p-\d{4}-\d{3}$/;
  var DATE_RE = /^\d{4}-\d{2}-\d{2}$/;
  var LICENSES = ['All Rights Reserved', 'CC BY-NC 4.0'];

  var SIZES = {
    grid: '(max-width: 719px) 100vw, 50vw',
    cover: '(max-width: 719px) 100vw, 42vw',
    full: '100vw'
  };

  function isInt(n) {
    return typeof n === 'number' && isFinite(n) && Math.floor(n) === n;
  }

  function isNonEmptyString(v) {
    return typeof v === 'string' && v.trim().length > 0;
  }

  /* 5.1 通用路径解析：禁止前导 /，空串原样返回（触发占位） */
  function resolve(path) {
    if (typeof path !== 'string' || path === '') return '';
    if (path.charAt(0) === '/') return '';
    return (ROOT === '.' ? './' : '../') + path;
  }

  function link(path) {
    return resolve(path);
  }

  /* 5.6 E-DATA-404 / E-DATA-PARSE：均降级为 []，不抛异常 */
  function loadJSON(path) {
    var url = resolve(path);
    if (!url) return Promise.resolve([]);
    return fetch(url, { cache: 'no-cache' })
      .then(function (res) {
        if (!res.ok) return []; // E-DATA-404
        return res.json();
      })
      .catch(function () {
        return []; // E-DATA-PARSE / 网络异常
      })
      .then(function (data) {
        return Array.isArray(data) ? data : [];
      });
  }

  /* 5.2 E-DATA-SCHEMA：丢弃非法元素，保留合法元素 */
  function validateSeries(raw) {
    if (!raw || typeof raw !== 'object') return null;
    if (!isNonEmptyString(raw.id) || raw.id.length > 40 || !ID_RE.test(raw.id)) return null;
    if (!isNonEmptyString(raw.slug) || raw.slug.length > 40 || !SLUG_RE.test(raw.slug)) return null;
    if (!isNonEmptyString(raw.title)) return null;
    if (!isNonEmptyString(raw.description)) return null;
    if (!isNonEmptyString(raw.coverPhotoId)) return null;
    if (!isInt(raw.year) || raw.year < 0 || raw.year > 9999) return null;
    if (!isInt(raw.order) || raw.order < 1) return null;
    return {
      id: raw.id,
      slug: raw.slug,
      title: raw.title,
      subtitle: typeof raw.subtitle === 'string' ? raw.subtitle : '',
      description: raw.description,
      coverPhotoId: raw.coverPhotoId,
      year: raw.year,
      yearRange: typeof raw.yearRange === 'string' ? raw.yearRange : '',
      order: raw.order
    };
  }

  /* 5.3 E-DATA-SCHEMA：丢弃非法元素，保留合法元素 */
  function validatePhoto(raw) {
    if (!raw || typeof raw !== 'object') return null;
    if (!isNonEmptyString(raw.id) || !PHOTO_ID_RE.test(raw.id)) return null;
    if (!isNonEmptyString(raw.slug) || raw.slug.length > 40 || !SLUG_RE.test(raw.slug)) return null;
    if (!isNonEmptyString(raw.seriesId)) return null;
    if (!isNonEmptyString(raw.title)) return null;
    if (!isNonEmptyString(raw.location)) return null;
    if (!isNonEmptyString(raw.date)) return null;
    var dateOk = raw.date === '未记录' || DATE_RE.test(raw.date);
    if (!dateOk) return null;
    if (!isInt(raw.year)) return null;
    if (raw.date === '未记录' ? raw.year !== 0 : raw.year !== Number(raw.date.slice(0, 4))) return null;
    if (!isNonEmptyString(raw.alt) || raw.alt.length < 8) return null;
    if (!isInt(raw.width) || raw.width < 1 || !isInt(raw.height) || raw.height < 1) return null;
    if (typeof raw.thumbSrc !== 'string' || typeof raw.fullSrc !== 'string') return null;
    if (!Array.isArray(raw.srcset)) return null;
    if (!isNonEmptyString(raw.camera) || !isNonEmptyString(raw.lens) ||
        !isNonEmptyString(raw.focalLength) || !isNonEmptyString(raw.aperture) ||
        !isNonEmptyString(raw.shutter)) return null;
    if (!isInt(raw.iso) || raw.iso < 0) return null;
    if (LICENSES.indexOf(raw.license) === -1) return null;
    if (!isInt(raw.order) || raw.order < 1) return null;

    var candidates = [];
    for (var i = 0; i < raw.srcset.length; i++) {
      var c = raw.srcset[i];
      if (!c || typeof c !== 'object') return null;
      if (typeof c.src !== 'string' || c.src.charAt(0) === '/' || c.src === '') return null;
      if (!isInt(c.width) || c.width < 1 || !isInt(c.height) || c.height < 1) return null;
      candidates.push({ src: c.src, width: c.width, height: c.height });
    }
    candidates.sort(function (a, b) { return a.width - b.width; });

    return {
      id: raw.id,
      slug: raw.slug,
      seriesId: raw.seriesId,
      title: raw.title,
      location: raw.location,
      date: raw.date,
      year: raw.year,
      caption: typeof raw.caption === 'string' ? raw.caption : '',
      alt: raw.alt,
      width: raw.width,
      height: raw.height,
      thumbSrc: raw.thumbSrc,
      fullSrc: raw.fullSrc,
      srcset: candidates,
      camera: raw.camera,
      lens: raw.lens,
      focalLength: raw.focalLength,
      aperture: raw.aperture,
      shutter: raw.shutter,
      iso: raw.iso,
      license: raw.license,
      order: raw.order
    };
  }

  function uniqueBy(arr, keyFn) {
    var seen = Object.create(null);
    return arr.filter(function (item) {
      var k = keyFn(item);
      if (seen[k]) return false;
      seen[k] = true;
      return true;
    });
  }

  /* 按 5.4 生成 srcset 字符串；无候选项但有真实路径时退化为主图单候选 */
  function buildSrcset(photo, mode) {
    var path = mode === 'full' ? photo.fullSrc : photo.thumbSrc;
    if (!path) return '';
    var maxWidth = mode === 'full' ? null : 1200;
    var picked = photo.srcset.filter(function (c) {
      return maxWidth === null || c.width <= maxWidth;
    });
    if (!picked.length) {
      return resolve(path) + ' ' + photo.width + 'w';
    }
    return picked.map(function (c) {
      return resolve(c.src) + ' ' + c.width + 'w';
    }).join(', ');
  }

  function sizesFor(mode) {
    return SIZES[mode] || SIZES.full;
  }

  function exifValue(photo, key) {
    if (!photo) return '未记录';
    if (key === 'iso') return photo.iso === 0 ? '未记录' : String(photo.iso);
    var v = photo[key];
    return isNonEmptyString(v) ? v : '未记录';
  }

  /* 5.14 无图占位块：role="img" + aria-label="照片待补充"，不绑定任何点击 */
  function createPlaceholder(slug) {
    var box = document.createElement('div');
    box.className = 'photo-placeholder';
    box.setAttribute('role', 'img');
    box.setAttribute('aria-label', '照片待补充');

    var tag = document.createElement('span');
    tag.className = 'placeholder-tag';
    tag.textContent = 'NO IMAGE';
    box.appendChild(tag);

    var slugEl = document.createElement('span');
    slugEl.className = 'placeholder-slug';
    slugEl.textContent = slug || '';
    box.appendChild(slugEl);
    return box;
  }

  /* 构建 <img> 或直接返回占位块；E-IMG-LOAD 单次降级，不重试、不报错 */
  function buildImage(photo, mode, options) {
    options = options || {};
    var path = mode === 'full' ? photo.fullSrc : photo.thumbSrc;
    if (!path) return createPlaceholder(photo.slug);

    var img = document.createElement('img');
    img.setAttribute('width', String(photo.width));
    img.setAttribute('height', String(photo.height));
    img.alt = photo.alt;
    img.sizes = sizesFor(mode);
    img.srcset = buildSrcset(photo, mode);
    img.loading = options.eager ? 'eager' : 'lazy';
    img.decoding = options.eager ? 'sync' : 'async';
    if (options.eager) img.setAttribute('fetchpriority', 'high');
    if (options.className) img.className = options.className;

    img.addEventListener('error', function () {
      if (img.getAttribute('data-degraded') === '1') return;
      img.setAttribute('data-degraded', '1');
      var ph = createPlaceholder(photo.slug);
      if (typeof options.onDegrade === 'function') {
        options.onDegrade(ph, img);
      } else if (img.parentNode) {
        img.parentNode.replaceChild(ph, img);
      }
    });

    img.src = resolve(path);
    return img;
  }

  /* 5.2 派生字段：photoCount / coverAlt / 封面 src/srcset/alt 全部靠外键计算 */
  function deriveData(rawSeries, rawPhotos) {
    var series = uniqueBy(rawSeries.map(validateSeries).filter(Boolean), function (s) { return s.id; })
      .sort(function (a, b) { return a.order - b.order; });
    var seriesIds = Object.create(null);
    series.forEach(function (s) { seriesIds[s.id] = true; });

    // E-DATA-FK：孤儿照片跳过
    var photos = uniqueBy(rawPhotos.map(validatePhoto).filter(Boolean), function (p) { return p.id; })
      .filter(function (p) { return !!seriesIds[p.seriesId]; });
    var photoById = Object.create(null);
    photos.forEach(function (p) { photoById[p.id] = p; });

    var data = {
      series: series,
      photos: photos,
      photoById: photoById,
      getSeriesBySlug: function (slug) {
        for (var i = 0; i < series.length; i++) if (series[i].slug === slug) return series[i];
        return null;
      },
      getPhotoBySlug: function (slug) {
        for (var i = 0; i < photos.length; i++) if (photos[i].slug === slug) return photos[i];
        return null;
      },
      getPhotosBySeries: function (seriesId) {
        return photos.filter(function (p) { return p.seriesId === seriesId; })
          .sort(function (a, b) { return a.order - b.order; });
      },
      getPhotoCount: function (seriesId) {
        return photos.filter(function (p) { return p.seriesId === seriesId; }).length;
      },
      // E-DATA-FK：coverPhotoId 缺失时返回 null，调用方降级为占位
      getCoverPhoto: function (s) {
        return s && photoById[s.coverPhotoId] ? photoById[s.coverPhotoId] : null;
      }
    };
    return data;
  }

  function loadSiteData() {
    return Promise.all([loadJSON('data/series.json'), loadJSON('data/photos.json')])
      .then(function (results) {
        return deriveData(results[0], results[1]);
      })
      .catch(function () {
        return deriveData([], []);
      });
  }

  global.SITE_DATA_LIB = {
    ROOT: ROOT,
    resolve: resolve,
    link: link,
    loadJSON: loadJSON,
    validateSeries: validateSeries,
    validatePhoto: validatePhoto,
    deriveData: deriveData,
    loadSiteData: loadSiteData,
    buildSrcset: buildSrcset,
    sizesFor: sizesFor,
    exifValue: exifValue,
    createPlaceholder: createPlaceholder,
    buildImage: buildImage
  };
})(window);
