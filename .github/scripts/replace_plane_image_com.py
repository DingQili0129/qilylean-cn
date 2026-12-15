#!/usr/bin/env python3
# Intl plane image closure: all refs -> 国际站飞机模型.png?v=20261215-plane3, full scan incl briefs.
import re, urllib.parse
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
NEW = '国际站飞机模型.png'; VER = '20261215-plane3'
OLD = ['8d9c6c6170ce0232856763f2dc8aedaa.png', '飞机模型中国站.png', '飞机模型国际站.png',
       '20261215155501_13.png', '中国站飞机模型.png']
EXT = {'.html', '.css', '.js', '.json', '.xml', '.md', '.txt', '.svg'}
def main():
    assert (ROOT / NEW).exists(), 'new intl plane image missing'
    variants = []
    for o in OLD:
        variants += [o, urllib.parse.quote(o)]
    new_enc = urllib.parse.quote(NEW)
    st = Counter(); changed = []; by_top = Counter()
    for p in ROOT.rglob('*'):
        if '.github' in p.parts or p.suffix.lower() not in EXT or not p.is_file(): continue
        s = p.read_text(encoding='utf-8', errors='replace'); orig = s
        for v in variants:
            n = s.count(v)
            if n:
                st['old_refs'] += n; s = s.replace(v, new_enc)
        # normalize existing version, then add version where missing
        s = re.sub(re.escape(new_enc) + r'\?v=[\w.-]+', new_enc + '?v=' + VER, s)
        s = re.sub(re.escape(NEW) + r'\?v=[\w.-]+', NEW + '?v=' + VER, s)
        s, n1 = re.subn(re.escape(new_enc) + r'(?!\?v=)', new_enc + '?v=' + VER, s)
        s, n2 = re.subn(re.escape(NEW) + r'(?!\?v=)', NEW + '?v=' + VER, s)
        st['version_added'] += n1 + n2
        if s != orig:
            p.write_text(s, encoding='utf-8'); st['files'] += 1
            rel = p.relative_to(ROOT).as_posix(); changed.append(rel)
            by_top[rel.split('/')[0]] += 1
    deleted = []
    for o in OLD:
        f = ROOT / o
        if f.exists():
            f.unlink(); deleted.append(o)
    remaining = total_new = brief_refs = unversioned = 0
    for p in ROOT.rglob('*'):
        if '.github' in p.parts or p.suffix.lower() not in EXT or not p.is_file(): continue
        t = p.read_text(encoding='utf-8', errors='replace')
        remaining += sum(t.count(v) for v in variants)
        c = t.count(new_enc) + t.count(NEW)
        total_new += c
        if p.relative_to(ROOT).parts[0] == 'briefs': brief_refs += c
        unversioned += len(re.findall(re.escape(new_enc) + r'(?!\?v=' + VER + r')', t))
        unversioned += len(re.findall(re.escape(NEW) + r'(?!\?v=' + VER + r')', t))
    rep = ('# 国际站飞机图闭环报告（2026-12-15）\n\n- 新图：/%s?v=%s（含联系方式，二维码下qilylean.com）\n'
           '- 全站扫描：新图引用共%d处（简报内%d处），未带新版本号残留%d处\n'
           '- 本轮替换旧引用：%d处；补加版本号：%d处；改动文件：%d（按目录%s）\n'
           '- 删除仓库旧飞机图：%s；残留旧引用：%d\n- 改动文件：%s\n'
           % (NEW, VER, total_new, brief_refs, unversioned, st['old_refs'],
              st['version_added'], st['files'], dict(by_top), deleted, remaining, changed))
    (ROOT / '.github' / 'plane-image-com-report.md').write_text(rep, encoding='utf-8')
    print(rep)
if __name__ == '__main__':
    main()
