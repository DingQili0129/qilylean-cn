import json,re
from pathlib import Path
root=Path('.')
css=(root/'site-content-axis-v1.css').read_text(encoding='utf-8')
m=re.search(r'/\* home-dual-layout-20261219:start \*/.*?/\* home-dual-layout-20261219:end \*/',css,re.S)
if not m: raise SystemExit('home-dual-layout css marker missing')
style='<style id="home-dual-layout-20261219">'+m.group(0)+'</style>'
pats=[(r'206(?=\s*项)','239'),(r'206(?=\s*份单点)','239'),(r'(data-trust-stat="terminology"[^>]*>)206',r'\g<1>239'),(r'(data-site-count="terminology"[^>]*>[^<]*?)206',r'\g<1>239')]
changed=0
for p in list(root.rglob('*.html'))+list(root.rglob('*.json')):
    if '.git' in p.parts: continue
    t=p.read_text(encoding='utf-8',errors='ignore'); o=t
    for a,b in pats: t=re.sub(a,b,t)
    if p==root/'index.html':
        t=re.sub(r'(<div class="qily-home-collaboration__roles") style="[^"]*"',r'\1',t)
        if '查看行业资源导航' not in t: t=t.replace('通过书面边界管理。</p>','通过书面边界管理。</p><a href="/resources/" style="display:flex;align-items:center;justify-content:center;width:100%;min-height:50px;margin-top:auto;padding:12px 18px;box-sizing:border-box;background:#174f5f;color:#fff;border-radius:8px;text-decoration:none;font-weight:700">查看行业资源导航 →</a>',1)
        t=re.sub(r'<style id="home-dual-layout-20261219">.*?</style>','',t,flags=re.S)
        t=t.replace('</head>',style+'</head>',1) if '</head>' in t else style+t
    if t!=o: p.write_text(t,encoding='utf-8'); changed+=1
sd=root/'qilylean/site-data.json'
if sd.exists():
    d=json.loads(sd.read_text(encoding='utf-8')); d['version']='2026-12-19'; d.setdefault('terminology',{})['count']=239
    sd.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
[p.write_text(p.read_text(encoding='utf-8',errors='ignore').replace("'共收录 '+cards.length+' 项术语'","'共收录 239 项术语'"),encoding='utf-8') for p in root.rglob('public-terminology-interactions.js')]
print('home_dual_layout ok changed',changed)
