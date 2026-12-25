import re,sys,os,json,pathlib,collections,urllib.request
def write(p,s):
 t=p.with_suffix(p.suffix+'.tmp1616');t.write_text(s);os.replace(t,p)
def patch(root):
 root=pathlib.Path(root)
 j=root/'assets/source-content/daily-knowledge-enhancement.js';s=j.read_text();orig=s
 if 'repeat(2,minmax(0,1fr))}' not in s:
  s=s.replace('.qily-knowledge-chain-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}','.qily-knowledge-chain-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}.qily-knowledge-chain-grid[data-count="2"],.qily-knowledge-chain-grid[data-count="4"]{grid-template-columns:repeat(2,minmax(0,1fr))}',1)
  s=s.replace('.qily-knowledge-chain-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;','.qily-knowledge-chain-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}.qily-knowledge-chain-grid[data-count="2"],.qily-knowledge-chain-grid[data-count="4"]{grid-template-columns:repeat(2,minmax(0,1fr))}.qily-knowledge-chain-grid{',1)
 if '@media(max-width:760px){.qily-knowledge-chain-grid,.qily' not in s:
  s=s.replace('@media(max-width:760px){.qily-knowledge-chain-grid{grid-template-columns:1fr}','@media(max-width:760px){.qily-knowledge-chain-grid,.qily-knowledge-chain-grid[data-count="2"],.qily-knowledge-chain-grid[data-count="4"]{grid-template-columns:1fr}')
 old='<div class="qily-knowledge-chain-grid">'
 if old in s:
  new='<div class="qily-knowledge-chain-grid" data-count="'+"'+links.length+'"+'">';s=s.replace(old,new)
 assert 'repeat(2,minmax(0,1fr))}' in s
 if s!=orig:
  write(j,s);print('CARDS_JS_PATCHED')
 else:
  print('CARDS_JS_ALREADY')
 p=root/'briefs/archive/2026-12-16/index.html'
 if p.exists() and p.stat().st_size>0:
  h=p.read_text();img=p.parent/'00.svg'
  if not img.exists():
   svg=urllib.request.urlopen('https://qilylean.cn/briefs/archive/2026-12-16/00.svg',timeout=60).read().decode()
   assert 'f7f3e8' in svg;write(img,svg)
  n=h.count('（AI 场景示意）');h=h.replace('（AI 场景示意）','').replace('00.webp','00.svg')
  write(p,h);print('51_AI_REMOVED',n,'HERO_SVG',h.count('00.svg'))
 else:
  print('51_BRIEF_NOT_ON_THIS_SITE_SKIP')
 n=0
 for q in root.rglob('*.html'):
  hh=q.read_text(errors='ignore')
  if 'daily-knowledge-enhancement.js' in hh and 'daily-knowledge-enhancement.js?v=20261216b' not in hh:
   hh=re.sub(r'daily-knowledge-enhancement\.js(\?v=[^"]*)?','daily-knowledge-enhancement.js?v=20261216b',hh);write(q,hh);n+=1
 print('JS_VER_BUMPED',n)
 pub=root/'assets/deploy-20261216.txt'
 if pub.exists():
  pub.unlink();print('PUBLIC_SCRIPT_REMOVED')
def scan(root):
 root=pathlib.Path(root);j=(root/'assets/source-content/daily-knowledge-enhancement.js').read_text()
 keys=re.findall(r'keys:\[([^\]]+)\]',j);termkeys=[re.findall(r"'([^']+)'",k) for k in keys]
 dist=collections.Counter();ex={}
 for p in root.rglob('*.html'):
  h=p.read_text(errors='ignore')
  if 'daily-knowledge-enhancement' not in h:continue
  text=re.sub(r'<script.*?</script>',' ',h,flags=re.S);text=re.sub(r'<[^>]+>',' ',text)
  terms=sum(1 for ks in termkeys if any(k in text for k in ks))
  m=re.search(r"data-related-briefings='([^']*)'",h);br=0
  if m:
   try:br=min(len([x for x in json.loads(m.group(1)) if x.get('u') and x.get('t')]),2)
   except Exception:br=0
  if terms==0 and br==0:continue
  total=min(terms,2)+br+2;dist[total]+=1;ex.setdefault(total,str(p.relative_to(root)))
 print('CARD_DIST',dict(sorted(dist.items())),'EXAMPLES',ex)
if __name__=='__main__':
 mode=sys.argv[1];root=sys.argv[2] if len(sys.argv)>2 else '.'
 if mode in ('scan','both'):scan(root)
 if mode in ('patch','both'):patch(root)
