import base64, datetime, hashlib, os, re, shutil, sys, time, urllib.request
from pathlib import Path
AUDIO={"full18":"de13d0f39051","full23":"585712a3a9d3","full27":"897833224235"}
AUDIO_DIR="assets/public-media/qilylean/daily/assets/audio/2026-11-29"
MARKER="QILY-LOCATE-20261216"
PATCH='''
<!-- QILY-LOCATE-20261216 v20261216-followfix1 -->
<script>
(function(){if(window.__qilyLocate20261216)return;window.__qilyLocate20261216='20261216-followfix1';
document.documentElement.setAttribute('data-qily-lec-version','20261216-followfix1');
function vis(el){return !!(el&&el.getClientRects&&el.getClientRects().length);}
function norm(s){return (s||'').replace(/[\s|\uff5c:\uff1a\u3001\uff0c\u3002\u00b7\-\u2014()\uff08\uff09]/g,'');}
function headingFallback(){
 var heads=[].slice.call(document.querySelectorAll('article h1,article h2,main h1,main h2,h1,h2')).filter(function(h){return vis(h)&&h.textContent.trim();});
 var titleEl=document.querySelector('#qilyLecTitle,#qilyLecChapter,#qilyLecMeta,.qily-lec-title');
 var player=document.querySelector('#qilyLecFollow');var ptext='';
 if(titleEl)ptext=titleEl.textContent||'';
 if(!ptext&&player){var box=player.closest('section')||player.parentElement;if(box)ptext=box.textContent||'';}
 var m=ptext.match(/[\uff08(]\s*(\d+)\s*\/\s*\d+\s*[\uff09)]/);
 if(m&&m[1]==='1'&&heads.length)return heads[0];
 var pn=norm(ptext),best=null,bestLen=0;
 heads.forEach(function(h){var hn=norm(h.textContent);if(hn.length>=4&&pn.indexOf(hn)>=0&&hn.length>bestLen){best=h;bestLen=hn.length;}});
 if(best)return best;
 return heads[0]||document.querySelector('article,main');}
function locate(){
 var on=document.querySelector('.qily-lec-art.on,[data-lec-art].on');
 var t=vis(on)?on:headingFallback();if(!t)return;
 try{t.scrollIntoView({behavior:'smooth',block:'center'});}catch(e){t.scrollIntoView();}
 var old=t.style.outline;t.style.outline='3px solid #c9a227';
 setTimeout(function(){t.style.outline=old;},1600);}
document.addEventListener('click',function(e){
 if(!e.target.closest)return;
 if(e.target.closest('#qilyLecFollow')){setTimeout(locate,60);setTimeout(locate,650);}
 else if(e.target.closest('#qilyLecSub')){setTimeout(locate,400);setTimeout(locate,1300);}
},true);})();
</script>
'''
def fetch(url):
 last=None
 for i in range(3):
  try:
   req=urllib.request.Request(url,headers={"User-Agent":"qilylean-deploy/20261216"})
   with urllib.request.urlopen(req,timeout=60) as r:return r.read()
  except Exception as e:last=e;time.sleep(2)
 raise RuntimeError("fetch failed %s: %s"%(url,last))
def write(path,data):
 path.parent.mkdir(parents=True,exist_ok=True)
 if isinstance(data,bytes):path.write_bytes(data)
 else:path.write_text(data,encoding="utf-8")
 try:os.chmod(path,0o644)
 except Exception:pass
def patch_root(root):
 root=Path(root)
 for name,expected in AUDIO.items():
  data=fetch("https://qilylean.com/%s/%s.mp3.b64?v=%s"%(AUDIO_DIR,name,expected))
  sb=hashlib.sha256(data).hexdigest();sm=hashlib.sha256(base64.b64decode(data)).hexdigest()
  print(name,"intl-asset bytes",len(data),"sha_b64",sb[:12],"sha_mp3",sm[:12],"expected",expected,flush=True)
  assert expected in (sb[:12],sm[:12]),name
  write(root/AUDIO_DIR/(name+".mp3.b64"),data)
 lecture=[]
 for p in sorted(root.rglob("*.html")):
  if ".github" in p.parts:continue
  try:t=p.read_text(encoding="utf-8")
  except Exception:continue
  if "qilyLecFollow" not in t:continue
  rel=str(p.relative_to(root));changed=False
  print("lecture",rel,"sub","qilyLecSub" in t,flush=True)
  if MARKER not in t:
   assert "</body>" in t,rel
   t=t.replace("</body>",PATCH+"</body>",1);changed=True
  if rel=="briefs/archive/2026-11-29/index.html":
   for name,expected in AUDIO.items():
    t,n=re.subn(re.escape(name)+r"\.mp3\.b64\?v=[0-9A-Za-z]+",name+".mp3.b64?v="+expected,t)
    print("1129 src",name,"replaced",n,"v="+expected);assert n>=1,name;changed=True
  if changed:write(p,t)
  assert MARKER in t,rel
  lecture.append(rel)
 assert "briefs/archive/2026-11-29/index.html" in lecture
 assert "briefs/archive/2026-12-08/index.html" in lecture
 print("LECTURE_PAGES",len(lecture))
 for rel in lecture:print("PAGE",rel)
