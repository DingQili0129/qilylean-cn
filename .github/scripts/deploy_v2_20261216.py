import base64,datetime,hashlib,os,re,shutil,sys,time,urllib.request
from pathlib import Path
# page, segment, sha12, relay prefix
SEG=[('briefs/archive/2026-11-29/index.html','full18','de13d0f39051',None),('briefs/archive/2026-11-29/index.html','full23','585712a3a9d3',None),('briefs/archive/2026-11-29/index.html','full27','897833224235',None),('briefs/archive/2026-08-25/index.html','full08','8cf792d7e4c8','0825-full08'),('briefs/archive/2026-08-25/index.html','full10','be1cb73888b3','0825-full10'),('briefs/archive/2026-09-23/index.html','full08','3eacf46fc31f','0923-full08'),('briefs/archive/2026-09-23/index.html','full09','232db8f8d282','0923-full09'),('briefs/archive/2026-11-08/index.html','full04','9eb1a570538e','1108-full04'),('briefs/archive/2026-11-29/index.html','full14a','306d3b666f18','1129-full14a'),('briefs/archive/2026-11-29/index.html','full20','808b4bcc1a24','1129-full20')]
PATCH='''
<!-- QILY-LOCATE-20261216 v20261216-followfix2 -->
<style id="qily-lec-v2-css">
#qilyLecSub{height:auto!important;max-height:none!important;overflow:visible!important}
#qilyLecSub .s-prev,#qilyLecSub .s-cur,#qilyLecSub .s-next{display:block!important;white-space:normal!important;overflow:visible!important;text-overflow:clip!important;-webkit-line-clamp:unset!important;line-clamp:unset!important;word-break:break-word;line-height:1.55;max-height:none!important;height:auto!important}
#qilyLecSub .s-prev{opacity:.55;font-size:13px}
.lec-art-sen.qily-v2-on{background:linear-gradient(transparent 55%,rgba(255,233,168,.95) 55%)!important;outline:1px solid rgba(201,162,39,.45)}
</style>
<script>
(function(){if(window.__qilyLocateV2)return;window.__qilyLocateV2='20261216-followfix2';
document.documentElement.setAttribute('data-qily-lec-version','20261216-followfix2');
function $(id){return document.getElementById(id)}
function norm(s){return (s||'').replace(/[^\u4e00-\u9fa5a-zA-Z0-9]/g,'')}
function ensurePrev(){var cur=$('qilyLecSubCur');if(!cur||$('qilyLecSubPrev'))return;var d=document.createElement('div');d.className='s-prev';d.id='qilyLecSubPrev';d.setAttribute('role','button');cur.parentNode.insertBefore(d,cur);}
function chapter(){try{return (window.CHAPTERS||[])[window.current||0]}catch(e){return null}}
function sentIdx(){try{return window.lastSubIdx||0}catch(e){return 0}}
function syncPrev(){ensurePrev();var ch=chapter(),i=sentIdx(),p=$('qilyLecSubPrev');if(p&&ch&&ch.sentences)p.textContent=i>0?ch.sentences[i-1]:'';}
function bestSpan(){
 var on=document.querySelector('.lec-art-sen.on');if(on)return on;
 var ch=chapter(),i=sentIdx();if(!ch||!ch.sentences||!ch.sentences[i])return null;
 var key=norm(ch.sentences[i]);if(key.length<4)return null;
 var spans=[].slice.call(document.querySelectorAll('.lec-art-sen'));var best=null,bs=0;
 spans.forEach(function(sp){var t=norm(sp.textContent);var s=0;for(var n=Math.min(14,key.length);n>=4;n--){if(t.indexOf(key.slice(0,n))>=0){s=n;break}}if(s>bs){bs=s;best=sp}});
 return bs>=4?best:null;}
function headingFallback(){var ch=chapter();var heads=[].slice.call(document.querySelectorAll('article h1,article h2,main h1,main h2,h1,h2')).filter(function(h){return h.getClientRects().length&&h.textContent.trim()});
 if(ch&&ch.anchor){var a=document.getElementById(ch.anchor);if(a)return a}
 if(ch&&ch.title){var tn=norm(ch.title);for(var i=0;i<heads.length;i++){if(tn.indexOf(norm(heads[i].textContent))>=0)return heads[i]}}
 return heads[0]||document.querySelector('article,main');}
function locate(){
 syncPrev();var t=bestSpan();
 document.querySelectorAll('.lec-art-sen.qily-v2-on').forEach(function(x){if(x!==t)x.classList.remove('qily-v2-on')});
 if(t)t.classList.add('qily-v2-on');else t=headingFallback();
 if(!t)return;
 var r=t.getBoundingClientRect();
 if(r.top<90||r.bottom>window.innerHeight-300){try{t.scrollIntoView({behavior:'smooth',block:'center'})}catch(e){t.scrollIntoView()}}
}
function followOn(){var b=$('qilyLecFollowBtn');return !b||b.getAttribute('aria-pressed')!=='false'}
var lastKey='';
setInterval(function(){var a=$('qilyLecAudio');syncPrev();
 var key=(window.current||0)+':'+sentIdx();
 if(a&&!a.paused&&followOn()&&key!==lastKey){lastKey=key;setTimeout(locate,80)}},500);
document.addEventListener('click',function(e){
 if(!e.target.closest)return;
 if(e.target.closest('#qilyLecFollowBtn')){setTimeout(locate,80);setTimeout(locate,700)}
 else if(e.target.closest('#qilyLecSub')){setTimeout(locate,450);setTimeout(locate,1400)}
},true);
ensurePrev();syncPrev();})();
</script>
'''
def fetch(url):
 last=None
 for i in range(3):
  try:
   req=urllib.request.Request(url,headers={'User-Agent':'qilylean-deploy/20261216'})
   with urllib.request.urlopen(req,timeout=60) as r:return r.read()
  except Exception as e:last=e;time.sleep(2)
 raise RuntimeError('fetch %s %s'%(url,last))
