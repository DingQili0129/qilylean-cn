# -*- coding: utf-8 -*-
# 1208 lecture CHAPTERS clone v3 2026-12-21
import re, urllib.request, pathlib
def fetch(url):
 req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 QilyLeanClone'})
 return urllib.request.urlopen(req,timeout=120).read()
cn=fetch('https://qilylean.cn/briefs/archive/2026-12-08/').decode('utf-8','ignore')
assert '四十段' in cn and 'NPI' in cn
def array_span(html,name):
 m=re.search(r'var '+name+r'\s*=\s*\[',html)
 assert m,name+' not found'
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
 raise AssertionError('unclosed '+name)
p='briefs/archive/2026-12-08/index.html'
old=pathlib.Path(p).read_text(encoding='utf-8');new=old
for name in ['CHAPTERS','CHAPTER_ANCHORS']:
 a,b=array_span(cn,name);seg=cn[a:b].replace('qilylean.cn','qilylean.com')
 print(name,'cn chars',len(seg),'srcs',seg.count('src:'))
 a,b=array_span(new,name);new=new[:a]+seg+new[b:]
new=new.replace('三十九段','四十段').replace('39 段','40 段').replace('39段','40段')
new=new.replace('约 30 分钟','约 31 分钟').replace('约30分钟','约31分钟')
assert new.count('src:')>=40
pathlib.Path(p).write_text(new,encoding='utf-8')
srcs=sorted(set(re.findall(r'src\s*:\s*["\'](/assets/[^"\']+)["\']',new)))
print('audio srcs',len(srcs))
for src in srcs:
 rel=src.split('?')[0].lstrip('/')
 data=fetch('https://qilylean.cn'+src)
 fp=pathlib.Path(rel)
 if not fp.exists() or fp.read_bytes()!=data:
  fp.parent.mkdir(parents=True,exist_ok=True);fp.write_bytes(data)
  print('audio updated',rel,len(data))
print('done')
