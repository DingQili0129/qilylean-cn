# -*- coding: utf-8 -*-
# 1208 lecture clone to intl site + lecture card bottom align 2026-12-21
import re, urllib.request, pathlib
CN='https://qilylean.cn/briefs/archive/2026-12-08/'
req=urllib.request.Request(CN,headers={'User-Agent':'Mozilla/5.0 QilyLeanClone'})
cn=urllib.request.urlopen(req,timeout=60).read().decode('utf-8','ignore')
assert '四十段' in cn and 'NPI' in cn, 'cn source missing 40-seg lecture'
def section_span(html,sid):
 m=re.search(r'<section[^>]*id="'+sid+r'"[^>]*>',html)
 assert m,'section not found '+sid
 depth=0
 for t in re.finditer(r'</?section\b[^>]*>',html[m.start():]):
  depth+=-1 if t.group(0).startswith('</') else 1
  if depth==0:
   return m.start(),m.start()+t.end()
 raise AssertionError('unclosed '+sid)
def chapters_span(html):
 m=re.search(r'qilyLecChapters\s*=\s*\[',html)
 assert m,'chapters not found'
 i=m.end()-1;depth=0;q=None;esc=False
 while i<len(html):
  c=html[i]
  if q:
   if esc: esc=False
   elif c=='\\': esc=True
   elif c==q: q=None
  elif c in "'\"`": q=c
  elif c=='[': depth+=1
  elif c==']':
   depth-=1
   if depth==0:
    return m.start(),i+1
  i+=1
 raise AssertionError('unclosed chapters')
def adapt(s):
 return s.replace('qilylean.cn','qilylean.com')
changed=[]
def save(path,old,new):
 if new!=old:
  pathlib.Path(path).write_text(new,encoding='utf-8')
  changed.append(path)
p='briefs/archive/2026-12-08/index.html'
old=pathlib.Path(p).read_text(encoding='utf-8');new=old
a,b=section_span(cn,'qily-lecture');cn_sec=adapt(cn[a:b])
a,b=section_span(new,'qily-lecture');new=new[:a]+cn_sec+new[b:]
a,b=chapters_span(cn);cn_ch=adapt(cn[a:b])
a,b=chapters_span(new);new=new[:a]+cn_ch+new[b:]
new=new.replace('三十九段','四十段').replace('39 段','40 段').replace('39段','40段')
new=new.replace('约 30 分钟','约 31 分钟').replace('约30分钟','约31分钟')
assert '四十段' in new and 'NPI' in new
save(p,old,new)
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
sec=re.sub(r'<article[^>]*class="[^"]*module-card[^"]*"[^>]*>.*?</article>',fix_card,sec,flags=re.S)
new=new[:a]+sec+new[b:]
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
