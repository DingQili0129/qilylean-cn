import os, re, hashlib
OUT='.github/remediation-20261215-audit2.md'
L=[]
def log(s=''):
    L.append(str(s))
def ctx(t,i,a=800,b=800):
    return t[max(0,i-a):i+b]
p='briefs/archive/2026-12-08/index.html'
t=open(p,encoding='utf-8').read()
log('# audit2 player + segments')
log('## follow contexts')
for m in re.finditer('跟随原文',t):
    log('```')
    log(ctx(t,m.start(),1500,1500))
    log('```')
log('## keyword counts in 1208')
for k in ['subtitle','ktv','KTV','caption','lyric','sentence','highlight','follow','scrollIntoView','currentTime','addEventListener','data-','分钟','时长','约','段 ·','语音讲课']:
    log('- %s %d'%(k,t.count(k)))
log('## scrollIntoView contexts')
for m in list(re.finditer('scrollIntoView',t))[:10]:
    log('```')
    log(ctx(t,m.start(),900,900))
    log('```')
log('## duration label contexts')
for m in list(re.finditer('语音讲课',t))[:4]:
    log('```')
    log(ctx(t,m.start(),600,1200))
    log('```')
log('## target segments')
for name in ['full07','full08','full21','full24']:
    i=t.find('/'+name+'.mp3')
    log('### '+name+' idx=%d'%i)
    if i>=0:
        log('```')
        log(ctx(t,i,500,2500))
        log('```')
log('## player script blocks across lecture pages')
for dp,dn,fn in os.walk('.'):
    dn[:]=[d for d in dn if d not in ('.git',)]
    for f in fn:
        if f.endswith('.html'):
            pp=os.path.join(dp,f)[2:]
            tt=open(pp,encoding='utf-8',errors='ignore').read()
            if '跟随原文' in tt:
                blocks=re.findall(r'<script[^>]*>(.*?)</script>',tt,re.S)
                info=[]
                for b in blocks:
                    if '跟随原文' in b or 'scrollIntoView' in b:
                        info.append('%d:%s'%(len(b),hashlib.sha256(b.encode()).hexdigest()[:12]))
                log('- %s blocks=%d player=%s'%(pp,len(blocks),info))
log('## 1129 intl markers')
q='briefs/archive/2026-11-29/index.html'
u=open(q,encoding='utf-8').read()
log('len %d segments src count %d'%(len(u),u.count('.mp3.b64')))
for k in ['NPI','DFMEA','PFMEA','量产工程','产品工业化','01｜','闭环','五大要素','七大要素','5M2E','4M1E']:
    log('- %s %d'%(k,u.count(k)))
for m in re.finditer(r'<img[^>]+>',u):
    log('- img '+m.group(0)[:400])
open(OUT,'w',encoding='utf-8').write('\n'.join(L)+'\n')
print('done',OUT,len(L))