def extra_fixes(root):
 root=Path(root);exts={'.html','.svg','.js','.json','.txt','.md','.xml'}
 total=0;deleted=0;other=[]
 for p in sorted(root.rglob('*')):
  if not p.is_file() or p.suffix.lower() not in exts or '.github' in p.parts:continue
  if 'deploy-20261216' in p.name:continue
  try:t=p.read_text(encoding='utf-8')
  except Exception:continue
  c=t.count('培训讲师')
  if not c:continue
  rel=str(p.relative_to(root));total+=c;print('TEACHER_FOUND',rel,c,flush=True)
  if rel.startswith('archive/reference/training/2026-08-08/') or rel=='assets/public-media/qilylean/daily/assets/images/training-2026-08-08.svg':
   lines=t.splitlines(True);kept=[ln for ln in lines if '培训讲师' not in ln];deleted+=c
   if len(kept)==len(lines):write(p,re.sub(r'<[^>]*>[^<]*培训讲师[^<]*</[^>]*>','',t))
   else:write(p,''.join(kept))
   print('TEACHER_DELETED',rel,c,flush=True)
  else:other.append((rel,c))
 print('TEACHER_TOTAL',total,'DELETED',deleted,'OTHER',other,flush=True)
 svg=root/'assets/public-media/qilylean/daily/assets/images/training-2026-08-08.svg'
 page=root/'archive/reference/training/2026-08-08/index.html'
 if svg.is_file() and page.is_file():
  ver=hashlib.sha256(svg.read_bytes()).hexdigest()[:16];t=page.read_text(encoding='utf-8')
  t,n=re.subn(r'training-2026-08-08\.svg\?v=[0-9A-Za-z]+','training-2026-08-08.svg?v='+ver,t)
  print('TRAINING_SVG_VER',ver,'refs',n,flush=True)
  if n:write(page,t)
 for rel in ['briefs/archive/2021-11-12/index.html','briefs/archive/2022-01-13/index.html']:
  p=root/rel
  if not p.is_file():print('5M2E_PAGE_MISSING',rel,flush=True);continue
  t=p.read_text(encoding='utf-8');orig=t
  a=t.count('按5M2E测分层');b=t.count('按人机料法环测分层')
  t=t.replace('按5M2E测分层','按5M2E分层').replace('按人机料法环测分层','按5M2E分层')
  print('5M2E_FIX',rel,a,b,'now',t.count('按5M2E分层'),flush=True)
  if t!=orig:write(p,t)
def verify_text(text,label):
 for name,expected in AUDIO.items():assert (name+".mp3.b64?v="+expected) in text,label+" missing "+name
 print(label,"1129 src OK")
def switch_link(base,name,target,stamp):
 tmp=base/(name+".tmp."+stamp)
 if tmp.is_symlink() or tmp.exists():tmp.unlink()
 os.symlink(str(target),str(tmp));os.replace(str(tmp),str(base/name))
def main():
 mode=sys.argv[1] if len(sys.argv)>1 else 'intl'
 if mode=='intl':
  extra_fixes(Path('.'));print('INTL_EXTRA_OK')
 elif mode=='cn':
  base=Path('/var/www/qilylean-cn');current=Path(os.path.realpath(str(base/'current')))
  stamp=datetime.datetime.now().strftime('%H%M%S')
  release_name='QL-CN-20261216-yanshou-followfix-'+stamp;release=base/'releases'/release_name
  assert current.is_dir() and not release.exists()
  print('PREVIOUS',current,flush=True);print('RELEASE',release_name,flush=True)
  shutil.copytree(str(current),str(release),symlinks=True)
  patch_root(release);extra_fixes(release)
  verify_text((release/'briefs/archive/2026-11-29/index.html').read_text(encoding='utf-8'),'cn-release')
  assert MARKER in (release/'briefs/archive/2026-12-08/index.html').read_text(encoding='utf-8')
  switch_link(base,'previous',current,stamp);switch_link(base,'current',release,stamp)
  print('CURRENT_NOW',os.path.realpath(str(base/'current')))
  print('PREVIOUS_NOW',os.path.realpath(str(base/'previous')))
  try:
   html=fetch('https://qilylean.cn/briefs/archive/2026-11-29/?v=20261216'+stamp).decode('utf-8','replace')
   verify_text(html,'cn-live')
   html2=fetch('https://qilylean.cn/briefs/archive/2026-12-08/?v=20261216'+stamp).decode('utf-8','replace')
   assert MARKER in html2
   print('CN_LIVE_OK',MARKER)
  except Exception as e:
   print('CN verify failed rolling back',e);switch_link(base,'current',current,stamp+'r');raise
  print('CN_OK',release_name,'rollback_to',current.name)
 else:raise SystemExit('mode intl|cn')
if __name__=='__main__':main()
