import os, re
OUT='.github/remediation-20261215-audit.md'
lines=[]
def log(s=''):
    lines.append(str(s))
def ctx(text, i, n=260):
    return text[max(0,i-n):i+n].replace('\n',' ')
files=[]
for dp,dn,fn in os.walk('.'):
    dn[:]=[d for d in dn if d not in ('.git','__pycache__')]
    for f in fn:
        files.append(os.path.join(dp,f)[2:])
log('# remediation audit 20261215 international')
log('total files: %d'%len(files))
texts={}
for p in files:
    if p.lower().endswith(('.html','.js','.css','.json','.md','.txt')) and not p.startswith('.github/scripts/'):
        texts[p]=open(p,encoding='utf-8',errors='ignore').read()
log('\n## marker files')
for marker in ['跟随原文','讲课音频','full07','DFMEA','PFMEA','五大要素','飞机模型']:
    hits=[p for p,t in texts.items() if marker in t]
    log('\n### %s (%d files)'%(marker,len(hits)))
    for p in hits:
        log('- %s count=%d'%(p,texts[p].count(marker)))
log('\n## 1208 dir')
d='briefs/archive/2026-12-08'
for dp,dn,fn in os.walk(d):
    for f in sorted(fn):
        p=os.path.join(dp,f)
        log('- %s %d'%(p,os.path.getsize(p)))
t=texts.get(d+'/index.html','')
log('\n## 1208 length %d'%len(t))
for marker in ['五大要素','传统','full07','full08','full21','跟随原文','语音讲课','DFMEA','PFMEA','支持职能自成一条线']:
    log('\n### 1208 %s count=%d'%(marker,t.count(marker)))
    for m in list(re.finditer(re.escape(marker),t))[:8]:
        log('```')
        log(ctx(t,m.start(),420))
        log('```')
log('\n## 1208 script/link tags')
for m in re.finditer(r'<(script|link)[^>]+>',t):
    log('- '+m.group(0)[:300])
log('\n## lecture pages')
for p,tt in sorted(texts.items()):
    if '讲课音频' in tt and p.endswith('.html'):
        log('- %s scripts=%s'%(p,re.findall(r'<script[^>]+src="([^"]+)"',tt)))
log('\n## DFMEA/PFMEA contexts')
for p,tt in sorted(texts.items()):
    for marker in ['DFMEA','PFMEA']:
        for m in re.finditer(marker,tt):
            log('- %s %s :: %s'%(p,marker,ctx(tt,m.start(),200)))
log('\n## homepage plane imgs')
h=texts.get('index.html','')
for m in re.finditer(r'<img[^>]+>',h):
    if '飞机' in m.group(0) or 'plane' in m.group(0).lower():
        log('- '+m.group(0)[:500])
open(OUT,'w',encoding='utf-8').write('\n'.join(lines)+'\n')
print('report',OUT,len(lines))
