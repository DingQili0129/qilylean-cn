#!/usr/bin/env python3
# Intl plane v4: remove old aircraft webp source/preload, replace refs, version plane4
import re, urllib.parse
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
NEW = '国际站飞机模型.png'; VER = '20261215-plane4'
OLD = ['8d9c6c6170ce0232856763f2dc8aedaa.png','飞机模型中国站.png','飞机模型国际站.png','20261215155501_13.png','中国站飞机模型.png']
EXT = {'.html','.css','.js','.json','.xml','.md','.txt','.svg'}
AIRCRAFT = re.compile(r'[^\s\"\'()<>]*aircraft[^\s\"\'()<>]*\.webp(?:\?[^\s\"\'()<>]*)?', re.I)
def main():
    assert (ROOT/NEW).exists()
    variants=[]
    for o in OLD: variants += [o, urllib.parse.quote(o)]
    new_enc=urllib.parse.quote(NEW); new_url='/'+new_enc+'?v='+VER
    st=Counter(); details=[]
    for p in ROOT.rglob('*'):
        if '.github' in p.parts or p.suffix.lower() not in EXT or not p.is_file(): continue
        s=p.read_text(encoding='utf-8',errors='replace'); orig=s; notes=[]
        s,n=re.subn(r'<source[^>]*aircraft[^>]*>','',s,flags=re.I)
        if n: st['source_removed']+=n; notes.append('removed %d source(srcset) old-webp'%n)
        s,n=re.subn(r'<link[^>]*aircraft[^>]*>','',s,flags=re.I)
        if n: st['preload_removed']+=n; notes.append('removed %d preload old-webp'%n)
        s,n=AIRCRAFT.subn(new_url,s)
        if n: st['aircraft_refs']+=n; notes.append('replaced %d aircraft-webp refs'%n)
        for v in variants:
            n=s.count(v)
            if n: st['old_refs']+=n; s=s.replace(v,new_enc); notes.append('replaced old %s x%d'%(v,n))
        s=re.sub(re.escape(new_enc)+r'\?v=[\w.-]+',new_enc+'?v='+VER,s)
        s=re.sub(re.escape(NEW)+r'\?v=[\w.-]+',NEW+'?v='+VER,s)
        s,n1=re.subn(re.escape(new_enc)+r'(?!\?v=)',new_enc+'?v='+VER,s)
        s,n2=re.subn(re.escape(NEW)+r'(?!\?v=)',NEW+'?v='+VER,s)
        if n1+n2: st['version_added']+=n1+n2; notes.append('added version x%d'%(n1+n2))
        if s!=orig:
            p.write_text(s,encoding='utf-8'); st['files']+=1
            details.append('- %s: %s'%(p.relative_to(ROOT).as_posix(),'; '.join(notes) or 'version bump '+VER))
    deleted=[]
    for o in OLD:
        f=ROOT/o
        if f.exists(): f.unlink(); deleted.append(o)
    for f in ROOT.rglob('*.webp'):
        if 'aircraft' in f.name.lower() and '.github' not in f.parts:
            deleted.append(f.relative_to(ROOT).as_posix()); f.unlink()
    remaining=total_new=brief_refs=unversioned=aircraft_left=0
    for p in ROOT.rglob('*'):
        if '.github' in p.parts or p.suffix.lower() not in EXT or not p.is_file(): continue
        t=p.read_text(encoding='utf-8',errors='replace')
        remaining+=sum(t.count(v) for v in variants)
        aircraft_left+=len(AIRCRAFT.findall(t))+t.lower().count('aircraft-china')
        c=t.count(new_enc)+t.count(NEW); total_new+=c
        if p.relative_to(ROOT).parts[0]=='briefs': brief_refs+=c
        unversioned+=len(re.findall(re.escape(new_enc)+r'(?!\?v='+VER+r')',t))+len(re.findall(re.escape(NEW)+r'(?!\?v='+VER+r')',t))
    rep=('# 国际站飞机图整改报告 plane4（2026-12-15）\n\n- 新图：/%s?v=%s（二维码下qilylean.com）\n- 全站扫描(img/source/srcset/preload/og/css/js/json)：新图引用共%d处（简报内%d处），未带plane4残留%d处\n- 移除source(srcset)旧webp：%d；移除preload旧webp：%d；替换aircraft-webp引用：%d；替换旧图名：%d；补版本号：%d\n- 改动文件：%d；删除旧文件：%s；残留旧引用：%d；残留aircraft-webp：%d\n\n## 每处改动\n%s\n'%(NEW,VER,total_new,brief_refs,unversioned,st['source_removed'],st['preload_removed'],st['aircraft_refs'],st['old_refs'],st['version_added'],st['files'],deleted,remaining,aircraft_left,'\n'.join(details)))
    (ROOT/'.github'/'plane-image-com-report.md').write_text(rep,encoding='utf-8')
    print(rep)
if __name__=='__main__': main()
