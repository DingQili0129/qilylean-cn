#!/usr/bin/env python3
"""CN compliance wording (Hunter 2026-12-17): content never deleted,
categorize/integrate entries, optimize wording. Personal archive +
future entrepreneurship window; compliance first, visualization first."""
import pathlib, sys, re
ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.')
REPL = [
 ('中国站飞机模型.png','QilyLean-cn-Cinematic.png'),
 ('目视化项目设计与交付','目视化设计'),
 ('APP软件开发','目视化设计'),
 ('APP定制开发','目视化设计'),
 ('官网建设','数字产品开发'),
 ('国际站飞机模型.png','QilyLean-com-Cinematic.png'),

 ('数智化、证据、知识资产与区域服务','数智化、证据与知识资产'),
 ('知识资产与区域服务','知识资产'),
 ('区域服务','专业内容'),
 ('专家／供应商协同', '专业资源协同'),
 ('证据与交易边界', '证据与核验边界'),
 ('交易边界', '核验边界'),
 ('先看交付逻辑', '先看项目逻辑'),
 ('可核验的合作基础', '可核验的信誉基础'),
 ('资源协同', '行业资源导航'),
 ('定义目标、范围、WBS、风险', '定义目标、范围、WBS（工作分解结构）、风险'),
 ('How much</strong> 资源/成本。', 'How much</strong> 资源/成本/效益与回本周期。'),
 ('How much 资源/成本。', 'How much 资源/成本/效益与回本周期。'),
]
n = 0
for p in ROOT.rglob('*.html'):
    if '.git' in p.parts or 'QL-CN-' in str(p):
        continue
    try:
        t = p.read_text(encoding='utf-8')
    except (UnicodeDecodeError, OSError):
        continue
    orig = t
    for a, b in REPL:
        t = t.replace(a, b)
    if t != orig:
        p.write_text(t, encoding='utf-8'); n += 1
print('compliance wording files:', n)
# Homepage: hero tags drop 交付, add positioning line after hero lead if absent
home = ROOT / 'index.html'
if home.exists():
    t = home.read_text(encoding='utf-8')
    t = t.replace('精益改善项目交付', '精益改善项目').replace('目视化设计与交付', '目视化设计')
    if '个人专业档案与知识分享' not in t:
        t = t.replace('</h1>', '</h1><p class="qily-positioning">20年制造工程与精益改善实践档案：可核验的项目、方法与知识。本站为个人专业档案与知识分享，不提供商业撮合，不收取任何费用。</p>', 1)
    home.write_text(t, encoding='utf-8')
    print('homepage positioning + hero tags done')

# Visualization best (Hunter 2026-12-17): enabler cards padding +
# hero button gap equals image grid gap.
STYLE = """<style id="qily-visual-best-20261217v10">
#qily-digital-enablers .qily-ia-grid{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:18px!important}
#qily-digital-enablers .qily-ia-card{box-sizing:border-box!important;padding:30px 28px!important;margin:0!important;overflow:visible!important;height:100%!important}
#qily-digital-enablers .qily-ia-card small{display:block!important;margin:0 0 14px!important}
#qily-digital-enablers .qily-ia-card h3{margin:0 0 14px!important}
#qily-digital-enablers .qily-ia-result{margin-top:20px!important}
html body .top20 .top20-in h2{color:#ffffff!important;-webkit-text-fill-color:#ffffff!important}.top20 p{color:rgba(255,255,255,.9)!important}.top20-in>div:first-child{color:#ffe39b!important}
.chat .messages>*:first-child{background:linear-gradient(135deg,#fff7e0,#ffeec2)!important;border:1px solid #caa15f!important;border-left:6px solid #caa15f!important;border-radius:16px!important;padding:22px 26px!important;box-shadow:0 10px 28px rgba(202,161,95,.25)!important;color:#173f3a!important}
.chat .composer textarea,.chat textarea{background:#fffdf4!important;border:2px solid #caa15f!important;border-radius:16px!important;box-shadow:inset 0 2px 8px rgba(202,161,95,.18),0 6px 18px rgba(7,60,71,.08)!important;padding:16px 18px!important}
.chat .composer textarea:focus,.chat textarea:focus{outline:3px solid rgba(255,227,155,.9)!important;border-color:#b88b45!important}
.aud-band{padding-bottom:56px!important}
html body .aud-btn.aud-btn{background:#ffffff!important;background-image:none!important;color:#073c47!important;border:1px solid #caa15f!important}
html body .aud-btn.aud-btn:hover,html body .aud-btn.aud-btn:active{background:#ffe39b!important;color:#073c47!important;border-color:#caa15f!important}
@media(max-width:900px){#qily-digital-enablers .qily-ia-grid{grid-template-columns:1fr!important}}
@media(min-width:901px){html:root:root:root:root:root:root body[data-qily-site] main .qily-home-conversion-actions a.primary{top:228px!important}}
</style>"""
for rel in ['index.html', 'archive/profile/capabilities/index.html','archive/knowledge/terminology/index.html','archive/profile/ai/index.html']:
    f = ROOT / rel
    if f.exists():
        ft = f.read_text(encoding='utf-8')
        if 'qily-visual-best-20261217v10' not in ft and '</body>' in ft:
            f.write_text(ft.replace('</body>', STYLE + '</body>', 1), encoding='utf-8')
            print('visual-best style:', rel)


