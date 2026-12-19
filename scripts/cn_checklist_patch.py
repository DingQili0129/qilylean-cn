#!/usr/bin/env python3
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
checks={'no-com-video':'QilyLean-com-Cinematic.png' not in idx,'no-ai-entry':'qily-ai-entry' not in idx,'no-ai-route':'<strong>QilyLean AI</strong>' not in idx,'dual-filing':ICP in idx and PSB in idx,'no-cn-self-link':'>中国站</a>' not in idx}
print('changed',ch);print(checks)
if not all(checks.values()): raise SystemExit('CN CHECKLIST GATE FAIL')
print('CN CHECKLIST PATCH OK v44')
