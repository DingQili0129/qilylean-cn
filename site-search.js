/* QilyLean site search — public (.com) standalone, rewritten 2026-11-30.
 *
 * Contract with assets/cn-footer-actions-v1.js openSearch():
 *   - The dock 本站搜索 button calls window.QilySiteSearch.open() when present.
 *   - Otherwise the footer loads this file as /site-search.js?v=20260826-search-navigation-v2
 *     and calls QilySiteSearch.open() on load; on script error it shows the
 *     "本站搜索加载失败" toast. This file must therefore exist in the repo
 *     root and define window.QilySiteSearch with an open() method.
 *
 * Why a rewrite (2026-11-30): /site-search.js was missing from the .com repo
 * (lost when .com moved to the new GitHub account; the .cn backup it was
 * seeded from never had it, and live .cn 404s it too), so every tap on
 * 本站搜索 failed with the toast. The previous implementation also depended
 * on /qilylean/site-search-index.json and /qilylean/daily/index.json, which
 * are likewise absent, and otherwise crawled every page client-side.
 *
 * Index sources, in order:
 *   1. /archive/content-manifest.json — the same titled index the .cn
 *      mainland dialog uses (443 items: title + url + category). One fetch.
 *   2. /sitemap.xml — merged in, so pages newer than the manifest (the
 *      manifest is currently a few briefings stale) are still findable by URL.
 * If the manifest fails, the sitemap alone is used; if both fail, the dialog
 * still opens and says so in plain words, with the four quick links — never
 * a dead toast.
 *
 * UI reuses the mainland dialog markup (#qilyCnFooterSearch) so the shared
 * footer CSS (cn-footer-actions-v1.css, byte-identical on both sites) styles
 * it exactly like .cn. No new CSS, no redesign, same dock button behaviour.
 */
