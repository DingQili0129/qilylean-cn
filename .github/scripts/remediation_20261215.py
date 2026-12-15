import os, re, hashlib, base64, subprocess, io
from mutagen.mp3 import MP3
OUT='.github/remediation-20261215-intl-report.md'
L=[]
def log(s=''):
    L.append(str(s))
def read(p):
    return open(p,encoding='utf-8').read()
def write(p,t):
    open(p,'w',encoding='utf-8').write(t)
def rep(t,old,new,label):
    c=t.count(old)
    log('- %s count=%d'%(label,c))
    return t.replace(old,new),c
log('# remediation 20261215 international report')
EXPECTED={'full07':'10485781428b1b83015e997d42616cb26f67089ce83cada937c50949d866da8b','full07b':'a8eece1e5638575cb5255e6aa6cf55afd3afd5aeb8401c0cf009a9ac73b90ae9','full08':'b72cdd655d14bc8e836402cd04cf5c422ef82411d9d59a8240c89965f9cdac6b','full21':'3b1ad7c65cf5e61f4f3d2a5414f7aed00fd3b8fbeaec09065acea124059d6a4e'}
ls=subprocess.check_output(['git','ls-tree','--name-only','origin/deploy-relay-20261211','relay-20261215/'],text=True).splitlines()
relay={}
log('## relay verify')
for name,exp in EXPECTED.items():
    parts=sorted([x for x in ls if re.match(r'.*/relay-20261215/'+name+r'\.part\d+$',x) or re.match(r'relay-20261215/'+name+r'\.part\d+$',x)])
    data=b''.join(subprocess.check_output(['git','show','origin/deploy-relay-20261211:'+x]) for x in parts)
    sha=hashlib.sha256(data).hexdigest()
    dur=MP3(io.BytesIO(base64.b64decode(data))).info.length
    relay[name]=(data,sha,dur)
    log('- %s parts=%d sha=%s match=%s dur=%.2f'%(name,len(parts),sha,sha==exp,dur))
    assert sha==exp, name+' sha mismatch'
P1208='briefs/archive/2026-12-08/index.html'
t=read(P1208)
log('## 1208 text fixes')
t,_=rep(t,'取决于5M2E五大要素','取决于5M2E七大要素','literal1')
t,_=rep(t,'取决于人、机、料、法、环五大要素','取决于5M2E七大要素','actual1')
t,_=rep(t,'在传统“5M2E”（4M1E）分析框架的基础上','在传统4M1E分析框架的基础上','literal2')
t,_=rep(t,'在传统“人、机、料、法、环”（4M1E）分析框架的基础上','在传统4M1E分析框架的基础上','actual2')
t,c=rep(t,'五大要素','七大要素','leftover 五大要素')
log('after 五大要素=%d 传统5M2E=%d'%(t.count('五大要素'),len(re.findall(r'传统.{0,3}5M2E',t))))
assert t.count('五大要素')==0
log('## 1208 audio replace intl full07/full08/full21')
for name in ['full07','full08','full21']:
    data,sha,dur=relay[name]
    path='assets/public-media/qilylean/daily/assets/audio/2026-12-08/%s.mp3.b64'%name
    old=open(path,'rb').read()
    olddur=MP3(io.BytesIO(base64.b64decode(old))).info.length
    open(path,'wb').write(data)
    pat=re.compile(r'('+name+r'\.mp3\.b64\?v=)[0-9A-Za-z]+')
    t,n=pat.subn(r'\g<1>'+sha[:12],t)
    log('- %s old_dur=%.2f new_dur=%.2f src_v=%s replaced=%d'%(name,olddur,dur,sha[:12],n))
    assert n>=1
NEW21='接着往下讲另外六个职能。工程ENG负责量产承接与生产全过程服务保障：承接研发/AME的NPI导入成果，落实量产工艺、PFMEA、设备与工装保障、异常快速响应及改善项目落地。这里要分清：NPI新产品导入归研发/AME，DFMEA由研发编制，工程管量产，PFMEA由工程编制。设备与自动化职能提供设备改造、技术验证及运行保障。生产职能参与现场验证、改善实施及标准化执行。品质职能提供质量风险评价、检验及改善效果验证。采购与物控职能提供供应商改善、物料保障及供应链协同。财务职能协助开展投入产出及经营效益核算。九个职能，一个都不能少。'
def replace_seg_text(t,name,newtext):
    i=t.find('/'+name+'.mp3.b64')
    assert i>=0,name+' src not found'
    m=re.search(r'text\s*:\s*([\'\"])',t[i:i+3000])
    assert m,name+' text field not found'
    q=m.group(1); start=i+m.end(); j=start
    while j<len(t):
        if t[j]=='\\':
            j+=2; continue
        if t[j]==q:
            break
        j+=1
    old=t[start:j]
    log('- %s old_text_len=%d old_head=%s'%(name,len(old),old[:80]))
    esc=newtext.replace('\\','\\\\').replace(q,'\\'+q)
    return t[:start]+esc+t[j:]
