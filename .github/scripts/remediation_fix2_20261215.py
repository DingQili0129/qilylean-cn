import os, re
OUT='.github/remediation-20261215-fix2-report.md'
L=[]
def log(s=''):
    L.append(str(s))
def read(p):
    return open(p,encoding='utf-8').read()
def write(p,t):
    open(p,'w',encoding='utf-8').write(t)
def stmt_end(t,i):
    d=0; q=None; j=i
    while j<len(t):
        c=t[j]
        if q:
            if c=='\\': j+=2; continue
            if c==q: q=None
        else:
            if c in '\'"': q=c
            elif c=='(': d+=1
            elif c==')':
                d-=1
                if d==0:
                    k=j+1
                    if k<len(t) and t[k]==';': k+=1
                    return k
        j+=1
    return -1
def replace_listener(t,var,newjs,label,p):
    pat=re.compile(re.escape(var)+r"\.addEventListener\(\s*['\"]click['\"]")
    m=pat.search(t)
    if not m:
        log('- %s %s var=%s NOT FOUND'%(p,label,var))
        for mm in list(re.finditer(re.escape(var),t))[:4]:
            log('  ctx '+t[max(0,mm.start()-120):mm.start()+300].replace('\n',' '))
        return t,0
    end=stmt_end(t,m.start()+len(var)+len('.addEventListener'))
    old=t[m.start():end]
    log('- %s %s var=%s old_len=%d old=%s'%(p,label,var,len(old),old[:300].replace('\n',' ')))
    return t[:m.start()]+newjs.replace('VAR',var)+t[end:],1
FOLLOW="VAR.addEventListener('click',function(){/*QILY-LOCATE-20261215*/followOn=true;followSuspended=false;followLabel();try{updateSubtitle();}catch(e){}var span=(typeof lecLastArtSpan!=='undefined')?lecLastArtSpan:null;if(span){span.scrollIntoView({behavior:'smooth',block:'center'});}else{scrollToArticle(current);}});"
SUB="VAR.addEventListener('click',function(ev){/*QILY-LOCATE-20261215*/var ch=CHAPTERS[current];if(!ch||!audio.duration){jumpToCard(current);return;}var p=audio.currentTime/audio.duration;var idx=subIndexFor(ch,p);var tg=ev&&ev.target;if(tg&&tg.closest&&tg.closest('#qilyLecSubNext,.s-next')){idx=Math.min(idx+1,ch.sentences.length-1);}var startP=idx<=0?0:(ch.cum[idx-1]||0);followOn=true;followSuspended=false;followLabel();audio.currentTime=Math.max(0,startP*audio.duration+0.01);if(audio.paused){var pr=audio.play();if(pr&&pr.catch)pr.catch(function(){});}try{updateSubtitle();}catch(e){}setTimeout(function(){var span=(typeof lecLastArtSpan!=='undefined')?lecLastArtSpan:null;if(span){span.scrollIntoView({behavior:'smooth',block:'center'});}else{scrollToArticle(current);}},80);});"
def find_var(t,eid,fallback):
    m=re.search(r'(?:var|let|const)\s+(\w+)\s*=\s*document\.getElementById\(\s*[\'\"]'+eid+r'[\'\"]\s*\)',t)
    return m.group(1) if m else fallback
def patch(p,t):
    if 'QILY-LOCATE-20261215' in t:
        log('- %s already'%p); return t
    t,n1=re.subn(r"(\w+)\.textContent\s*=\s*followOn\s*\?\s*'跟随原文'\s*:\s*'跟随原文';",r"\g<1>.textContent='跟随原文';",t)
    fv=find_var(t,'qilyLecFollowBtn','followBtn')
    sv=find_var(t,'qilyLecSub','subEl')
    t,n2=replace_listener(t,fv,FOLLOW,'follow',p)
    t,n3=replace_listener(t,sv,SUB,'sub',p)
    log('- %s label=%d follow=%d sub=%d fv=%s sv=%s'%(p,n1,n2,n3,fv,sv))
    return t
log('# fix2 player listeners')
pages=[]
for dp,dn,fn in os.walk('.'):
    dn[:]=[d for d in dn if d not in ('.git',)]
    for f in fn:
        if f.endswith('.html'):
            pp=os.path.join(dp,f)[2:]
            tt=read(pp)
            if 'qilyLecFollow' in tt:
                pages.append(pp); write(pp,patch(pp,tt))
log('pages=%d'%len(pages))
h=read('index.html')
for m in re.finditer(r'<img[^>]+飞机[^>]+>',h):
    log('plane img: '+m.group(0)[:350])
write(OUT,'\n'.join(L)+'\n')
print('done',len(L))
