#!/usr/bin/env python3
# Leftovers: every HTML file (incl. duplicate URL mappings and 404), download CN CSS missing in repo.
import importlib.util, re
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
spec = importlib.util.spec_from_file_location('u', Path(__file__).with_name('unify_typography_cn.py'))
u = importlib.util.module_from_spec(spec); spec.loader.exec_module(u)
ROOT = u.ROOT
def url_of(p):
    rel = p.relative_to(ROOT).as_posix()
    if rel == 'index.html': return '/'
    if rel.endswith('/index.html'): return '/' + rel[:-len('index.html')]
    return '/' + rel
def main():
    htmls = sorted(p for p in ROOT.rglob('*.html') if '.github' not in p.parts)
    urls = sorted(set(url_of(p) for p in htmls))
    with ThreadPoolExecutor(max_workers=16) as ex:
        cn = {x.replace('https://qilylean.cn', ''): (st, body)
              for x, st, body in ex.map(u.fetch, ['https://qilylean.cn' + x for x in urls])}
    missing = set()
    for st, body in cn.values():
        if st == 200:
            for h in u.css_hrefs(body):
                if not u.exists(h): missing.add(u.base(h))
    downloaded = []
    for m in sorted(missing):
        if not m.startswith('/assets/') or not m.endswith('.css'): continue
        _, st, body = u.fetch('https://qilylean.cn' + m)
        if st == 200 and 0 < len(body) < 2000000:
            dest = ROOT / m.lstrip('/'); dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(body, encoding='utf-8'); downloaded.append(m)
    st = Counter(); skipped = []
    for p in htmls:
        url = url_of(p); status, body = cn.get(url, (0, ''))
        if status != 200 and p.name == '404.html':
            status, body = cn.get('/', (0, ''))  # 404 uses CN homepage style stack
        if status != 200:
            st['skipped'] += 1; skipped.append(p.relative_to(ROOT).as_posix()); continue
        s = p.read_text(encoding='utf-8', errors='replace')
        orig, mk = s, u.marks(s)
        new_links, seen = [], set()
        for h in u.css_hrefs(body):
            if u.base(h) in seen or not u.exists(h): continue
            seen.add(u.base(h)); new_links.append(h)
        for h in u.css_hrefs(s):
            if u.base(h) in seen: continue
            if '/assets/perf/bundle-' in h:
                st['bundle_removed'] += 1; continue
            seen.add(u.base(h)); new_links.append(h)
        if new_links:
            tags = '\n'.join('<link rel="stylesheet" href="%s">' % h for h in new_links)
            first = [True]
            def repl(m):
                if first[0]: first[0] = False; return tags
                return ''
            s = re.sub(r'<link[^>]*rel="stylesheet"[^>]*>', repl, s, flags=re.I)
            if first[0]: s = s.replace('</head>', tags + '\n</head>', 1)
        assert u.marks(s) == mk, 'lecture marks changed ' + url
        if s != orig:
            p.write_text(s, encoding='utf-8'); st['changed'] += 1
        st['processed'] += 1
    remaining = sum(1 for p in htmls if '/assets/perf/bundle-' in p.read_text(encoding='utf-8', errors='replace'))
    rep = ('# 全站字体统一补齐报告（2026-12-15）\n\n- HTML文件：%d；处理：%d；本轮改动：%d；跳过：%d %s\n'
           '- 本轮移除perf打包引用：%d；全站残留perf打包引用文件：%d\n- 从中国站补入缺失CSS：%s\n'
           % (len(htmls), st['processed'], st['changed'], st['skipped'], skipped,
              st['bundle_removed'], remaining, downloaded))
    (ROOT / '.github' / 'typography-unify-report2.md').write_text(rep, encoding='utf-8')
    print(rep)
if __name__ == '__main__':
    main()
