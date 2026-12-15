import pathlib, re
from urllib.parse import quote
ROOT=pathlib.Path('.')
NEW='国际站飞机模型.png'
VER='20261215-plane4'
NEW_ENC=quote(NEW)
NEW_URL='/'+NEW_ENC+'?v='+VER
EXTS={'.html','.css','.js','.json','.xml','.md','.txt','.svg'}
OLD=['8d9c6c6170ce0232856763f2dc8aedaa.png','飞机模型中国站.png','飞机模型国际站.png','20261215155501_13.png','中国站飞机模型.png']
MARKERS=('aircraft','飞机模型','20261215-plane','8d9c6c6170','20261215155501',NEW_ENC[:12])
details=[]; changed=[]; removed_source=0; removed_link=0; webp_replaced=0; old_replaced=0; versioned=0
for p in ROOT.rglob('*'):
    if '.github' in p.parts or not p.is_file() or p.suffix.lower() not in EXTS: continue
    try: s=p.read_text(encoding='utf-8')
    except Exception: continue
    low=s.lower()
    if not any(m.lower() in low for m in MARKERS): continue
    orig=s; notes=[]
    if 'aircraft' in low:
        s,n=re.subn(r'<source\b[^>]{0,2000}?aircraft[^>]{0,2000}?>','',s,flags=re.I)
        if n: removed_source+=n; notes.append(f'移除source/srcset旧webp标签{n}处')
        s,n=re.subn(r'<link\b[^>]{0,2000}?aircraft[^>]{0,2000}?\.webp[^>]{0,500}?>','',s,flags=re.I)
        if n: removed_link+=n; notes.append(f'移除preload旧webp标签{n}处')
        s,n=re.subn(r"[^\s\"'<>]{0,160}?aircraft[^\s\"'<>]{0,160}?\.webp(?:\?[^\s\"'<>]*)?",NEW_URL,s,flags=re.I)
        if n: webp_replaced+=n; notes.append(f'aircraft旧webp引用改为新图plane4共{n}处')
    for old in OLD:
        for variant in {old,quote(old)}:
            if variant in s:
                s,n=re.subn(r'/?[^\s\"\'<>]{0,120}?'+re.escape(variant)+r'(?:\?v=[^\s\"\'<>]*)?',NEW_URL,s)
                if n: old_replaced+=n; notes.append(f'旧图名{old}改为新图plane4共{n}处')
    for name in {NEW,NEW_ENC}:
        if name in s:
            s,n=re.subn(re.escape(name)+r'\?v=[^\s\"\'<>]*',name+'?v='+VER,s)
            if n: versioned+=n
            s,n=re.subn(re.escape(name)+r'(?!\?v=)',name+'?v='+VER,s)
            if n: versioned+=n; notes.append(f'新图补plane4版本号{n}处')
    if s!=orig:
        p.write_text(s,encoding='utf-8'); changed.append(str(p)); details.append(f"- {p}: {'；'.join(notes) if notes else '版本号统一plane4'}")
deleted=[]
for name in OLD:
    q=ROOT/name
    if q.exists(): q.unlink(); deleted.append(name)
for q in list(ROOT.rglob('*aircraft*.webp')):
    if q.is_file(): q.unlink(); deleted.append(str(q))
total=0; brief=0; nover=0; old_left=[]; webp_left=[]
for p in ROOT.rglob('*'):
    if '.github' in p.parts or not p.is_file() or p.suffix.lower() not in EXTS: continue
    try: s=p.read_text(encoding='utf-8')
    except Exception: continue
    low=s.lower()
    if not any(m.lower() in low for m in MARKERS): continue
    c=s.count(NEW)+s.count(NEW_ENC); total+=c
    if str(p).startswith('briefs/'): brief+=c
    nover+=len(re.findall(re.escape(NEW)+r'(?!\?v='+VER+r')',s))+len(re.findall(re.escape(NEW_ENC)+r'(?!\?v='+VER+r')',s))
    if any(o in s or quote(o) in s for o in OLD): old_left.append(str(p))
    if re.search(r'aircraft[^\s\"\'<>]{0,160}?\.webp',s,re.I): webp_left.append(str(p))
report=['# 国际站飞机图plane4整改报告','',f'- 新图引用总数: {total}',f'- 简报内新图引用: {brief}',f'- 未带plane4残留: {nover}',f'- 移除source(srcset)旧webp标签: {removed_source}',f'- 移除preload旧webp标签: {removed_link}',f'- aircraft旧webp引用替换: {webp_replaced}',f'- 旧图名替换: {old_replaced}',f'- 版本号统一/补齐: {versioned}',f'- 改动文件数: {len(changed)}',f"- 删除旧文件: {', '.join(deleted) if deleted else '无'}",f"- 残留旧引用文件: {', '.join(old_left) if old_left else '无'}",f"- 残留aircraft-webp文件: {', '.join(webp_left) if webp_left else '无'}",'','## 每处改动']+details+['','注: 未改飞机图本身，未裁切，未降质量；闭环等Hunter本人确认。']
pathlib.Path('.github/plane-image-com-report.md').write_text('\n'.join(report)+'\n',encoding='utf-8')
print('\n'.join(report))