t=replace_seg_text(t,'full21',NEW21)
log('## full08 text fixes')
t,c1=rep(t,'人、机、料、法、环，日常管理全在这儿兑现','人、机、料、法、测、环、能，5M2E日常管理全在这儿兑现','full08a')
t,c2=rep(t,'支持职能自成一条线','人事行政自成一条线','full08b')
if c1==0:
    log('WARN full08a phrase not found; contexts:')
    for m in list(re.finditer('日常管理全在这',t))[:3]:
        log(t[max(0,m.start()-120):m.start()+120])
if c2==0:
    log('WARN full08b phrase not found; contexts:')
    for m in list(re.finditer('自成一条线',t))[:3]:
        log(t[max(0,m.start()-120):m.start()+120])
log('duration label check: 约分钟=%s dur_fields=%d'%(re.findall(r'约\s*\d+\s*分钟',t),len(re.findall(r'\bdur\s*:',t))))
write(P1208,t)
FOLLOW_JS="""followBtn.addEventListener('click', function(){ /*QILY-LOCATE-20261215*/ followOn = true; followSuspended = false; followLabel(); try { updateSubtitle(); } catch(e){} var span = (typeof lecLastArtSpan !== 'undefined') ? lecLastArtSpan : null; if (span) { span.scrollIntoView({behavior:'smooth', block:'center'}); } else { scrollToArticle(current); } });"""
SUB_JS="""subEl.addEventListener('click', function(ev){ /*QILY-LOCATE-20261215*/ var ch = CHAPTERS[current]; if (!ch || !audio.duration) { jumpToCard(current); return; } var p = audio.currentTime / audio.duration; var idx = subIndexFor(ch, p); var tg = ev && ev.target; if (tg && tg.closest && tg.closest('#qilyLecSubNext, .s-next')) { idx = Math.min(idx + 1, ch.sentences.length - 1); } var startP = idx <= 0 ? 0 : (ch.cum[idx - 1] || 0); followOn = true; followSuspended = false; followLabel(); audio.currentTime = Math.max(0, startP * audio.duration + 0.01); if (audio.paused) { var pr = audio.play(); if (pr && pr.catch) pr.catch(function(){}); } try { updateSubtitle(); } catch(e){} setTimeout(function(){ var span = (typeof lecLastArtSpan !== 'undefined') ? lecLastArtSpan : null; if (span) { span.scrollIntoView({behavior:'smooth', block:'center'}); } else { scrollToArticle(current); } }, 80); });"""
def patch_player(p,t):
    if 'QILY-LOCATE-20261215' in t:
        log('- %s already patched'%p); return t
    n1=len(re.findall(r"b\.textContent = '跟随原文：' \+ \(followOn \? '开' : '关'\);",t))
    t=re.sub(r"b\.textContent = '跟随原文：' \+ \(followOn \? '开' : '关'\);","b.textContent = '跟随原文';",t)
    n2=len(re.findall(r"followBtn\.addEventListener\('click', function\(\)\{ followOn = !followOn;.*?followChapter\(current, !audio\.paused\); \}\);",t,re.S))
    t=re.sub(r"followBtn\.addEventListener\('click', function\(\)\{ followOn = !followOn;.*?followChapter\(current, !audio\.paused\); \}\);",lambda m:FOLLOW_JS,t,flags=re.S)
    n3=len(re.findall(r"subEl\.addEventListener\('click', function\(\)\{ jumpToCard\(current\); \}\);",t))
    t=re.sub(r"subEl\.addEventListener\('click', function\(\)\{ jumpToCard\(current\); \}\);",lambda m:SUB_JS,t)
    n4=t.count('跟随原文：开')+t.count('跟随原文：关')
    t=t.replace('跟随原文：开','跟随原文').replace('跟随原文：关','跟随原文')
    t=t.replace('aria-label="字幕：点一下定位到原文段落"','aria-label="字幕：点一句跳到该句并定位原文"')
    t=t.replace('点播放器里的“跟随原文”可以开关跟随，你自己滚动页面后，本段不再自动抢，到下一段再跟上。','点播放器里的“跟随原文”可定位到当前正在讲的原文句子，播放时原文也会跟着讲课自动滚动。')
    t=t.replace('点字幕可以定位到原文段落','点字幕任意一句可跳到该句音频位置并定位原文')
    log('- %s label=%d follow_handler=%d sub_handler=%d aria=%d'%(p,n1,n2,n3,n4))
    return t
