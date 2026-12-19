#!/usr/bin/env python3
# Fix AI entry residue and filing confusion (v44).
# Repo source serves qilylean.com: keep China-site cross link, no CN filing.
# CN copy (cn_checklist_patch.py): replace that self-link with dual filing.
import pathlib,re,shutil,subprocess,sys
ROOT=pathlib.Path('.')
CN_SCRIPT=r'''#!/usr/bin/env python3
# CN copy only. Filing rule (v44): qilylean.com source keeps the
# China-site cross link and no filing numbers; the CN copy replaces
# that self-link with dual filing (ICP + PSB). Never show both.
# AI rule (v44): remove dock entry, route card and shield residue.
import pathlib,re,sys
ROOT=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '.')
ICP='湘ICP备2026041143号-1';PSB='湘公网安备43020002000443号'
FILING=f'<div class="cn-filing" style="text-align:center;padding:14px 10px;font-size:13px"><a href="https://beian.miit.gov.cn/" target="_blank" rel="noopener noreferrer">{ICP}</a><span style="margin:0 8px">|</span><a href="https://beian.mps.gov.cn/#/query/webSearch?code=43020002000443" target="_blank" rel="noopener noreferrer">{PSB}</a></div>'
AI_PATTERNS=[
 r'<style\b[^>]*id=["\']qily-ai-entry-shield[^"\']*["\'][^>]*>.*?</style>',
 r'<a\b[^>]*qily-ai-entry[^>]*>.*?</a>',
 r'<a\b[^>]*class=["\'][^"\']*qily-route-action[^"\']*["\'][^>]*>\s*<strong>QilyLean AI</strong>.*?</a>',
 r'<a\b[^>]*href=["\'](?:https?://(?:www\.)?qilylean\.(?:com|cn))?/archive/profile/ai/?(?:[?#][^"\']*)?["\'][^>]*>\s*(?:<[^>]+>\s*)?QilyLean AI\s*(?:</[^>]+>\s*)?.*?</a>',
]
def strip_ai(s):
    for pat in AI_PATTERNS:
        s=re.sub(pat,'',s,flags=re.I|re.S)
    return s
def apply_filing(s):
    s=re.sub(r'<div\b[^>]*class=["\'][^"\']*cn-filing[^"\']*["\'][^>]*>.*?</div>','',s,flags=re.I|re.S)
    s,n=re.subn(r'<a\b[^>]*href=["\']https?://(?:www\.)?qilylean\.cn/?["\'][^>]*>\s*中国站\s*</a>',FILING,s,flags=re.I|re.S)
    if n:
        return s
    if ICP in s and PSB in s:
        return s
    s,n=re.subn(r'(<[^>]*class=["\'][^"\']*footer-records[^"\']*["\'][^>]*>).*?(</(?:div|span|p)>)',lambda m:m.group(1)+FILING+m.group(2),s,count=1,flags=re.I|re.S)
    if n:
        return s
    if '</footer>' in s:
        return s.replace('</footer>',FILING+'</footer>',1)
    if '</body>' in s:
        return s.replace('</body>',FILING+'</body>',1)
    return s+FILING
ch=0
for p in ROOT.rglob('*.html'):
    if '.git' in p.parts: continue
    try: s=p.read_text(encoding='utf-8')
    except Exception: continue
    o=s
    s=s.replace('QilyLean-com-Cinematic.png','QilyLean-cn-Cinematic.png').replace('国际站飞机模型.png','QilyLean-cn-Cinematic.png').replace('中国站飞机模型.png','QilyLean-cn-Cinematic.png')
    s=strip_ai(s)
    s=re.sub(r'<style\b[^>]*id=["\']qily-dual-layout-fix-20261219["\'][^>]*>.*?</style>','',s,flags=re.I|re.S)
    s=apply_filing(s)
    if s!=o:
        p.write_text(s,encoding='utf-8');ch+=1
idx=(ROOT/'index.html').read_text(encoding='utf-8')
checks={'cn-video':'QilyLean-cn-Cinematic.png' in idx,'no-com-video':'QilyLean-com-Cinematic.png' not in idx,'no-ai-entry':'qily-ai-entry' not in idx,'no-ai-route':'<strong>QilyLean AI</strong>' not in idx,'dual-filing':ICP in idx and PSB in idx,'no-cn-self-link':'>中国站</a>' not in idx,'terminology-cards':'术语卡片' in idx and '进入术语' in idx}
print('changed',ch);print(checks)
if not all(checks.values()): raise SystemExit('CN CHECKLIST GATE FAIL')
print('CN CHECKLIST PATCH OK v44')
'''
REMOVE_SCRIPT=r'''#!/usr/bin/env python3
# Remove AI entry residue only; do not re-add a shield (v44).
import pathlib,re,sys
ROOT=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '.')
PATTERNS=[r'<style\b[^>]*id=["\']qily-ai-entry-shield[^"\']*["\'][^>]*>.*?</style>',r'<a\b[^>]*qily-ai-entry[^>]*>.*?</a>',r'<a\b[^>]*class=["\'][^"\']*qily-route-action[^"\']*["\'][^>]*>\s*<strong>QilyLean AI</strong>.*?</a>']
n=0
for p in ROOT.rglob('*.html'):
    if '.git' in p.parts or 'QL-CN-' in str(p): continue
    try: s=p.read_text(encoding='utf-8')
    except Exception: continue
    o=s
    for pat in PATTERNS: s=re.sub(pat,'',s,flags=re.I|re.S)
    if s!=o: p.write_text(s,encoding='utf-8');n+=1
print('AI entry residue removed files:',n)
'''
(ROOT/'scripts/cn_checklist_patch.py').write_text(CN_SCRIPT,encoding='utf-8')
(ROOT/'scripts/remove_qilylean_ai_entry.py').write_text(REMOVE_SCRIPT,encoding='utf-8')
subprocess.run([sys.executable,'scripts/remove_qilylean_ai_entry.py','.'],check=True)
f=ROOT/'scripts/patch_cn_compliance.py';s=f.read_text(encoding='utf-8')
repl=r'''# AI entry removed (v44): never re-add dock entry or route card.
ai_n=0
for pth in ROOT.rglob('*.html'):
    if '.git' in pth.parts or 'QL-CN-' in str(pth): continue
    try: ft=pth.read_text(encoding='utf-8')
    except (UnicodeDecodeError,OSError): continue
    ft2=re.sub(r'<a\b[^>]*qily-ai-entry[^>]*>.*?</a>','',ft,flags=re.I|re.S)
    ft2=re.sub(r'<a\b[^>]*class=["\'][^"\']*qily-route-action[^"\']*["\'][^>]*>\s*<strong>QilyLean AI</strong>.*?</a>','',ft2,flags=re.I|re.S)
    if ft2!=ft: pth.write_text(ft2,encoding='utf-8');ai_n+=1
print('ai entry residue removed files:',ai_n)'''
s2,n=re.subn(r"# Bottom dock QilyLean AI entry.*?print\('ai dock entry files:', ai_n\)",lambda m:repl,s,flags=re.S)
print('compliance AI block replaced:',n)
if 'AI_BTN' in s2: raise SystemExit('AI_BTN still present')
f.write_text(s2,encoding='utf-8')
idx=(ROOT/'index.html').read_text(encoding='utf-8')
gate={'index-no-ai-dock':'qily-ai-entry' not in idx,'index-no-ai-route':'<strong>QilyLean AI</strong>' not in idx,'com-keeps-china-link':'>中国站</a>' in idx,'com-no-filing':'湘ICP备' not in idx and '湘公网安备' not in idx}
print(gate)
if not all(gate.values()): raise SystemExit('REPO GATE FAIL')
tmp=pathlib.Path('/tmp/cn44');shutil.rmtree(tmp,ignore_errors=True)
for rel in ['index.html','briefs/archive/2023-07-30/index.html','archive/profile/capabilities/index.html']:
    src=ROOT/rel
    if src.exists():
        dst=tmp/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy(src,dst)
subprocess.run([sys.executable,'scripts/cn_checklist_patch.py',str(tmp)],check=True)
for p in tmp.rglob('*.html'):
    t=p.read_text(encoding='utf-8')
    assert '湘ICP备2026041143号-1' in t and '湘公网安备43020002000443号' in t,p
    assert '>中国站</a>' not in t,p
    assert 'qily-ai-entry' not in t and '<strong>QilyLean AI</strong>' not in t,p
print('CN SIMULATION GATE OK v44')
