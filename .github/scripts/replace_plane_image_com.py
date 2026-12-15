#!/usr/bin/env python3
# Intl site: replace all old plane-image references with new com image (with contact info).
import re, urllib.parse
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
NEW = '8d9c6c6170ce0232856763f2dc8aedaa.png'
OLD = ['飞机模型中国站.png', '飞机模型国际站.png']
EXT = {'.html', '.css', '.js', '.json', '.xml', '.md', '.txt'}
def main():
    assert (ROOT / NEW).exists(), 'new com image missing'
    variants = []
    for o in OLD:
        variants += [o, urllib.parse.quote(o)]
    st = Counter(); changed = []
    for p in ROOT.rglob('*'):
        if '.github' in p.parts or p.suffix.lower() not in EXT or not p.is_file(): continue
        s = p.read_text(encoding='utf-8', errors='replace'); orig = s
        for v in variants:
            n = s.count(v)
            if n:
                st['refs'] += n; s = s.replace(v, NEW)
        # normalize cache-bust on new image references
        s = re.sub(re.escape(NEW) + r'\?v=[\w.-]+', NEW + '?v=20261215-plane', s)
        if s != orig:
            p.write_text(s, encoding='utf-8'); st['files'] += 1
            changed.append(p.relative_to(ROOT).as_posix())
    remaining = 0
    for p in ROOT.rglob('*'):
        if '.github' in p.parts or p.suffix.lower() not in EXT or not p.is_file(): continue
        t = p.read_text(encoding='utf-8', errors='replace')
        remaining += sum(t.count(v) for v in variants)
    rep = ('# 国际站飞机图换新版报告（2026-12-15）\n\n- 新图：/%s（含联系方式，com图）\n'
           '- 替换旧引用：%d处，涉及文件：%d\n- 残留旧引用：%d\n- 改动文件：%s\n'
           % (NEW, st['refs'], st['files'], remaining, changed))
    (ROOT / '.github' / 'plane-image-com-report.md').write_text(rep, encoding='utf-8')
    print(rep)
if __name__ == '__main__':
    main()