log('## player patch all lecture pages')
pages=[]
for dp,dn,fn in os.walk('.'):
    dn[:]=[d for d in dn if d not in ('.git',)]
    for f in fn:
        if f.endswith('.html'):
            pp=os.path.join(dp,f)[2:]
            tt=read(pp)
            if 'qilyLecFollow' in tt:
                pages.append(pp)
                write(pp,patch_player(pp,tt))
log('player pages=%d'%len(pages))
log('## homepage plane lazy')
h=read('index.html')
for m in re.finditer(r'<img[^>]+飞机[^>]+>',h):
    log('before: '+m.group(0)[:300])
h2=re.sub(r'(<img[^>]*国际站飞机模型[^>]*?)loading="eager"',r'\g<1>loading="lazy"',h)
h2=re.sub(r'(<img[^>]*国际站飞机模型[^>]*?)\s*fetchpriority="high"',r'\g<1>',h2)
log('changed=%s'%(h2!=h))
for m in re.finditer(r'<img[^>]+飞机[^>]+>',h2):
    log('after: '+m.group(0)[:300])
write('index.html',h2)
def segments(t):
    out=[]
    for m in re.finditer(r'src\s*:\s*([\'\"])([^\'\"]*\.mp3\.b64[^\'\"]*)\1',t):
        src=m.group(2)
        before=t[max(0,m.start()-500):m.start()]
        steps=re.findall(r'step\s*:\s*([\'\"])(.*?)\1',before)
        titles=re.findall(r'title\s*:\s*([\'\"])(.*?)\1',before)
        tm=re.search(r'text\s*:\s*([\'\"])((?:\\.|(?!\1).)*)\1',t[m.end():m.end()+12000],re.S)
        text=tm.group(2) if tm else ''
        out.append((steps[-1][1] if steps else '?',titles[-1][1] if titles else '?',src,text))
    return out
log('## DFMEA/PFMEA lecture segments intl')
for pp in sorted(pages):
    segs=segments(read(pp))
    hits=[s for s in segs if 'DFMEA' in s[3] or 'PFMEA' in s[3] or 'DFMEA' in s[1] or 'PFMEA' in s[1]]
    log('- %s segments=%d hits=%d'%(pp,len(segs),len(hits)))
    for step,title,src,text in hits:
        log('  * step=%s title=%s src=%s DFMEA=%d PFMEA=%d'%(step,title,os.path.basename(src.split('?')[0]),text.count('DFMEA'),text.count('PFMEA')))
log('## 1129 audit intl (list only)')
q='briefs/archive/2026-11-29/index.html'
u=read(q)
segs=segments(u)
log('segments=%d len=%d'%(len(segs),len(u)))
for step,title,src,text in segs:
    log('- seg step=%s title=%s src=%s'%(step,title,os.path.basename(src.split('?')[0])))
for k in ['NPI','DFMEA','PFMEA','量产工程','产品工业化','01｜','闭环','五大要素','七大要素','5M2E','4M1E','工程管量产','研发编制','工程编制']:
    log('- marker %s count=%d'%(k,u.count(k)))
for k in ['NPI','DFMEA','PFMEA','量产工程','产品工业化','01｜']:
    log('### contexts '+k)
    for m in list(re.finditer(re.escape(k),u))[:14]:
        log(u[max(0,m.start()-160):m.start()+220].replace('\n',' '))
        log('---')
log('### 1129 imgs')
for m in re.finditer(r'<img[^>]+>',u):
    log('- '+m.group(0)[:500])
for m in re.finditer(r'模型图|闭环线|max-width[^;}]{0,40}',u):
    log('modelctx: '+u[max(0,m.start()-160):m.start()+260].replace('\n',' '))
write(OUT,'\n'.join(L)+'\n')
print('done',len(L))
