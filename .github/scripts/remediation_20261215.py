import os, re, hashlib, base64, subprocess, io
OUT='.github/remediation-20261215-audit3.md'
L=[]
def log(s=''):
    L.append(str(s))
p='briefs/archive/2026-12-08/index.html'
t=open(p,encoding='utf-8').read()
blocks=re.findall(r'<script[^>]*>(.*?)</script>',t,re.S)
log('# audit3')
for bi,b in enumerate(blocks):
    log('block %d len %d follow=%s'%(bi,len(b),'跟随原文' in b))
    if 'qilyLec' in b:
        log('functions: '+', '.join(re.findall(r'function\s+([A-Za-z0-9_$]+)',b)))
        log('vars: '+', '.join(re.findall(r'(?:var|let|const)\s+([A-Za-z0-9_$]+)',b)[:80]))
        for k in ['qilyLecFollow','qilyLecSub','followOn','scrollTo','sentences','splitSent','currentSentence','highlight']:
            for m in list(re.finditer(re.escape(k),b))[:12]:
                s=b[max(0,m.start()-350):m.start()+650].replace('\n',' ')
                log('- %s :: %s'%(k,s))
log('## segments parsed')
segs=re.findall(r'\{step:"([^"]+)",title:"([^"]*)",src:"([^"]+)",text:"([^"]*)"',t)
log('count %d'%len(segs))
try:
    from mutagen.mp3 import MP3
except Exception as e:
    MP3=None
    log('mutagen err %s'%e)
total=0
for step,title,src,text in segs:
    path=src.split('?')[0].lstrip('/')
    dur=None
    if os.path.exists(path) and MP3:
        try:
            raw=base64.b64decode(open(path).read())
            dur=MP3(io.BytesIO(raw)).info.length
            total+=dur
        except Exception as e:
            dur='err %s'%e
    log('- %s %s %s dur=%s textlen=%d'%(step,title,src,dur,len(text)))
    if any(x in src for x in ['full07','full08','full21']):
        log('  TEXT: '+text)
log('total dur sec %.1f min %.2f'%(total,total/60))
log('## relay check')
expected={'full07':'10485781428b1b83015e997d42616cb26f67089ce83cada937c50949d866da8b','full07b':'a8eece1e5638575cb5255e6aa6cf55afd3afd5aeb8401c0cf009a9ac73b90ae9','full08':'b72cdd655d14bc8e836402cd04cf5c422ef82411d9d59a8240c89965f9cdac6b','full21':'3b1ad7c65cf5e61f4f3d2a5414f7aed00fd3b8fbeaec09065acea124059d6a4e'}
ls=subprocess.check_output(['git','ls-tree','--name-only','origin/deploy-relay-20261211','relay-20261215/'],text=True)
log(ls)
for name,exp in expected.items():
    parts=sorted([x for x in ls.splitlines() if os.path.basename(x).startswith(name+'.mp3.b64.part')])
    data=b''
    for part in parts:
        data+=subprocess.check_output(['git','show','origin/deploy-relay-20261211:'+part])
    sha_b64=hashlib.sha256(data).hexdigest()
    try:
        raw=base64.b64decode(data)
        sha_mp3=hashlib.sha256(raw).hexdigest()
        dur=MP3(io.BytesIO(raw)).info.length if MP3 else None
    except Exception as e:
        sha_mp3='err %s'%e; dur=None; raw=b''
    log('- %s parts=%s b64len=%d sha_b64=%s sha_mp3=%s expected=%s match_b64=%s match_mp3=%s dur=%s'%(name,parts,len(data),sha_b64,sha_mp3,exp,sha_b64==exp,sha_mp3==exp,dur))
log('## chapter label code')
for bi,b in enumerate(blocks):
    if 'qilyLecChapters' in b:
        for m in list(re.finditer('qilyLecChapters',b))[:6]:
            log(b[max(0,m.start()-500):m.start()+1200].replace('\n',' '))
            log('---')
open(OUT,'w',encoding='utf-8').write('\n'.join(L)+'\n')
print('done',len(L))
