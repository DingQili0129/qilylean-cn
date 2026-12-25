#!/usr/bin/env python3
"""Read-only QilyLean international release gate. Never edits or deploys."""
import argparse,json,re,sys,xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit,unquote

def gate(root):
 errors=[]
 def require(ok,description):
  print(('PASS: ' if ok else 'FAIL: ')+description)
  if not ok:errors.append(description)
 def read(path):
  try:return (root/path).read_text(encoding='utf-8')
  except (OSError,UnicodeError):return ''
 try: base=json.loads(read('.github/guards/international-accepted-baseline.json'))
 except (ValueError,KeyError):
  print('FAIL: accepted baseline manifest missing or invalid');return 1
 required=['index.html','404.html','CNAME','robots.txt','sitemap.xml','qilylean/site-data.json','briefs/index.html','knowledge/index.html','archive/knowledge/terminology/index.html','archive/profile/tools/index.html','archive/profile/capabilities/index.html','assets/qily-com-content-action-v1.css','QilyLean-Flight-V2-Web.mp4']
 for p in required:require((root/p).is_file(),'required file '+p)
 require(read('CNAME').strip()=='qilylean.com','production domain is qilylean.com')
 home=read('index.html');require('让专业被看见，让经验成为可复用的' in home and 'qily-project-stack' in home and 'qily-home-collaboration' in home and 'QilyLean-Flight-V2-Web.mp4' in home,'approved international homepage components and aircraft source')
 require(bool(re.search(r'<link\b[^>]*rel=["\']canonical["\'][^>]*href=["\']https://qilylean\.com/["\']',home,re.I)),'international homepage canonical')
 require('湘ICP备2026041143号-1' not in home and '湘公网安备43020002000443号' not in home,'China-only filing not present on international homepage')
 require('不提供商业撮合' in home and '不收取任何费用' in home,'noncommercial knowledge sharing statement')
 try:
  loc=[e.text.strip() for e in ET.fromstring(read('sitemap.xml')).iter() if e.tag.rsplit('}',1)[-1]=='loc' and e.text]
 except (ET.ParseError,AttributeError):loc=[]
 urls=set(loc)
 require(len(loc)==len(urls) and len(urls)>=base['minimum_routes'],f'unique sitemap routes {len(urls)} >= {base["minimum_routes"]}')
 require(all(urlsplit(u).scheme=='https' and urlsplit(u).hostname=='qilylean.com' for u in urls),'all sitemap routes stay on international domain')
 missing=sorted(set(base['approved_routes'])-urls);require(not missing,f'no accepted routes lost ({len(missing)} absent; {missing[:3]})')
 def relpath(u):
  s=unquote(urlsplit(u).path).lstrip('/');return s+'index.html' if not s or s.endswith('/') else s
 missing_files=[relpath(u) for u in urls if not (root/relpath(u)).is_file()]
 require(not missing_files,f'sitemap destination files present ({len(missing_files)} missing; {missing_files[:3]})')
 html_count=sum(1 for p in root.rglob('*.html') if not any(x.startswith('.') for x in p.relative_to(root).parts))
 require(html_count>=base['minimum_html_files'],f'HTML files {html_count} >= {base["minimum_html_files"]}')
 briefs={u for u in urls if re.search(r'/briefs/archive/\d{4}-\d{2}-\d{2}/$',u)}
 terms=set(re.findall(r'data-term-slug\s*=\s*["\']([^"\']+)["\']',read('archive/knowledge/terminology/index.html')))
 try:
  sd=json.loads(read('qilylean/site-data.json'));nbrief=sd['briefings']['count'];nterm=sd['terminology']['count'];latest=sd['briefings']['latest']['url']
 except (ValueError,KeyError,TypeError):nbrief=nterm=-1;latest=''
 require(len(briefs)>=base['minimum_briefs'] and nbrief==len(briefs),f'brief directory and site data agree ({len(briefs)}/{nbrief})')
 require(len(terms)>=base['minimum_terms'] and nterm==len(terms),f'term dictionary and site data agree ({len(terms)}/{nterm})')
 require(bool(latest) and 'https://qilylean.com'+latest in briefs and latest in home and latest in read('briefs/index.html') and latest in read('knowledge/index.html'),'latest approved briefing is linked across indices')
 css=read('assets/qily-com-content-action-v1.css')
 require('COM interaction stability gate' in css and 'transform:none!important;translate:none!important;scale:none!important;rotate:none!important' in css and 'Seven-entry improvement-method TOC' in css and 'Stable ancestor hitboxes' in css,'stable button hit target and compact TOC rules retained')
 exemptions={'ai.html','archive/global-knowledge/terminology/index.html','archive/reference/gbt2828/index.html','archive/global-knowledge/view/index.html','baidu_verify_codeva-Bp0VGliFcp.html','googleb7a991efbed3aa8a.html'}
 omitted=[]
 for p in root.rglob('*.html'):
  rel=p.relative_to(root).as_posix()
  if rel in exemptions or any(part.startswith('.') for part in p.relative_to(root).parts):continue
  if 'qily-com-content-action-v1.css' not in read(rel):omitted.append(rel)
 require(not omitted,f'all non-redirect HTML uses universal feedback ({len(omitted)} omitted; {omitted[:3]})')
 require('qilyComUniversalFeedback' in css and '--qily-feedback-sway' in css,'universal non-geometric interaction feedback retained')
 active={p.name for p in (root/'.github/workflows').glob('*.y*ml')}
 unexpected=sorted(active-set(base['allowed_workflows']));require(not unexpected,'no historical or unreviewed workflow reactivated: '+str(unexpected))
 print(f'{"FAIL" if errors else "PASS"}: {len(errors)} guard errors; no files modified')
 return bool(errors)
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[2]);sys.exit(gate(parser.parse_args().root))
