#!/usr/bin/env python3
# Unify intl typography to CN site, whole site (not only homepage).
# Per page: clone CN stylesheet link stack/order, drop stale perf bundles,
# keep intl-only stylesheets last. Lecture players/segments untouched.
import re, time, urllib.request, urllib.error
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
UA = {'User-Agent': 'Mozilla/5.0 (compatible; QilyLeanClone/1.0)'}
def fetch(url):
    for i in range(3):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=25) as r:
                return url, r.status, r.read().decode('utf-8', 'replace')
        except urllib.error.HTTPError as e:
            return url, e.code, ''
        except Exception:
            time.sleep(2 * (i + 1))
    return url, 0, ''
def css_hrefs(html):
    out = []
    for tag in re.findall(r'<link[^>]+>', html, re.I):
        if 'stylesheet' in tag:
            m = re.search(r'href="([^"]+)"', tag)
            if m and '.css' in m.group(1): out.append(m.group(1))
    return out
def base(href):
    return href.split('?')[0]
def exists(href):
    p = base(href).lstrip('/')
    return (ROOT / p).exists()
def marks(s):
    return (s.count('brief-audio'), s.count('data-segment'),
            len(re.findall(r'三十九段|四十段', s)))
def main():
    htmls = [p for p in ROOT.rglob('*.html') if '.github' not in p.parts]
    def url_of(p):
        rel = p.relative_to(ROOT).as_posix()
        if rel == 'index.html': return '/'
        if rel.endswith('/index.html'): return '/' + rel[:-len('index.html')]
        return '/' + rel
    paths = {url_of(p): p for p in htmls}
    with ThreadPoolExecutor(max_workers=16) as ex:
        cn = {u.replace('https://qilylean.cn', ''): (st, body)
              for u, st, body in ex.map(fetch, ['https://qilylean.cn' + u for u in paths])}
    st = Counter(); missing = Counter(); skipped = []
    for u, p in sorted(paths.items()):
        status, body = cn.get(u, (0, ''))
        if status != 200:
            st['skipped'] += 1; skipped.append(u); continue
        s = p.read_text(encoding='utf-8', errors='replace')
        orig, mk = s, marks(s)
        cn_links = css_hrefs(body)
        local_links = css_hrefs(s)
        new_links, seen = [], set()
        for h in cn_links:
            if base(h) in seen: continue
            if not exists(h):
                missing[base(h)] += 1; continue
            seen.add(base(h)); new_links.append(h)
        for h in local_links:
            if base(h) in seen: continue
            if '/assets/perf/bundle-' in h:
                st['bundle_removed'] += 1; continue
            seen.add(base(h)); new_links.append(h)
        if not new_links: continue
        tags = '\n'.join('<link rel="stylesheet" href="%s">' % h for h in new_links)
        # remove existing stylesheet links, insert new stack at first position
        first = [True]
        def repl(m):
            if first[0]:
                first[0] = False; return tags
            return ''
        s = re.sub(r'<link[^>]*rel="stylesheet"[^>]*>', repl, s, flags=re.I)
        if first[0]:  # no stylesheet link existed; insert before </head>
            s = s.replace('</head>', tags + '\n</head>', 1)
        s = re.sub(r'(brief-visual-parity\.css\?v=)[\w.-]+', r'\g<1>20261215-typo', s)
        assert marks(s) == mk, 'lecture marks changed ' + u
        if s != orig:
            p.write_text(s, encoding='utf-8'); st['pages_changed'] += 1
        st['pages'] += 1
        if any('cn-sitewide-visual-parity' in h for h in new_links):
            st['with_cn_sitewide'] += 1
    # Brief title sizes to CN values (.brief-real-title / .daily-hero-title)
    css = ROOT / 'assets' / 'brief-visual-parity.css'
    if css.exists():
        t = css.read_text(encoding='utf-8', errors='replace')
        t = re.sub(r'\.daily-hero \.brief-hero-title\{[^}]*\}',
                   '.daily-hero .brief-hero-title{font-size:clamp(34px,4vw,54px);line-height:1.15;font-weight:800;color:#fff;margin:.35rem 0}', t)
        t = re.sub(r'\.brief-article-title\{[^}]*\}',
                   '.brief-article-title{font-size:clamp(26px,3vw,38px);line-height:1.3;margin:.4rem 0 1rem}', t)
        if 'brief-real-title' not in t:
            t += ('\n/* CN typography parity 2026-12-15 */\n'
                  '.brief-real-title{font-size:clamp(26px,3vw,38px);line-height:1.3}\n'
                  '.daily-hero .daily-hero-title{font-size:clamp(34px,4vw,54px);font-weight:800;line-height:1.15}\n')
        css.write_text(t, encoding='utf-8')
    rep = ('# 全站字体字号统一中国站报告（2026-12-15）\n\n'
           '- 处理页面：%d；改动页面：%d；跳过（中国站无同路径）：%d %s\n'
           '- 移除旧perf打包CSS引用：%d\n- 已加载中国站全站视觉栈(cn-sitewide-visual-parity)：%d页\n'
           '- 中国站引用但仓库缺失的CSS：%s\n'
           '- 简报标题字号对齐中国站：文章标题clamp(26px,3vw,38px)/1.3，页眉标题clamp(34px,4vw,54px)/1.15/800\n'
           '- 根字体两站本已一致：body 18px/1.75，PingFang SC/Microsoft YaHei（审计见typography-audit-report.md）\n'
           '- 讲课：未触碰播放器与段数（逐文件断言）\n'
           % (st['pages'], st['pages_changed'], st['skipped'], skipped,
              st['bundle_removed'], st['with_cn_sitewide'], dict(missing)))
    (ROOT / '.github' / 'typography-unify-report.md').write_text(rep, encoding='utf-8')
    print(rep)
if __name__ == '__main__':
    main()
