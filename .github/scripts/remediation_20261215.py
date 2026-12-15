import os, re, hashlib, base64, subprocess, io
OUT='.github/remediation-20261215-audit4.md'
L=[]
def log(s=''):
    L.append(str(s))
p='briefs/archive/2026-12-08/index.html'
t=open(p,encoding='utf-8').read()
blocks=re.findall(r'<script[^>]*>(.*?)</script>',t,re.S)
b=max(blocks,key=len)
def func(name):
    i=b.find('function '+name)
    if i<0:
        log(name+' NOT FOUND'); return
    j=b.find('{',i); d=0; k=j
    while k<len(b):
        if b[k]=='{': d+=1
        elif b[k]=='}':
            d-=1
            if d==0: break
        k+=1
    log('### '+name)
    log('```js')
    log(b[i:k+1][:5000])
    log('```')
log('# audit4')
for n in ['splitSentences','subIndexFor','updateSubtitle','jumpToCard','followLabel','scrollToArticle','followChapter','lecHighlightArticleSentence','lecClearArticleHighlight','lecBuildArticleSentences']:
    func(n)
log('## CHAPTERS head')
i=b.find('CHAPTERS')
log(b[max(0,i-200):i+2500])
log('## cum build contexts')
for m in list(re.finditer(r'\.cum|cum\s*[:=]',b))[:10]:
    log(b[max(0,m.start()-600):m.start()+600].replace('\n',' '))
    log('---')
log('## follow button handler')
for m in re.finditer('qilyLecFollow',b):
    log(b[max(0,m.start()-400):m.start()+900].replace('\n',' '))
    log('---')
log('## sub click handler')
for m in re.finditer('qilyLecSub',b):
    log(b[max(0,m.start()-400):m.start()+900].replace('\n',' '))
    log('---')
log('## audio srcs in page')
srcs=re.findall(r'[^"\' ]*\.mp3\.b64[^"\' ]*',t)
log('count %d'%len(srcs))
for s in srcs:
    log('- '+s)
from mutagen.mp3 import MP3
def dur_b64(data):
    return MP3(io.BytesIO(base64.b64decode(data))).info.length
log('## existing durations')
tot=0
for s in srcs:
    path=s.split('?')[0].lstrip('/')
    if os.path.exists(path):
        d=dur_b64(open(path,'rb').read()); tot+=d
        log('- %s %.2f'%(s,d))
    else:
        log('- %s MISSING %s'%(s,path))
log('total %.2f sec %.2f min'%(tot,tot/60))
log('## relay')
expected={'full07':'10485781428b1b83015e997d42616cb26f67089ce83cada937c50949d866da8b','full07b':'a8eece1e5638575cb5255e6aa6cf55afd3afd5aeb8401c0cf009a9ac73b90ae9','full08':'b72cdd655d14bc8e836402cd04cf5c422ef82411d9d59a8240c89965f9cdac6b','full21':'3b1ad7c65cf5e61f4f3d2a5414f7aed00fd3b8fbeaec09065acea124059d6a4e'}
ls=subprocess.check_output(['git','ls-tree','--name-only','origin/deploy-relay-20261211','relay-20261215/'],text=True).splitlines()
for name,exp in expected.items():
    parts=sorted([x for x in ls if re.match(r'.*/'+name+r'\.part\d+$',x)])
    data=b''.join(subprocess.check_output(['git','show','origin/deploy-relay-20261211:'+x]) for x in parts)
    sha_b64=hashlib.sha256(data).hexdigest()
    raw=base64.b64decode(data)
    sha_mp3=hashlib.sha256(raw).hexdigest()
    log('- %s parts=%d b64len=%d sha_b64=%s sha_mp3=%s exp=%s match_b64=%s match_mp3=%s dur=%.2f head=%r'%(name,len(parts),len(data),sha_b64,sha_mp3,exp,sha_b64==exp,sha_mp3==exp,MP3(io.BytesIO(raw)).info.length,data[:60]))
log('## intro total contexts')
for m in re.finditer(r'约\s*\d+\s*分钟|全文[^<]{0,40}分钟',t):
    log(t[max(0,m.start()-200):m.start()+200])
open(OUT,'w',encoding='utf-8').write('\n'.join(L)+'\n')
print('done',len(L))