def write(p,data):
 p.parent.mkdir(parents=True,exist_ok=True)
 if isinstance(data,bytes):p.write_bytes(data)
 else:p.write_text(data,encoding='utf-8')
 try:os.chmod(p,0o644)
 except Exception:pass
def audio_data(relay_dir,prefix,page,seg,sha,srcpath=None):
 if prefix and relay_dir:
  parts=sorted(Path(relay_dir).glob(prefix+'.part*'))
  if parts:
   data=b''.join(p.read_bytes() for p in parts);src='relay:'+','.join(p.name for p in parts)
   sb=hashlib.sha256(data).hexdigest()[:12]
   print(seg,src,'sha_b64',sb,'expected',sha,flush=True);assert sb==sha,seg;return data
 # fallback: intl live asset, path derived from page date dir
 rel=srcpath.lstrip('/') if srcpath and srcpath.startswith('/') else (page.rsplit('/',1)[0]+'/'+srcpath if srcpath else '')
 url='https://qilylean.com/'+rel+'?v='+sha
 data=fetch(url);sb=hashlib.sha256(data).hexdigest()[:12]
 print(seg,'intl-asset',url,'sha_b64',sb,'expected',sha,flush=True);assert sb==sha,seg;return data
def patch_root(root,relay_dir=None):
 root=Path(root)
 # audio segments: derive target path from existing src in page
 for page,seg,sha,prefix in SEG:
  p=root/page;t=p.read_text(encoding='utf-8')
  m=re.search(r'((?:/assets/|assets/)[^"\' ]*?/'+re.escape(seg)+r'\.mp3\.b64)(?:\?v=[0-9A-Za-z]+)?',t)
  assert m,(page,seg)
  data=audio_data(relay_dir,prefix,page,seg,sha,m.group(1))
  write((root/m.group(1).lstrip('/')) if m.group(1).startswith('/') else (p.parent/m.group(1)),data)
  t,n=re.subn(re.escape(seg)+r'\.mp3\.b64(?:\?v=[0-9A-Za-z]+)?',seg+'.mp3.b64?v='+sha,t)
  print('SRC',page,seg,'replaced',n,'v='+sha,flush=True);assert n>=1
  write(p,t)
 # 1129 segment rename step fields only
 p=root/'briefs/archive/2026-11-29/index.html';t=p.read_text(encoding='utf-8')
 for old,new in [('step:"三·产品工业化（上）"','step:"三·量产工程（上）"'),('step:"三·产品工业化（下）"','step:"三·量产工程（下）"')]:
  print('RENAME',old,t.count(old),'->',new,flush=True);t=t.replace(old,new)
 write(p,t)
 # lecture pages player v2
 lecture=[]
 for p in sorted(root.rglob('*.html')):
  if '.github' in p.parts:continue
  try:t=p.read_text(encoding='utf-8')
  except Exception:continue
  if 'qilyLecFollowBtn' not in t and 'qilyLecFollow' not in t:continue
  rel=str(p.relative_to(root))
  t=re.sub(r'<!-- QILY-LOCATE-20261216.*?<!-- /QILY-LOCATE-20261216 -->','',t,flags=re.S)
  t=re.sub(r'<!-- QILY-LOCATE-20261216 v20261216-followfix1 -->\s*<script>.*?</script>\s*','',t,flags=re.S)
  if 'followfix2' not in t:
   assert '</body>' in t,rel
   t=t.replace('</body>',PATCH+'</body>',1)
  write(p,t);lecture.append(rel);print('lecture',rel,'sub','qilyLecSub' in t,flush=True)
 print('LECTURE_PAGES',len(lecture))
 for rel in lecture:print('PAGE',rel)
 assert len(lecture)>=13,lecture
