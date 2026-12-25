import os, re, hashlib, shutil, urllib.request
BASE='/var/www/qilylean-cn'
CUR=os.path.realpath(os.path.join(BASE,'current'))
NEW=os.path.join(BASE,'releases','QL-CN-REMEDIATION-20261215.lec01')
L=[]
def log(s=''):
    L.append(str(s)); print(s)
log('current='+CUR); log('new='+NEW)
if not os.path.exists(NEW):
    shutil.copytree(CUR,NEW,symlinks=True); log('copied release')
else:
    log('release exists')
def read(p):
    return open(p,encoding='utf-8').read()
def write(p,t):
    open(p,'w',encoding='utf-8').write(t)
EXPECTED={'full07':'10485781428b1b83015e997d42616cb26f67089ce83cada937c50949d866da8b','full07b':'a8eece1e5638575cb5255e6aa6cf55afd3afd5aeb8401c0cf009a9ac73b90ae9','full08':'b72cdd655d14bc8e836402cd04cf5c422ef82411d9d59a8240c89965f9cdac6b','full21':'3b1ad7c65cf5e61f4f3d2a5414f7aed00fd3b8fbeaec09065acea124059d6a4e'}
DUR={'full07':63.14,'full07b':62.81,'full08':273.98,'full21':58.49}
P=os.path.join(NEW,'briefs/archive/2026-12-08/index.html')
t=read(P)
def rep(t,old,new,label):
    c=t.count(old); log('- %s count=%d'%(label,c)); return t.replace(old,new)
t=rep(t,'取决于5M2E五大要素','取决于5M2E七大要素','literal1')
t=rep(t,'取决于人、机、料、法、环五大要素','取决于5M2E七大要素','actual1')
t=rep(t,'在传统“5M2E”（4M1E）分析框架的基础上','在传统4M1E分析框架的基础上','literal2')
t=rep(t,'在传统“人、机、料、法、环”（4M1E）分析框架的基础上','在传统4M1E分析框架的基础上','actual2')
t=rep(t,'五大要素','七大要素','leftover')
log('after 五大要素=%d'%t.count('五大要素'))
for name,exp in EXPECTED.items():
    url='https://qilylean.com/assets/public-media/qilylean/daily/assets/audio/2026-12-08/%s.mp3.b64'%name
    data=urllib.request.urlopen(url,timeout=60).read()
    sha=hashlib.sha256(data).hexdigest()
    log('- %s sha=%s match=%s dur=%.2f'%(name,sha,sha==exp,DUR[name]))
    assert sha==exp, name
    open(os.path.join(NEW,'assets/public-media/qilylean/daily/assets/audio/2026-12-08/%s.mp3.b64'%name),'wb').write(data)
    t,n=re.subn(r'('+name+r'\.mp3\.b64\?v=)[0-9A-Za-z]+',r'\g<1>'+sha[:12],t)
    log('  src_v=%s replaced=%d'%(sha[:12],n)); assert n>=1
NEW21='接着往下讲另外六个职能。工程ENG负责量产承接与生产全过程服务保障：承接研发/AME的NPI导入成果，落实量产工艺、PFMEA、设备与工装保障、异常快速响应及改善项目落地。这里要分清：NPI新产品导入归研发/AME，DFMEA由研发编制，工程管量产，PFMEA由工程编制。设备与自动化职能提供设备改造、技术验证及运行保障。生产职能参与现场验证、改善实施及标准化执行。品质职能提供质量风险评价、检验及改善效果验证。采购与物控职能提供供应商改善、物料保障及供应链协同。财务职能协助开展投入产出及经营效益核算。九个职能，一个都不能少。'
def replace_seg_text(t,name,newtext):
    i=t.find('/'+name+'.mp3.b64'); assert i>=0,name
    m=re.search(r'text\s*:\s*([\'\"])',t[i:i+3000]); assert m,name
    q=m.group(1); start=i+m.end(); j=start
    while j<len(t):
        if t[j]=='\\': j+=2; continue
        if t[j]==q: break
        j+=1
    log('- %s old_text_len=%d'%(name,j-start))
    return t[:start]+newtext.replace('\\','\\\\').replace(q,'\\'+q)+t[j:]
t=replace_seg_text(t,'full21',NEW21)
t=rep(t,'人、机、料、法、环，日常管理全在这儿兑现','人、机、料、法、测、环、能，5M2E日常管理全在这儿兑现','full08a')
t=rep(t,'支持职能自成一条线','人事行政自成一条线','full08b')
log('total before %s'%re.findall(r'约\s*\d+\s*分钟',t))
t=t.replace('约 30 分钟','约 31 分钟').replace('约30分钟','约31分钟')
log('total after %s'%re.findall(r'约\s*\d+\s*分钟',t))
write(P,t)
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
def replace_handler(t,pat,newjs,label,p):
    m=re.search(pat,t)
    if not m:
        log('- %s %s NOT FOUND'%(p,label)); return t,0
    end=stmt_end(t,t.find('(',m.start()))
    log('- %s %s old_len=%d'%(p,label,end-m.start()))
    return t[:m.start()]+newjs+t[end:],1
