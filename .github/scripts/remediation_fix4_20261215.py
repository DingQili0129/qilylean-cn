import os, re, shutil
OUT='.github/remediation-20261215-fix4-report.md'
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
FOLLOW="b.addEventListener('click',function(){/*QILY-FOLLOW-20261215*/followOn=true;followSuspended=false;followLabel();try{updateSubtitle();}catch(e){}var span=(typeof lecLastArtSpan!=='undefined')?lecLastArtSpan:null;if(span){span.scrollIntoView({behavior:'smooth',block:'center'});}else{scrollToArticle(current);}});"
pages=[]
for dp,dn,fn in os.walk('.'):
    dn[:]=[d for d in dn if d not in ('.git',)]
    for f in fn:
        if f.endswith('.html'):
            pp=os.path.join(dp,f)[2:]; t=read(pp)
            if 'qilyLecFollow' in t:
                pages.append(pp)
                if 'QILY-FOLLOW-20261215' in t:
                    log('- %s already'%pp); continue
                m=re.search(r"(?<![\w$])b\.addEventListener\(\s*'click'\s*,\s*function\s*\(\s*\)\s*\{\s*followOn\s*=\s*!followOn",t)
                if not m:
                    log('- %s follow NOT FOUND'%pp); continue
                end=stmt_end(t,t.find('(',m.start()))
                log('- %s follow old_len=%d sub_seek=%d'%(pp,end-m.start(),t.count('QILY-LOCATE-20261215')))
                write(pp,t[:m.start()]+FOLLOW+t[end:])
log('pages=%d'%len(pages))
shutil.copyfile('.github/scripts/cn_remediation_20261215.py','cn-deploy-20261215.txt')
log('staged cn-deploy-20261215.txt')
write(OUT,'\n'.join(L)+'\n')
print('done',len(L))
