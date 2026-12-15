import os, re, hashlib, base64, subprocess, io
from mutagen.mp3 import MP3
OUT='.github/remediation-20261215-fix-report.md'
L=[]
def log(s=''):
    L.append(str(s))
def read(p):
    return open(p,encoding='utf-8').read()
def write(p,t):
    open(p,'w',encoding='utf-8').write(t)
log('# remediation fix 20261215')
FOLLOW_JS="""followBtn.addEventListener('click',function(){/*QILY-LOCATE-20261215*/followOn=true;followSuspended=false;followLabel();try{updateSubtitle();}catch(e){}var span=(typeof lecLastArtSpan!=='undefined')?lecLastArtSpan:null;if(span){span.scrollIntoView({behavior:'smooth',block:'center'});}else{scrollToArticle(current);}});"""
SUB_JS="""subEl.addEventListener('click',function(ev){/*QILY-LOCATE-20261215*/var ch=CHAPTERS[current];if(!ch||!audio.duration){jumpToCard(current);return;}var p=audio.currentTime/audio.duration;var idx=subIndexFor(ch,p);var tg=ev&&ev.target;if(tg&&tg.closest&&tg.closest('#qilyLecSubNext,.s-next')){idx=Math.min(idx+1,ch.sentences.length-1);}var startP=idx<=0?0:(ch.cum[idx-1]||0);followOn=true;followSuspended=false;followLabel();audio.currentTime=Math.max(0,startP*audio.duration+0.01);if(audio.paused){var pr=audio.play();if(pr&&pr.catch)pr.catch(function(){});}try{updateSubtitle();}catch(e){}setTimeout(function(){var span=(typeof lecLastArtSpan!=='undefined')?lecLastArtSpan:null;if(span){span.scrollIntoView({behavior:'smooth',block:'center'});}else{scrollToArticle(current);}},80);});"""
def patch(p,t):
    if 'QILY-LOCATE-20261215' in t:
        log('- %s already'%p); return t
    pat_label=re.compile(r"(\w+)\.textContent\s*=\s*'跟随原文：'\s*\+\s*\(followOn\s*\?\s*'开'\s*:\s*'关'\s*\);")
    t,n1=pat_label.subn(r"\g<1>.textContent='跟随原文';",t)
    pat_follow=re.compile(r"followBtn\.addEventListener\(\s*'click'\s*,\s*function\s*\(\s*\)\s*\{\s*followOn\s*=\s*!followOn;.*?followChapter\(current,\s*!audio\.paused\);\s*\}\s*\);",re.S)
    t,n2=pat_follow.subn(lambda m:FOLLOW_JS,t)
    pat_sub=re.compile(r"subEl\.addEventListener\(\s*'click'\s*,\s*function\s*\(\s*\)\s*\{\s*jumpToCard\(current\);\s*\}\s*\);")
    t,n3=pat_sub.subn(lambda m:SUB_JS,t)
    if n1==0 or n2==0 or n3==0:
        for k in ['跟随原文','followBtn','subEl.addEventListener']:
            for m in list(re.finditer(re.escape(k),t))[:3]:
                log('  MISS %s %s :: %s'%(p,k,t[max(0,m.start()-160):m.start()+320].replace('\n',' ')))
    t=t.replace('跟随原文：开','跟随原文').replace('跟随原文：关','跟随原文')
    t=t.replace('点播放器里的“跟随原文”可以开关跟随，你自己滚动页面后，本段不再自动抢，到下一段再跟上。','点播放器里的“跟随原文”可定位到当前正在讲的原文句子，播放时原文也会跟着讲课自动滚动。')
    t=t.replace('点字幕可以定位到原文段落','点字幕任意一句可跳到该句音频位置并定位原文')
    def bump(m):
        return m.group(1)+m.group(2)+'.20261215'+m.group(3) if '20261215' not in m.group(2) else m.group(0)
    t,nb=re.subn(r'((?:src|href)="[^"]+\.(?:js|css)\?v=)([^"]+)(")',bump,t)
    log('- %s label=%d follow=%d sub=%d cache_bump=%d'%(p,n1,n2,n3,nb))
    return t