# Bottom dock QilyLean AI entry (Hunter 2026-12-17 screenshot)
AI_BTN = '<a class="qily-float-btn qily-ai-entry" href="/archive/profile/ai/" aria-label="QilyLean AI" title="QilyLean AI" style="color:#ffe39b!important;border:1px solid #caa15f!important;border-radius:8px!important;padding:6px 14px!important;font-weight:700!important;text-decoration:none!important">QilyLean AI</a>'
ai_n = 0
for pth in ROOT.rglob('*.html'):
    if '.git' in pth.parts or 'QL-CN-' in str(pth):
        continue
    try:
        ft = pth.read_text(encoding='utf-8')
    except (UnicodeDecodeError, OSError):
        continue
    if 'qily-ai-entry' not in ft and 'data-qily-footer-action="current"' in ft:
        i = ft.find('data-qily-footer-action="current"')
        j = ft.find('</button>', i)
        if j > 0:
            ft = ft[:j+9] + AI_BTN + ft[j+9:]
            pth.write_text(ft, encoding='utf-8'); ai_n += 1
print('ai dock entry files:', ai_n)


# APS into most-used (Hunter 2026-12-17): 20 -> 21
term_page = ROOT / 'archive/knowledge/terminology/index.html'
if term_page.exists():
    ft = term_page.read_text(encoding='utf-8')
    if '#term-aps' not in ft.split('按板块浏览')[0]:
        ft = ft.replace('<a href=#term-mes>MES</a>', '<a href=#term-mes>MES</a><a href=#term-aps>APS</a>')
        ft = ft.replace('最常用20项', '最常用21项').replace('先查这20项', '先查这21项')
        term_page.write_text(ft, encoding='utf-8')
        print('APS most-used 21 done')


# Delete duplicate core-tags row homepage (Hunter 2026-12-17), adapt spacing
import re as _re
home2 = ROOT / 'index.html'
if home2.exists():
    ft = home2.read_text(encoding='utf-8')
    ft2 = _re.sub(r'<section class=core-tags[^>]*>.*?</section>', '', ft, flags=_re.S)
    if ft2 != ft:
        home2.write_text(ft2, encoding='utf-8'); print('core-tags row deleted')


# How much unified site-wide (Hunter 2026-12-17)
import re as _re2
hm_n=0
for pth in ROOT.rglob('*.html'):
    if '.git' in pth.parts or 'QL-CN-' in str(pth): continue
    try: ft=pth.read_text(encoding='utf-8')
    except (UnicodeDecodeError,OSError): continue
    ft2=_re2.sub(r'How much(</strong>|</b>)?\s*资源/成本(?!/效益)', r'How much\1 资源/成本/效益与回本周期', ft)
    ft2=_re2.sub(r'How much(</strong>|</b>)?\s*多少钱', r'How much\1 资源/成本/效益与回本周期', ft2)
    if ft2!=ft: pth.write_text(ft2,encoding='utf-8'); hm_n+=1
print('how much unified files:',hm_n)

# aud-btn inline white (com override hunt 20261217)
for pth in ROOT.rglob('*.html'):
    if '.git' in pth.parts or 'QL-CN-' in str(pth): continue
    try: ft=pth.read_text(encoding='utf-8')
    except (UnicodeDecodeError,OSError): continue
    ft2=re.sub(r'class=aud-btn(?! style)', 'class=aud-btn style="background:#ffffff!important;background-image:none!important;color:#073c47!important;border:1px solid #caa15f!important"', ft)
    ft2=re.sub(r'class="aud-btn"(?! style)', 'class="aud-btn" style="background:#ffffff!important;background-image:none!important;color:#073c47!important;border:1px solid #caa15f!important"', ft2)
    if ft2!=ft: pth.write_text(ft2,encoding='utf-8')
try:
    import urllib.request
    for _fn in ['QilyLean-cn-Cinematic.png','QilyLean-com-Cinematic.png']:
        _dst=ROOT/_fn
        if not _dst.exists():
            urllib.request.urlretrieve('https://raw.githubusercontent.com/DingQili0129/qilylean-cn/main/'+_fn,_dst)
            print('airplane fetched',_fn)
except Exception as e:
    print('airplane fetch failed',e)
print('CN COMPLIANCE PATCH OK')
