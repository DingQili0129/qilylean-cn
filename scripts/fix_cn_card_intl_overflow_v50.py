#!/usr/bin/env python3
# v50 中国站删国际站溢出整改：中国站官方网址卡片标签删去国际站部分，只留 qilylean.cn，并加溢出防护。
import pathlib, re
ROOT = pathlib.Path('.')
LONG_RE = re.compile(r'qilylean\.cn\s*[（(]中国站[）)]\s*/\s*qilylean\.com\s*[（(]国际站[）)]\s*')
CSS = ('<style id="qily-v50-contact-guard">'
 '.qily-unified-qr-grid>*{min-width:0!important}'
 '.qily-unified-qr-card{overflow:hidden!important;box-sizing:border-box!important}'
 '.qily-unified-qr-card a,.qily-unified-qr-card span{max-width:100%!important;box-sizing:border-box!important;white-space:normal!important;overflow-wrap:anywhere!important}'
 '</style>')
changed = []
for p in sorted(ROOT.rglob('*.html')):
 if '.git' in p.parts:
  continue
 s = p.read_text(errors='ignore')
 t = LONG_RE.sub('qilylean.cn', s)
 t = t.replace('>qilylean.cn / qilylean.com</a>', '>qilylean.cn</a>')
 if 'qily-unified-qr-card' in t and 'qily-v50-contact-guard' not in t and '</head>' in t:
  t = t.replace('</head>', CSS + '</head>', 1)
 if t != s:
  p.write_text(t)
  changed.append(p.relative_to(ROOT).as_posix())
cp = ROOT / 'scripts/cn_checklist_patch.py'
s = cp.read_text(errors='ignore')
line1 = 's = re.sub(r"qilylean\\.cn\\s*[（(]中国站[）)]\\s*/\\s*qilylean\\.com\\s*[（(]国际站[）)]\\s*", "qilylean.cn", s)  # v50 delete intl part'
line2 = 's = s.replace(">qilylean.cn / qilylean.com</a>", ">qilylean.cn</a>")'
def repl(m):
 ind = m.group(1)
 return ind + line1 + chr(10) + ind + line2
t, n = re.subn(r'^([ ]*)s = s\.replace\("qilylean\.cn[^"\n]*国际站[^"\n]*", "qilylean\.cn / qilylean\.com"\)', repl, s, flags=re.M)
print('cn patch label rule replaced:', n)
anchor = "errors.append('v47 contact card long label remains')"
if anchor in t and 'v50 contact card intl label remains' not in t:
 lines = t.split(chr(10))
 idx = [i for i, ln in enumerate(lines) if anchor in ln][0]
 ln = lines[idx]
 ind = ln[:len(ln) - len(ln.lstrip())]
 prev = lines[idx - 1]
 base = prev[:len(prev) - len(prev.lstrip())]
 print('gate indents:', repr(ind), repr(base), repr(prev[:60]))
 gate = (anchor + chr(10) + base + "about = read(ROOT / 'about/index.html')"
  + chr(10) + base + "if re.search(r'qilylean\\.cn\\s*[（(]中国站[）)]\\s*/\\s*qilylean\\.com', about):"
  + chr(10) + ind + "errors.append('v50 contact card intl label remains on about')"
  + chr(10) + base + "if '>qilylean.cn / qilylean.com</a>' in about:"
  + chr(10) + ind + "errors.append('v50 contact card dual label remains on about')")
 t = t.replace(anchor, gate)
if t != s:
 cp.write_text(t)
 changed.append('scripts/cn_checklist_patch.py')
print('v50 changed:', changed)
about = (ROOT / 'about/index.html').read_text(errors='ignore')
assert '>qilylean.cn</a>' in about, 'cn card pill not shortened'
assert not LONG_RE.search(about), 'long label remains in about'
assert '>qilylean.cn / qilylean.com</a>' not in about, 'dual label remains in about'
print('v50 verify ok: cn card pill = qilylean.cn')
