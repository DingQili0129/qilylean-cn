import pathlib
root=pathlib.Path('.')
old='var startP=idx<=0?0:(ch.cum[idx-1]||0);'
new='var startP=(ch.cum[idx]||0);'
lines=['# fix5 report']
patched=[]
for p in sorted(root.rglob('index.html')):
 if '.git' in p.parts: continue
 s=p.read_text(errors='ignore')
 if old in s:
  p.write_text(s.replace(old,new).replace('字幕：点一下定位到原文段落','字幕：点一句跳到该句并定位原文'))
  patched.append(str(p))
lines.append('patched_pages=%d'%len(patched))
lines+=patched
for rel in ['cn-deploy-20261215.txt','assets/public-media/qilylean/daily/assets/audio/2026-12-08/full07b.mp3.b64']:
 f=root/rel
 if f.exists():
  f.unlink(); lines.append('deleted_staging='+rel)
 else:
  lines.append('staging_absent='+rel)
pathlib.Path('.github/remediation-20261215-fix5-report.md').write_text(chr(10).join(lines)+chr(10))
print(chr(10).join(lines))