pages=[]
for dp,dn,fn in os.walk('.'):
    dn[:]=[d for d in dn if d not in ('.git',)]
    for f in fn:
        if f.endswith('.html'):
            pp=os.path.join(dp,f)[2:]
            tt=read(pp)
            if 'qilyLecFollow' in tt:
                pages.append(pp); write(pp,patch(pp,tt))
log('player pages=%d'%len(pages))
log('## homepage plane lazy')
h=read('index.html')
def fix_img(m):
    tag=m.group(0)
    if '飞机' in tag:
        tag=tag.replace('loading="eager"','loading="lazy"')
        tag=re.sub(r'\s*fetchpriority="high"','',tag)
    return tag
h2=re.sub(r'<img[^>]+>',fix_img,h)
log('changed=%s'%(h2!=h))
for m in re.finditer(r'<img[^>]+飞机[^>]+>',h2):
    log(m.group(0)[:350])
write('index.html',h2)
log('## relay full07b stage for CN fetch (unreferenced file)')
ls=subprocess.check_output(['git','ls-tree','--name-only','origin/deploy-relay-20261211','relay-20261215/'],text=True).splitlines()
parts=sorted([x for x in ls if re.match(r'relay-20261215/full07b\.part\d+$',x)])
data=b''.join(subprocess.check_output(['git','show','origin/deploy-relay-20261211:'+x]) for x in parts)
sha=hashlib.sha256(data).hexdigest()
log('full07b sha=%s dur=%.2f'%(sha,MP3(io.BytesIO(base64.b64decode(data))).info.length))
assert sha=='a8eece1e5638575cb5255e6aa6cf55afd3afd5aeb8401c0cf009a9ac73b90ae9'
open('assets/public-media/qilylean/daily/assets/audio/2026-12-08/full07b.mp3.b64','wb').write(data)
log('## verify 1208 intl')
t=read('briefs/archive/2026-12-08/index.html')
log('五大要素=%d 七大要素=%d 传统4M1E句=%d'%(t.count('五大要素'),t.count('七大要素'),t.count('在传统4M1E分析框架的基础上')))
srcs=re.findall(r'[^"\' ]*2026-12-08/(full\w+)\.mp3\.b64\?v=([0-9A-Za-z]+)',t)
log('segments=%d'%len(srcs))
for i,(name,v) in enumerate(srcs):
    path='assets/public-media/qilylean/daily/assets/audio/2026-12-08/%s.mp3.b64'%name
    dur=MP3(io.BytesIO(base64.b64decode(open(path,'rb').read()))).info.length if os.path.exists(path) else -1
    if i<10 or name in ('full08','full21'):
        log('- idx=%d %s v=%s dur=%.2f'%(i,name,v,dur))
log('## 1129 model audit intl')
u=read('briefs/archive/2026-11-29/index.html')
log('img count=%d svg count=%d figure count=%d'%(len(re.findall(r'<img',u)),len(re.findall(r'<svg',u)),len(re.findall(r'<figure',u))))
for m in re.finditer(r'<img[^>]+>',u):
    log('- img '+m.group(0)[:600])
for k in ['模型','闭环','max-width','width:','图宽','figcaption']:
    log('### '+k+' count=%d'%u.count(k))
    for m in list(re.finditer(re.escape(k),u))[:10]:
        log(u[max(0,m.start()-200):m.start()+320].replace('\n',' '))
        log('---')
log('## DFMEA 0814 check')
w=read('briefs/archive/2026-08-14/index.html')
log('DFMEA=%d PFMEA=%d mp3src=%d'%(w.count('DFMEA'),w.count('PFMEA'),w.count('.mp3')))
for m in list(re.finditer(r'DFMEA|PFMEA',w))[:6]:
    log(w[max(0,m.start()-200):m.start()+260].replace('\n',' '))
write(OUT,'\n'.join(L)+'\n')
print('done',len(L))
