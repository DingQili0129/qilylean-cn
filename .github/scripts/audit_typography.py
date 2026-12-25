#!/usr/bin/env python3
# Audit typography differences: CN site (source of truth) vs this repo (intl).
import json, re, time, urllib.request, urllib.error
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
UA = {'User-Agent': 'Mozilla/5.0 (compatible; QilyLeanAudit/1.0)'}
TYPO = ('font-family', 'font-size', 'font-weight', 'line-height', 'letter-spacing', 'font-style')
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
def rules(css):
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    out = {}
    # crude: capture selector{decls}; media context ignored, last wins
    for sel, body in re.findall(r'([^{}]+)\{([^{}]+)\}', css):
        sel = ' '.join(sel.split())
        if sel.startswith('@') or not sel: continue
        d = {}
        for decl in body.split(';'):
            if ':' in decl:
                k, v = decl.split(':', 1)
                k, v = k.strip().lower(), ' '.join(v.split())
                if k in TYPO: d[k] = v
        if d: out.setdefault(sel, {}).update(d)
    return out
def css_links(html):
    return sorted(set(re.findall(r'href="([^"]+\.css[^"]*)"', html)))
def inline_typo(html):
    n = 0; vals = Counter()
    for st in re.findall(r'style="([^"]*)"', html):
        for k in TYPO:
            m = re.search(k + r'\s*:\s*([^;]+)', st)
            if m: n += 1; vals[k + ':' + m.group(1).strip()] += 1
    for block in re.findall(r'<style[^>]*>(.*?)</style>', html, re.S | re.I):
        for sel, d in rules(block).items():
            n += len(d)
    return n, vals
def main():
    htmls = [p for p in ROOT.rglob('*.html') if '.github' not in p.parts]
    def url_of(p):
        rel = p.relative_to(ROOT).as_posix()
        if rel == 'index.html': return '/'
        if rel.endswith('/index.html'): return '/' + rel[:-len('index.html')]
        return '/' + rel
    paths = {url_of(p): p for p in htmls}
    print('html pages', len(paths))
    with ThreadPoolExecutor(max_workers=16) as ex:
        cn_pages = {u.replace('https://qilylean.cn', ''): (st, body)
                    for u, st, body in ex.map(fetch, ['https://qilylean.cn' + u for u in paths])}
    css_files = [p for p in ROOT.rglob('*.css') if '.github' not in p.parts]
    css_paths = ['/' + p.relative_to(ROOT).as_posix() for p in css_files]
    with ThreadPoolExecutor(max_workers=16) as ex:
        cn_css = {u.replace('https://qilylean.cn', ''): (st, body)
                  for u, st, body in ex.map(fetch, ['https://qilylean.cn' + u for u in css_paths])}
    rep = []
    rep.append('# 全站字体字号审计（中国站为准 vs 国际站仓库）2026-12-15\n')
    rep.append('- HTML页面总数：%d' % len(paths))
    ok = sum(1 for st, _ in cn_pages.values() if st == 200)
    rep.append('- 中国站同路径200：%d；非200：%d' % (ok, len(paths) - ok))
    # CSS file comparison
    rep.append('\n## CSS文件逐个对照（字体声明差异）')
    total_diff_sel = 0
    for p, cp in zip(css_files, css_paths):
        st, body = cn_css.get(cp, (0, ''))
        local = p.read_text(encoding='utf-8', errors='replace')
        if st != 200:
            rep.append('- `%s` 中国站无此文件（%s），本地%d字节' % (cp, st, len(local))); continue
        a, b = rules(local), rules(body)
        diffs = []
        for sel in sorted(set(a) | set(b)):
            if a.get(sel) != b.get(sel):
                diffs.append((sel, a.get(sel), b.get(sel)))
        total_diff_sel += len(diffs)
        rep.append('- `%s` 本地规则%d / 中国站规则%d / 字体差异选择器%d' % (cp, len(a), len(b), len(diffs)))
        for sel, la, lb in diffs[:25]:
            rep.append('  - `%s` 国际=%s 中国=%s' % (sel[:140], la, lb))
    rep.append('- 字体差异选择器合计：%d' % total_diff_sel)
    # page-level: css link sets + inline typo
    link_diff = Counter(); inline_diff_pages = 0; examples = []
    cn_only_css = Counter(); com_only_css = Counter()
    for u, p in sorted(paths.items()):
        st, body = cn_pages.get(u, (0, ''))
        if st != 200: continue
        local = p.read_text(encoding='utf-8', errors='replace')
        la = set(x.split('?')[0] for x in css_links(local))
        lb = set(x.split('?')[0] for x in css_links(body))
        if la != lb:
            link_diff[u.split('/')[1] or 'home'] += 1
            for x in lb - la: cn_only_css[x] += 1
            for x in la - lb: com_only_css[x] += 1
            if len(examples) < 30: examples.append((u, sorted(lb - la), sorted(la - lb)))
        na, _ = inline_typo(local); nb, _ = inline_typo(body)
        if na != nb: inline_diff_pages += 1
    rep.append('\n## 页面CSS引用差异')
    rep.append('- 引用集合不同页面按一级目录：%s' % dict(link_diff.most_common()))
    rep.append('- 中国站多引用：%s' % dict(cn_only_css.most_common(20)))
    rep.append('- 国际站多引用：%s' % dict(com_only_css.most_common(20)))
    for u, a, b in examples:
        rep.append('  - %s 中国多=%s 国际多=%s' % (u, a, b))
    rep.append('- 内联/页内style字体声明数不同页面：%d' % inline_diff_pages)
    # root font declarations in cn vs local main css candidates
    rep.append('\n## 根字体声明抽样（body/html/:root）')
    for p, cp in zip(css_files, css_paths):
        st, body = cn_css.get(cp, (0, ''))
        if st != 200: continue
        a, b = rules(p.read_text(encoding='utf-8', errors='replace')), rules(body)
        for sel in ('body', 'html', ':root'):
            if sel in a or sel in b:
                rep.append('- `%s` %s 国际=%s 中国=%s' % (cp, sel, a.get(sel), b.get(sel)))
    (ROOT / '.github' / 'typography-audit-report.md').write_text('\n'.join(rep) + '\n', encoding='utf-8')
    print('\n'.join(rep[:60]))
if __name__ == '__main__':
    main()
