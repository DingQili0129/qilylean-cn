# -*- coding: utf-8 -*-
# 1208 lecture clone to intl site + lecture card bottom align v2 2026-12-21
import re, urllib.request, pathlib
def fetch(url):
 req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 QilyLeanClone'})
 return urllib.request.urlopen(req,timeout=120).read()
cn=fetch('https://qilylean.cn/briefs/archive/2026-12-08/').decode('utf-8','ignore')
assert '四十段' in cn and 'NPI' in cn,'cn source missing 40-seg lecture'
def section_span(html,sid):
 m=re.search(r'<section[^>]*id="'+sid+r'"[^>]*>',html)
 assert m,'section not found '+sid
 depth=0
 for t in re.finditer(r'</?section\b[^>]*>',html[m.start():]):
  depth+=-1 if t.group(0).startswith('</') else 1
  if depth==0:
   return m.start(),m.start()+t.end()
 raise AssertionError('unclosed '+sid)
changed=[]
def save(path,old,new):
 if new!=old:
  pathlib.Path(path).write_text(new,encoding='utf-8')
  changed.append(path)
p='briefs/archive/2026-12-08/index.html'
old=pathlib.Path(p).read_text(encoding='utf-8');new=old
a,b=section_span(cn,'qily-lecture')
cn_sec=cn[a:b].replace('qilylean.cn','qilylean.com')
print('cn lecture section chars',len(cn_sec))
a,b=section_span(new,'qily-lecture')
print('old lecture section chars',b-a)
new=new[:a]+cn_sec+new[b:]
new=new.replace('三十九段','四十段').replace('39 段','40 段').replace('39段','40段')
new=new.replace('约 30 分钟','约 31 分钟').replace('约30分钟','约31分钟')
assert '四十段' in new and 'NPI' in new
save(p,old,new)
srcs=sorted(set(re.findall(r'src\s*:\s*["\'](/assets/[^"\']+)["\']',cn_sec)))
print('audio srcs',len(srcs))
for src in srcs:
 rel=src.split('?')[0].lstrip('/')
 data=fetch('https://qilylean.cn'+src)
 fp=pathlib.Path(rel)
 if not fp.exists() or fp.read_bytes()!=data:
  fp.parent.mkdir(parents=True,exist_ok=True)
  fp.write_bytes(data)
  changed.append(rel)
  print('audio updated',rel,len(data))
for p in ['briefs/index.html','archive/profile/capabilities/index.html','archive/index.html','knowledge/index.html','index.html']:
 fp=pathlib.Path(p)
 if not fp.exists():
  continue
 old=fp.read_text(encoding='utf-8');lines=[]
 for ln in old.split('\n'):
  if '2026-12-08' in ln or '企业经营管理' in ln or '三十九' in ln:
   ln=ln.replace('三十九段','四十段').replace('39 段','40 段').replace('39段','40段')
   ln=ln.replace('约 30 分钟','约 31 分钟').replace('约30分钟','约31分钟')
  lines.append(ln)
 save(p,old,'\n'.join(lines))
p='archive/profile/capabilities/index.html'
old=pathlib.Path(p).read_text(encoding='utf-8');new=old
a,b=section_span(new,'lecture-directory')
sec=new[a:b]
def fix_card(m):
 card=m.group(0)
 if 'evidence-meta' not in card:
  def add_meta(mm):
   tag,attrs,txt=mm.group(1),mm.group(2),mm.group(3)
   if '语音讲课' not in txt:
    return mm.group(0)
   if 'class="' in attrs:
    attrs=attrs.replace('class="','class="evidence-meta ',1)
   else:
    attrs=attrs+' class="evidence-meta"'
   return '<'+tag+attrs+'>'+txt+'</'+tag+'>'
  card=re.sub(r'<(p|div)([^>]*)>([^<]*语音讲课[^<]*)</\1>',add_meta,card,count=1)
 if 'module-actions' not in card:
  links=list(re.finditer(r'<a\b[^>]*>.*?</a>',card,re.S))
  if links:
   lm=links[-1]
   card=card[:lm.start()]+'<div class="module-actions">'+lm.group(0)+'</div>'+card[lm.end():]
 return card
sec2=re.sub(r'<article[^>]*class="[^"]*module-card[^"]*"[^>]*>.*?</article>',fix_card,sec,flags=re.S)
print('cards normalized changed',sec2!=sec)
new=new[:a]+sec2+new[b:]
MARK='QILY-LECTURE-CARD-BOTTOM-20261221'
if MARK not in new:
 css=('<style>/*'+MARK+'*/'
  '#lecture-directory .module-card{display:flex;flex-direction:column;height:100%}'
  '#lecture-directory .module-card .evidence-meta{margin-top:auto}'
  '#lecture-directory .module-card .module-actions{margin-top:0}'
  '#lecture-directory .module-card:not(:has(.evidence-meta)) .module-actions{margin-top:auto}'
  '</style>')
 assert '</head>' in new
 new=new.replace('</head>',css+'</head>',1)
save(p,old,new)
print('changed:',changed)
