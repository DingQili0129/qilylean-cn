# -*- coding: utf-8 -*-
import base64, datetime, hashlib, os, re, shutil, sys, time, urllib.request
from pathlib import Path
AUDIO={"full18":(["full18.mp3.b64.part00","full18.mp3.b64.part01"],"de13d0f39051"),"full23":(["full23.mp3.b64.part00"],"585712a3a9d3"),"full27":(["full27.mp3.b64.part00"],"897833224235")}
RELAY="https://raw.githubusercontent.com/DingQili0129/qilylean-cn/deploy-relay-20261211/relay-20261216/"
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
   headers={"User-Agent":"qilylean-deploy/20261216"}
   token=os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
   if token and "github" in url:headers["Authorization"]="Bearer "+token
   req=urllib.request.Request(url,headers=headers)
   with urllib.request.urlopen(req,timeout=60) as r:return r.read()
  except Exception as e:last=e;time.sleep(2)
 raise RuntimeError("fetch failed %s: %s"%(url,last))
def get_audio():
 out={}
 bases=[Path(os.environ.get("RELAY_DIR",".relay/relay-20261216")),Path("relay-20261216"),Path("/tmp/relay-20261216")]
 for name,(parts,expected) in AUDIO.items():
  data=None;src=""
  for base in bases:
   if all((base/p).is_file() for p in parts):
    data=b"".join((base/p).read_bytes() for p in parts);src="local:"+str(base);break
  if data is None:
   try:
    data=b"".join(fetch(RELAY+p) for p in parts);src="relay"
   except Exception as e:
    print("relay failed fallback intl",name,e)
    data=fetch("https://qilylean.com/%s/%s.mp3.b64?v=%s"%(AUDIO_DIR,name,expected));src="intl-asset"
  sb=hashlib.sha256(data).hexdigest();sm=hashlib.sha256(base64.b64decode(data)).hexdigest()
  print(name,src,"bytes",len(data),"sha_b64",sb[:12],"sha_mp3",sm[:12],"expected",expected)
  assert expected in (sb[:12],sm[:12]),"sha mismatch "+name
  out[name]=data
 return out
def write(path,data):
 path.parent.mkdir(parents=True,exist_ok=True)
 if isinstance(data,bytes):path.write_bytes(data)
 else:path.write_text(data,encoding="utf-8")
 try:os.chmod(path,0o644)
 except Exception:pass
def patch_root(root):
 root=Path(root);audio=get_audio()
 for name,data in audio.items():write(root/AUDIO_DIR/(name+".mp3.b64"),data)
 lecture=[]
 for p in sorted(root.rglob("*.html")):
  if ".github" in p.parts or ".relay" in p.parts:continue
  try:t=p.read_text(encoding="utf-8")
  except Exception:continue
  if "qilyLecFollow" not in t:continue
  rel=str(p.relative_to(root));changed=False
  print("lecture",rel,"sub","qilyLecSub" in t,"sub_handler",("lecSubIdx" in t or ("subBox" in t and "addEventListener" in t)),"follow_handler",("followBtn" in t))
  if MARKER not in t:
   assert "</body>" in t,rel
   t=t.replace("</body>",PATCH+"</body>",1);changed=True
  if rel=="briefs/archive/2026-11-29/index.html":
   for name,(_parts,expected) in AUDIO.items():
    t,n=re.subn(re.escape(name)+r"\.mp3\.b64\?v=[0-9A-Za-z]+",name+".mp3.b64?v="+expected,t)
    print("1129 src",name,"replaced",n,"v="+expected);assert n>=1,name;changed=True
  if changed:write(p,t)
  assert MARKER in t,rel
  lecture.append(rel)
 assert "briefs/archive/2026-11-29/index.html" in lecture
 assert "briefs/archive/2026-12-08/index.html" in lecture
 print("LECTURE_PAGES",len(lecture))
 for rel in lecture:print("PAGE",rel)
 return lecture
def verify_text(text,label):
 for name,(_p,expected) in AUDIO.items():assert (name+".mp3.b64?v="+expected) in text,label+" missing "+name
 print(label,"1129 src OK")
def main():
 mode=sys.argv[1] if len(sys.argv)>1 else "intl"
 if mode=="intl":
  patch_root(Path("."))
  verify_text(Path("briefs/archive/2026-11-29/index.html").read_text(encoding="utf-8"),"intl")
  print("INTL_OK")
 elif mode=="cn":
  base=Path("/var/www/qilylean.cn");current=Path(os.path.realpath(str(base/"current")))
  stamp=datetime.datetime.now().strftime("%H%M%S")
  release_name="QL-CN-20261216-yanshou-followfix-"+stamp;release=base/"releases"/release_name
  assert current.is_dir(),current;assert not release.exists(),release
  print("PREVIOUS",current);print("RELEASE",release_name)
  shutil.copytree(str(current),str(release),symlinks=True)
  patch_root(release)
  verify_text((release/"briefs/archive/2026-11-29/index.html").read_text(encoding="utf-8"),"cn-release")
  assert MARKER in (release/"briefs/archive/2026-12-08/index.html").read_text(encoding="utf-8")
  tmp=base/("current.tmp."+stamp)
  if tmp.is_symlink() or tmp.exists():tmp.unlink()
  os.symlink(str(release),str(tmp));os.replace(str(tmp),str(base/"current"))
  print("CURRENT_NOW",os.path.realpath(str(base/"current")))
  try:
   html=fetch("https://qilylean.cn/briefs/archive/2026-11-29/?v=20261216"+stamp).decode("utf-8","replace")
   verify_text(html,"cn-live")
   html2=fetch("https://qilylean.cn/briefs/archive/2026-12-08/?v=20261216"+stamp).decode("utf-8","replace")
   assert MARKER in html2,"cn-live 1208 marker missing"
   print("CN_LIVE_OK",MARKER)
  except Exception as e:
   print("CN verify failed rolling back",e)
   tmp2=base/("current.rollback."+stamp)
   if tmp2.is_symlink() or tmp2.exists():tmp2.unlink()
   os.symlink(str(current),str(tmp2));os.replace(str(tmp2),str(base/"current"));raise
  print("CN_OK",release_name,"rollback_to",current.name)
 else:raise SystemExit("mode intl|cn")
if __name__=="__main__":main()