def extra_fixes(root):
 root=Path(root);exts={'.html','.svg','.js','.json','.txt','.md','.xml'};total=0;deleted=0;other=[]
 for p in sorted(root.rglob('*')):
  if not p.is_file() or p.suffix.lower() not in exts or '.github' in p.parts or 'deploy-20261216' in p.name:continue
  try:t=p.read_text(encoding='utf-8')
  except Exception:continue
  c=t.count('培训讲师')
  if not c:continue
  rel=str(p.relative_to(root));total+=c;print('TEACHER_FOUND',rel,c,flush=True)
  if rel.startswith('archive/reference/training/2026-08-08/') or rel.endswith('training-2026-08-08.svg'):
   lines=t.splitlines(True);kept=[ln for ln in lines if '培训讲师' not in ln];deleted+=c
   write(p,''.join(kept) if len(kept)!=len(lines) else re.sub(r'<[^>]*>[^<]*培训讲师[^<]*</[^>]*>','',t))
   print('TEACHER_DELETED',rel,c,flush=True)
  else:other.append((rel,c))
 print('TEACHER_TOTAL',total,'DELETED',deleted,'OTHER',other,flush=True)
 svg=root/'assets/public-media/qilylean/assets/training-2026-08-08.svg';page=root/'archive/reference/training/2026-08-08/index.html'
 if svg.is_file() and page.is_file():
  ver=hashlib.sha256(svg.read_bytes()).hexdigest()[:16];t=page.read_text(encoding='utf-8')
  t,n=re.subn(r'training-2026-08-08\.svg\?v=[0-9A-Za-z]+','training-2026-08-08.svg?v='+ver,t)
  print('TRAINING_SVG_VER',ver,'refs',n,flush=True)
  if n:write(page,t)
 for rel in ['briefs/archive/2021-11-12/index.html','briefs/archive/2022-01-13/index.html']:
  p=root/rel
  if not p.is_file():print('5M2E_MISSING',rel);continue
  t=p.read_text(encoding='utf-8');orig=t;a=t.count('按5M2E测分层');b=t.count('按人机料法环测分层')
  t=t.replace('按5M2E测分层','按5M2E分层').replace('按人机料法环测分层','按5M2E分层')
  print('5M2E_FIX',rel,a,b,'now',t.count('按5M2E分层'),flush=True)
  if t!=orig:write(p,t)
def verify(root):
 root=Path(root)
 for page,seg,sha,_ in SEG:
  t=(root/page).read_text(encoding='utf-8');assert seg+'.mp3.b64?v='+sha in t,(page,seg)
 t=(root/'briefs/archive/2026-11-29/index.html').read_text(encoding='utf-8')
 assert '三·量产工程（上）' in t
 assert 'followfix2' in (root/'briefs/archive/2026-12-08/index.html').read_text(encoding='utf-8')
 print('VERIFY_OK')
def switch_link(base,name,target,stamp):
 tmp=base/(name+'.tmp.'+stamp)
 if tmp.is_symlink() or tmp.exists():tmp.unlink()
 os.symlink(str(target),str(tmp));os.replace(str(tmp),str(base/name))
def main():
 mode=sys.argv[1] if len(sys.argv)>1 else 'intl'
 relay=os.environ.get('RELAY_DIR')
 if mode=='intl':
  patch_root(Path('.'),relay);extra_fixes(Path('.'));verify(Path('.'));print('INTL_OK')
 elif mode=='cn':
  base=Path('/var/www/qilylean-cn');current=Path(os.path.realpath(str(base/'current')))
  stamp=datetime.datetime.now().strftime('%H%M%S');name='QL-CN-20261216-playerv2-'+stamp;release=base/'releases'/name
  assert current.is_dir() and not release.exists()
  print('PREVIOUS',current,flush=True);print('RELEASE',name,flush=True)
  shutil.copytree(str(current),str(release),symlinks=True)
  patch_root(release,None);extra_fixes(release);verify(release)
  switch_link(base,'previous',current,stamp);switch_link(base,'current',release,stamp)
  print('CURRENT_NOW',os.path.realpath(str(base/'current')));print('PREVIOUS_NOW',os.path.realpath(str(base/'previous')))
  try:
   html=fetch('https://qilylean.cn/briefs/archive/2026-11-29/?v=20261216'+stamp).decode('utf-8','replace')
   assert 'full18.mp3.b64?v=de13d0f39051' in html and '三·量产工程（上）' in html
   html2=fetch('https://qilylean.cn/briefs/archive/2026-12-08/?v=20261216'+stamp).decode('utf-8','replace')
   assert 'followfix2' in html2;print('CN_LIVE_OK')
  except Exception as e:
   print('CN verify failed rolling back',e);switch_link(base,'current',current,stamp+'r');raise
  print('CN_OK',name,'rollback_to',current.name)
 else:raise SystemExit('mode intl|cn')
if __name__=='__main__':main()
