#!/usr/bin/env python3
# Clone CN brief P0 items to international site. Lecture players untouched.
import html, re, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
BRIEFS = sorted((ROOT / 'briefs' / 'archive').glob('*/index.html'))
OLD = '｜今日简报｜精益制造经验分享｜QilyLean｜启力精益'
NEW = '｜精选简报｜QilyLean｜启力精益'
STEPS = ['定义问题', '统一口径', '现场验证', '标准闭环']
UA = {'User-Agent': 'Mozilla/5.0 (compatible; QilyLeanClone/1.0)'}
def fetch(date):
    url = 'https://qilylean.cn/briefs/archive/' + date + '/'
    for i in range(3):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=25) as r:
                return date, r.read().decode('utf-8', 'replace')
        except Exception as e:
            print('FETCH-FAIL', date, e)
            time.sleep(2 * (i + 1))
    return date, ''
def text_of(f):
    return html.unescape(re.sub(r'<[^>]+>', '', f)).strip()
def cn_fields(page):
    title = h1 = func = ''
    m = re.search(r'<title>(.*?)</title>', page, re.S | re.I)
    if m: title = text_of(m.group(1))
    for m in re.finditer(r'<h1[^>]*>(.*?)</h1>', page, re.S | re.I):
        t = text_of(m.group(1))
        if t and t != '精选简报':
            h1 = t; break
    m = re.search(r'(相关职能接口(?:（[^<]*）)?：)', page)
    if m: func = text_of(m.group(1))
    return title, h1, func
def marks(s):
    return (s.count('brief-audio'), s.count('data-segment'), len(re.findall(r'三十九段|四十段', s)))
def fix_svg(path):
    s = path.read_text(encoding='utf-8', errors='replace'); orig = s
    s = s.replace('QilyLean今日简报', 'QilyLean精选简报')
    if all(step in s for step in STEPS):
        for step, x in zip(STEPS, [195, 435, 675, 905]):
            pat = re.compile(r'<text([^>]*)>' + re.escape(step) + r'</text>')
            def repl(m, x=x, step=step):
                a = m.group(1)
                a = re.sub(r'\sx="[^"]*"', ' x="%d"' % x, a)
                a = re.sub(r'\sy="[^"]*"', ' y="838"', a)
                a = re.sub(r'text-anchor="[^"]*"', 'text-anchor="middle"', a) if 'text-anchor' in a else a + ' text-anchor="middle"'
                a = re.sub(r'fill="[^"]*"', 'fill="#ffffff"', a) if 'fill=' in a else a + ' fill="#ffffff"'
                return '<text' + a + '>' + step + '</text>'
            s = pat.sub(repl, s, count=1)
    if s != orig:
        path.write_text(s, encoding='utf-8'); return 1
    return 0
def main():
    dates = [p.parent.name for p in BRIEFS]
    print('briefs=', len(dates))
    with ThreadPoolExecutor(max_workers=8) as ex:
        cn = dict(ex.map(fetch, dates))
    st = dict(files=0, title=0, h1=0, func=0, fail=0, svg=0, index=0); fails = []
    for p in BRIEFS:
        date = p.parent.name
        s = p.read_text(encoding='utf-8', errors='replace')
        orig, mk = s, marks(s)
        title, h1, func = cn_fields(cn.get(date, ''))
        if not cn.get(date):
            st['fail'] += 1; fails.append(date)
        if title:
            s2 = re.sub(r'<title>.*?</title>', '<title>' + html.escape(title, quote=False) + '</title>', s, count=1, flags=re.S | re.I)
            if s2 != s: st['title'] += 1; s = s2
        s = s.replace(OLD, NEW)
        hero = re.search(r'<h1([^>]*)>\s*精选简报\s*</h1>', s)
        art = None
        for m in re.finditer(r'<h1([^>]*)>(.*?)</h1>', s, re.S | re.I):
            if text_of(m.group(2)) != '精选简报':
                art = m; break
        if art and h1 and text_of(art.group(2)) != h1:
            s = s[:art.start()] + '<h1 class="brief-article-title">' + html.escape(h1, quote=False) + '</h1>' + s[art.end():]
            st['h1'] += 1
        elif hero:
            m = re.search(r'<h2([^>]*)>(.*?)</h2>', s[hero.end():], re.S | re.I)
            if m:
                label = html.escape(h1, quote=False) if h1 else m.group(2).strip()
                a, b = hero.end() + m.start(), hero.end() + m.end()
                s = s[:a] + '<h1 class="brief-article-title">' + label + '</h1>' + s[b:]
                s = s.replace(hero.group(0), '<p class="brief-hero-title">精选简报</p>', 1)
                st['h1'] += 1
        if func and '（' in func:
            s2, n = re.subn(r'<strong>相关职能接口：</strong>', '<strong>' + html.escape(func, quote=False) + '</strong>', s, count=1)
            if n == 0:
                s2, n = re.subn(r'相关职能接口：', html.escape(func, quote=False), s, count=1)
            if n: st['func'] += 1; s = s2
        s = re.sub(r'(daily-[\w-]+\.svg\?v=)[\w.-]+', r'\g<1>20261215-p0svg', s)
        s = re.sub(r'(brief-visual-parity\.css\?v=)[\w.-]+', r'\g<1>20261215-p0', s)
        assert marks(s) == mk, 'lecture marks changed ' + date
        if s != orig:
            p.write_text(s, encoding='utf-8'); st['files'] += 1
    for svg in ROOT.rglob('daily-*.svg'):
        st['svg'] += fix_svg(svg)
    for rel in ['briefs/index.html', 'briefs/archive/index.html', 'assets/site-search-index.json', 'assets/daily-brief-manifest.json']:
        f = ROOT / rel
        if f.exists():
            t = f.read_text(encoding='utf-8', errors='replace'); t2 = t.replace(OLD, NEW)
            if t2 != t:
                f.write_text(t2, encoding='utf-8'); st['index'] += 1
    css = ROOT / 'assets' / 'brief-visual-parity.css'
    if css.exists():
        t = css.read_text(encoding='utf-8', errors='replace')
        if 'brief-hero-title' not in t:
            t += ('\n/* P0 clone 2026-12-15 */\n'
                  '.daily-hero .brief-hero-title{font-size:clamp(2.2rem,5vw,4rem);line-height:1.05;font-weight:800;color:#fff;margin:.35rem 0;letter-spacing:.02em}\n'
                  '.brief-article-title{font-size:clamp(1.7rem,3.2vw,2.5rem);line-height:1.3;margin:.4rem 0 1rem;color:#123c3d}\n')
            css.write_text(t, encoding='utf-8')
    (ROOT / '.github' / 'clone-cn-briefs-p0-report.md').write_text(
        '# 精选简报P0克隆中国站报告（2026-12-15）\n\n'
        '- 简报总期数：%d\n- 改动简报文件：%d\n- 克隆中国站title：%d\n'
        '- H1整改：%d\n- 职能句括号克隆：%d\n- SVG白字修复：%d\n'
        '- 索引后缀同步文件：%d\n- 中国站抓取失败：%d %s\n'
        '- 讲课：未触碰播放器与段数（中国40段/国际39段不动，逐文件断言）\n'
        % (len(dates), st['files'], st['title'], st['h1'], st['func'], st['svg'], st['index'], st['fail'], fails),
        encoding='utf-8')
    print(st); print('fails:', fails)
if __name__ == '__main__':
    main()
