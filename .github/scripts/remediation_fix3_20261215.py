import os, re
OUT='.github/remediation-20261215-fix3-report.md'
L=[]
def log(s=''):
    L.append(str(s))
def read(p):
    return open(p,encoding='utf-8').read()
def write(p,t):
    open(p,'w',encoding='utf-8').write(t)
FOLLOW="b.addEventListener('click',function(){/*QILY-FOLLOW-20261215*/followOn=true;followSuspended=false;followLabel();try{updateSubtitle();}catch(e){}var span=(typeof lecLastArtSpan!=='undefined')?lecLastArtSpan:null;if(span){span.scrollIntoView({behavior:'smooth',block:'center'});}else{scrollToArticle(current);}});"
log('# fix3 follow button')
pages=[]
for dp,dn,fn in os.walk('.'):
    dn[:]=[d for d in dn if d not in ('.git',)]
    for f in fn:
        if f.endswith('.html'):
            pp=os.path.join(dp,f)[2:]
            t=read(pp)
            if 'qilyLecFollow' in t:
                pages.append(pp)
                t2,n=re.subn(r"(?<![\w$])b\.addEventListener\(\s*'click'\s*,\s*jumpToCard\s*\);",lambda m:FOLLOW,t)
                log('- %s follow_fixed=%d sub_seek=%d'%(pp,n,t2.count('QILY-LOCATE-20261215')))
                if n==0:
                    for m in list(re.finditer(r"(?<![\w$])b\.addEventListener",t))[:3]:
                        log('  ctx '+t[max(0,m.start()-80):m.start()+260].replace('\n',' '))
                write(pp,t2)
log('pages=%d'%len(pages))
h=read('index.html')
for m in re.finditer(r'<img[^>]+飞机[^>]+>',h):
    log('plane: '+m.group(0)[:350])
def segments(t):
    out=[]
    for m in re.finditer(r'src\s*:\s*([\'\"])([^\'\"]*\.mp3\.b64[^\'\"]*)\1',t):
        before=t[max(0,m.start()-500):m.start()]
        steps=re.findall(r'step\s*:\s*([\'\"])(.*?)\1',before)
        titles=re.findall(r'title\s*:\s*([\'\"])(.*?)\1',before)
        tm=re.search(r'text\s*:\s*([\'\"])((?:\\.|(?!\1).)*)\1',t[m.end():m.end()+12000],re.S)
        out.append((steps[-1][1] if steps else '?',titles[-1][1] if titles else '?',m.group(2),tm.group(2) if tm else ''))
    return out
log('## DFMEA/PFMEA lecture segments intl final')
for pp in sorted(pages):
    segs=segments(read(pp))
    hits=[s for s in segs if 'DFMEA' in s[3] or 'PFMEA' in s[3]]
    log('- %s segments=%d hits=%d'%(pp,len(segs),len(hits)))
    for step,title,src,text in hits:
        log('  * step=%s title=%s src=%s DFMEA=%d PFMEA=%d'%(step,title,os.path.basename(src.split('?')[0]),text.count('DFMEA'),text.count('PFMEA')))
log('## 1129 model intl')
u=read('briefs/archive/2026-11-29/index.html')
for m in re.finditer(r'<img[^>]+>',u):
    log('- img '+m.group(0)[:500])
for m in list(re.finditer(r'模型图|闭环线|model',u))[:12]:
    log(u[max(0,m.start()-180):m.start()+300].replace('\n',' '))
    log('---')
write(OUT,'\n'.join(L)+'\n')
print('done',len(L))