FOLLOW="b.addEventListener('click',function(){/*QILY-FOLLOW-20261215*/followOn=true;followSuspended=false;followLabel();try{updateSubtitle();}catch(e){}var span=(typeof lecLastArtSpan!=='undefined')?lecLastArtSpan:null;if(span){span.scrollIntoView({behavior:'smooth',block:'center'});}else{scrollToArticle(current);}});"
SUB="sub.addEventListener('click',function(ev){/*QILY-LOCATE-20261215*/var ch=CHAPTERS[current];if(!ch||!audio.duration){jumpToCard(current);return;}var p=audio.currentTime/audio.duration;var idx=subIndexFor(ch,p);var tg=ev&&ev.target;if(tg&&tg.closest&&tg.closest('#qilyLecSubNext,.s-next')){idx=Math.min(idx+1,ch.sentences.length-1);}var startP=idx<=0?0:(ch.cum[idx-1]||0);followOn=true;followSuspended=false;followLabel();audio.currentTime=Math.max(0,startP*audio.duration+0.01);if(audio.paused){var pr=audio.play();if(pr&&pr.catch)pr.catch(function(){});}try{updateSubtitle();}catch(e){}setTimeout(function(){var span=(typeof lecLastArtSpan!=='undefined')?lecLastArtSpan:null;if(span){span.scrollIntoView({behavior:'smooth',block:'center'});}else{scrollToArticle(current);}},80);});"
pages=[]
for dp,dn,fn in os.walk(NEW):
    for f in fn:
        if f.endswith('.html'):
            pp=os.path.join(dp,f); rel=os.path.relpath(pp,NEW); tt=read(pp)
            if 'qilyLecFollow' in tt:
                pages.append(rel)
                if 'QILY-LOCATE-20261215' not in tt:
                    tt,n1=replace_handler(tt,r"(?<![\w$])sub\.addEventListener\(\s*'click'",SUB,'sub',rel)
                else:
                    n1=-1
                if 'QILY-FOLLOW-20261215' not in tt:
                    tt,n2=replace_handler(tt,r"(?<![\w$])b\.addEventListener\(\s*'click'\s*,\s*function\s*\(\s*\)\s*\{\s*followOn\s*=\s*!followOn",FOLLOW,'follow',rel)
                else:
                    n2=-1
                tt,n3=re.subn(r"(\w+)\.textContent\s*=\s*followOn\s*\?\s*'跟随原文'\s*:\s*'跟随原文';",r"\g<1>.textContent='跟随原文';",tt)
                tt=tt.replace('跟随原文：开','跟随原文').replace('跟随原文：关','跟随原文')
                tt=tt.replace('点播放器里的“跟随原文”可以开关跟随，你自己滚动页面后，本段不再自动抢，到下一段再跟上。','点播放器里的“跟随原文”可定位到当前正在讲的原文句子，播放时原文也会跟着讲课自动滚动。')
                tt=tt.replace('点字幕可以定位到原文段落','点字幕任意一句可跳到该句音频位置并定位原文')
                def bump(m):
                    return m.group(1)+m.group(2)+'.20261215'+m.group(3) if '20261215' not in m.group(2) else m.group(0)
                tt,nb=re.subn(r'((?:src|href)="[^"]+\.(?:js|css)\?v=)([^"]+)(")',bump,tt)
                log('- %s sub=%d follow=%d label=%d bump=%d'%(rel,n1,n2,n3,nb))
                write(pp,tt)
log('player pages=%d'%len(pages))
def segments(t):
    out=[]
    for m in re.finditer(r'src\s*:\s*([\'\"])([^\'\"]*\.mp3\.b64[^\'\"]*)\1',t):
        before=t[max(0,m.start()-500):m.start()]
        steps=re.findall(r'step\s*:\s*([\'\"])(.*?)\1',before)
        titles=re.findall(r'title\s*:\s*([\'\"])(.*?)\1',before)
        tm=re.search(r'text\s*:\s*([\'\"])((?:\\.|(?!\1).)*)\1',t[m.end():m.end()+12000],re.S)
        out.append((steps[-1][1] if steps else '?',titles[-1][1] if titles else '?',m.group(2),tm.group(2) if tm else ''))
    return out
log('## DFMEA/PFMEA CN')
for rel in sorted(pages):
    segs=segments(read(os.path.join(NEW,rel)))
    hits=[s for s in segs if 'DFMEA' in s[3] or 'PFMEA' in s[3]]
    log('- %s segments=%d hits=%d'%(rel,len(segs),len(hits)))
    for step,title,src,text in hits:
        log('  * step=%s title=%s src=%s DFMEA=%d PFMEA=%d'%(step,title,os.path.basename(src.split('?')[0]),text.count('DFMEA'),text.count('PFMEA')))
log('## 1129 CN')
u=read(os.path.join(NEW,'briefs/archive/2026-11-29/index.html')); segs=segments(u)
log('segments=%d len=%d'%(len(segs),len(u)))
for k in ['NPI','DFMEA','PFMEA','量产工程','产品工业化','01｜','闭环','五大要素','七大要素','5M2E','4M1E']:
    log('- marker %s %d'%(k,u.count(k)))
for step,title,src,text in segs:
    if 'DFMEA' in text or 'PFMEA' in text or 'NPI' in text:
        log('- seg step=%s title=%s src=%s text=%s'%(step,title,os.path.basename(src.split('?')[0]),text[:220]))
for m in re.finditer(r'<img[^>]+>',u):
    log('- img '+m.group(0)[:500])
for k in ['01｜','量产工程','产品工业化']:
    log('### '+k)
    for m in list(re.finditer(re.escape(k),u))[:8]:
        log(u[max(0,m.start()-150):m.start()+220].replace('\n',' '))
open('/tmp/cn-report.md','w',encoding='utf-8').write('\n'.join(L)+'\n')
print('REPORT_DONE')