(function () {
  'use strict';

  if (window.QilySiteSearch) return;

  var QUICK_LINKS = [
    { title: '知识资产', url: '/knowledge/', category: '知识索引' },
    { title: '精选简报', url: '/briefs/', category: '长期档案' },
    { title: '代表项目', url: '/notes/', category: '实践与成果' },
    { title: '信任中心', url: '/trust/', category: '公开记录' }
  ];
  var MAX_RESULTS = 50;

  var dialog = null;
  var input = null;
  var list = null;
  var status = null;
  var focusBefore = null;
  var index = null; /* Array of {title, url, category}, null while loading */
  var indexFailed = false; /* true when manifest AND sitemap both failed */
  var loading = null; /* in-flight index promise */

  function normalize(value) {
    return String(value || '').normalize('NFKC').trim();
  }

  function lower(value) {
    return normalize(value).toLocaleLowerCase('zh-CN');
  }

  function compact(value) {
    return lower(value).replace(/[\s\-_/+()（）·,.，。:：]/g, '');
  }

  function sameOrigin(url) {
    try {
      return new URL(url, location.origin).origin === location.origin && url.charAt(0) === '/';
    } catch (error) {
      return false;
    }
  }

  function cleanUrl(url) {
    try {
      var u = new URL(url, location.origin);
      if (/^\/(?:archive\/profile\/ai(?:\/index\.html|\/)?|ai\.html)$/i.test(u.pathname)) return '';
      if (u.pathname === '/archive/knowledge/terminology/' && u.searchParams.get('term') && /^#term-.+/.test(u.hash)) {
        return u.pathname + '?term=' + encodeURIComponent(u.searchParams.get('term')) + u.hash;
      }
      u.hash = '';
      u.search = '';
      return u.pathname;
    } catch (error) {
      return '';
    }
  }

  function loadManifest() {
    return fetch('/archive/content-manifest.json?v=20261220-term1', { credentials: 'same-origin' }).then(function (response) {
      if (!response.ok) throw new Error('manifest ' + response.status);
      return response.json();
    }).then(function (data) {
      var rows = (Array.isArray(data.items) ? data.items : []).concat(Array.isArray(data.terms) ? data.terms : []);
      return rows.filter(function (row) {
        return row && typeof row.title === 'string' && typeof row.url === 'string' && sameOrigin(row.url) && cleanUrl(row.url);
      }).map(function (row) {
        return { title: normalize(row.title), url: cleanUrl(row.url), category: normalize(row.category || '') };
      });
    });
  }

  function loadSitemapUrls() {
    return fetch('/sitemap.xml?v=20261220-term1', {
      credentials: 'same-origin',
      headers: { Accept: 'application/xml,text/xml;q=0.9,*/*;q=0.8' }
    }).then(function (response) {
      if (!response.ok) throw new Error('sitemap ' + response.status);
      return response.text();
    }).then(function (xmlText) {
      var xml = new DOMParser().parseFromString(xmlText, 'application/xml');
      var urls = [];
      Array.prototype.forEach.call(xml.querySelectorAll('loc'), function (node) {
        var u = cleanUrl(normalize(node.textContent));
        if (u && sameOrigin(u)) urls.push(u);
      });
      return urls;
    });
  }

  function loadIndex() {
    if (index) return Promise.resolve(index);
    if (loading) return loading;
    loading = loadManifest().then(function (rows) {
      /* Merge sitemap URLs so pages newer than the manifest stay findable. */
      return loadSitemapUrls().then(function (urls) {
        var seen = {};
        rows.forEach(function (row) { seen[row.url] = true; });
        urls.forEach(function (url) {
          if (seen[url]) return;
          seen[url] = true;
          /* No title in the sitemap: show the URL itself, honestly. */
          rows.push({ title: url, url: url, category: '' });
        });
        return rows;
      }, function () { return rows; }); /* sitemap failure: manifest alone is enough */
    }).catch(function () {
      /* Manifest failed: fall back to sitemap-only entries. */
      return loadSitemapUrls().then(function (urls) {
        return urls.map(function (url) { return { title: url, url: url, category: '' }; });
      });
    }).then(function (rows) {
      index = rows;
      return rows;
    }, function () {
      index = [];
      indexFailed = true;
      return index;
    });
    return loading;
  }

  function matchScore(row, terms) {
    var hay = compact(row.title + ' ' + (row.category || '') + ' ' + (row.category === '制造术语' ? '' : row.url));
    for (var i = 0; i < terms.length; i++) {
      if (hay.indexOf(terms[i]) === -1) return -1;
    }
    var title = compact(row.title);
    if (title.indexOf(terms[0]) === 0) return 3;
    if (title.indexOf(terms[0]) !== -1) return 2;
    if (compact(row.category || '').indexOf(terms[0]) !== -1) return 1;
    return 0;
  }

  function render() {
    if (!dialog) return;
    var query = lower(input.value);
    var terms = query.split(/[\s,，。；;、|/]+/).map(compact).filter(function (term) { return term.length > 0; });
    list.textContent = '';
    var seen = {};
    var rows = QUICK_LINKS.concat(index || []).filter(function (row) {
      if (seen[row.url]) return false;
      seen[row.url] = true;
      return true;
    });
    var matched;
    if (!terms.length) {
      matched = QUICK_LINKS.slice();
    } else {
      matched = [];
      rows.forEach(function (row) {
        var score = matchScore(row, terms);
        if (score >= 0) matched.push({ row: row, score: score });
      });
      matched.sort(function (a, b) { return b.score - a.score; });
      matched = matched.map(function (item) { return item.row; });
    }
    var termCount = (terms.length ? matched : rows).filter(function(row){ return row.category === '制造术语'; }).length;
    var note = termCount ? '，其中 ' + termCount + ' 项术语' : '';
    matched.slice(0, MAX_RESULTS).forEach(function (row) {
      var li = document.createElement('li');
      var link = document.createElement('a');
      link.href = row.url;
      link.textContent = row.category ? row.title + ' ｜ ' + row.category : row.title;
      li.appendChild(link);
      list.appendChild(li);
    });
    if (indexFailed) {
      status.textContent = '完整索引暂时不可用，可先进入知识资产浏览。';
    } else if (!index) {
      status.textContent = '正在加载完整索引…';
    } else if (!terms.length) {
      status.textContent = '已加载 ' + rows.length + ' 项内容' + note + '，输入关键词开始搜索。';
    } else {
      status.textContent = matched.length
        ? '找到 ' + matched.length + ' 项内容' + note + (matched.length > MAX_RESULTS ? '，显示前' + MAX_RESULTS + '项。' : '。')
        : '未找到与“' + query + '”相关的内容，可尝试缩短关键词，或直接进入知识资产浏览。';
    }
  }

  function createDialog() {
    if (dialog) return dialog;
    dialog = document.createElement('dialog');
    dialog.id = 'qilyCnFooterSearch';
    dialog.className = 'qily-cn-footer-search';
    dialog.setAttribute('aria-labelledby', 'qilyCnFooterSearchTitle');
    /* Same markup as the .cn mainland dialog, so the shared footer CSS styles it identically. */
    dialog.innerHTML = '<div class="qily-cn-footer-search-head"><h2 id="qilyCnFooterSearchTitle">本站搜索</h2><button type="button" data-qily-search-close aria-label="关闭本站搜索">关闭 ×</button></div><label for="qilyCnFooterSearchInput">输入知识、项目、术语或简报关键词</label><input id="qilyCnFooterSearchInput" type="search" autocomplete="off" placeholder="例如：SMED、标准工时、工厂规划"><p role="status" aria-live="polite"></p><ul></ul>';
    (document.body || document.documentElement).appendChild(dialog);
    input = dialog.querySelector('input');
    list = dialog.querySelector('ul');
    status = dialog.querySelector('[role="status"]');
    dialog.querySelector('[data-qily-search-close]').addEventListener('click', function () { dialog.close(); });
    dialog.addEventListener('close', function () {
      if (focusBefore && focusBefore.focus) focusBefore.focus();
    });
    var timer = null;
    input.addEventListener('input', function () {
      clearTimeout(timer);
      timer = setTimeout(render, 120);
    });
    return dialog;
  }

  function openSearch() {
    var d = createDialog();
    focusBefore = document.activeElement;
    if (!d.open) {
      if (typeof d.showModal === 'function') d.showModal();
      else d.setAttribute('open', '');
    }
    input.focus();
    render();
    loadIndex().then(function () { render(); });
  }

  window.QilySiteSearch = {
    open: openSearch,
    rebuild: function () {
      index = null;
      indexFailed = false;
      loading = null;
      return loadIndex();
    }
  };
})();
/* qily-lightbox-v32 image click enlarge restored site-wide */
(function(){if(window.__qilyLightboxV32)return;window.__qilyLightboxV32=1;function close(){var o=document.querySelector('.qily-lightbox');if(o)o.remove();document.removeEventListener('keydown',esc);}function esc(e){if(e.key==='Escape')close();}document.addEventListener('click',function(e){var img=e.target.closest?e.target.closest('main img'):null;if(!img||img.closest('.qily-lightbox'))return;if(img.clientWidth<80||img.clientHeight<60)return;var src=img.getAttribute('data-full')||img.currentSrc||img.src;if(!src)return;e.preventDefault();e.stopPropagation();close();var o=document.createElement('div');o.className='qily-lightbox';o.setAttribute('role','dialog');var b=document.createElement('button');b.className='qily-lightbox-close';b.type='button';b.textContent='x';var i=document.createElement('img');i.src=src;i.alt=img.alt||'';o.appendChild(i);o.appendChild(b);o.addEventListener('click',close);document.body.appendChild(o);document.addEventListener('keydown',esc);},true);})();
/* qily-lightbox-v35 image click enlarge restored site-wide */
(function(){if(window.__qilyLightboxV35)return;window.__qilyLightboxV35=1;function close(){var o=document.querySelector('.qily-lightbox');if(o)o.remove();document.removeEventListener('keydown',esc);}function esc(e){if(e.key==='Escape')close();}document.addEventListener('click',function(e){var img=e.target.closest?e.target.closest('main img'):null;if(!img||img.closest('.qily-lightbox'))return;if(img.clientWidth<80||img.clientHeight<60)return;var src=img.getAttribute('data-full')||img.currentSrc||img.src;if(!src)return;e.preventDefault();e.stopPropagation();close();var o=document.createElement('div');o.className='qily-lightbox';o.setAttribute('role','dialog');var b=document.createElement('button');b.className='qily-lightbox-close';b.type='button';b.textContent='x';var i=document.createElement('img');i.src=src;i.alt=img.alt||'';o.appendChild(i);o.appendChild(b);o.addEventListener('click',close);document.body.appendChild(o);document.addEventListener('keydown',esc);},true);})();
