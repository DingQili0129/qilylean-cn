#!/usr/bin/env python3
"""Read-only browser QA on a checked-out static site, not the production host."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT)))
Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}'
errors=[]
def require(ok,msg):
    print(('PASS: ' if ok else 'FAIL: ')+msg,flush=True)
    if not ok: errors.append(msg)
def hover_check(page,selector,label,edge=True,caption=False):
    loc=page.locator(selector).first
    if not loc.count() or not loc.is_visible():
        require(False,'missing visible '+label);return
    loc.scroll_into_view_if_needed();page.mouse.move(4,4);page.wait_for_timeout(250)
    box=loc.bounding_box(); y=box['y']+box['height']-2 if edge else box['y']+box['height']/2
    x=box['x']+box['width']/2
    if not 0 <= y < page.viewport_size['height']:
        y=box['y']+min(box['height']/2,36)
    page.mouse.move(x,y)
    samples=[]
    for n in range(13):
        samples.append(loc.evaluate('''(e, p)=>{let r=e.getBoundingClientRect(),s=getComputedStyle(e),at=document.elementFromPoint(p.x,p.y),caption=e.querySelector('figcaption');return{hover:e.matches(':hover'),hit:!!at&&(e===at||e.contains(at)),x:r.x,y:r.y,w:r.width,h:r.height,anim:s.animationName,shadow:s.getPropertyValue('--qily-feedback-sway').trim(),color:s.color,bg:s.backgroundColor,caption:caption?getComputedStyle(caption).backgroundColor:null}}''',{'x':x,'y':y}))
        page.wait_for_timeout(50)
    stable=all(s['hover'] and s['hit'] and abs(s['x']-box['x'])<0.5 and abs(s['y']-box['y'])<0.5 and abs(s['w']-box['width'])<0.5 and abs(s['h']-box['height'])<0.5 for s in samples)
    require(stable,label+' hit area does not move (13 samples)')
    last=samples[-1];require(last['bg']=='rgb(255, 227, 155)' and last['color']=='rgb(18, 52, 59)',label+' light gold with dark text')
    require(any(s['anim']=='qilyComVisualSway' for s in samples) and len(set(s['shadow'] for s in samples))>1,label+' visible non-geometric sway')
    if caption:require(last['caption']=='rgb(255, 227, 155)',label+' caption gold on hover')
    page.mouse.move(4,4);page.wait_for_timeout(420)
    require(loc.evaluate("e=>!e.matches(':hover')&&getComputedStyle(e).animationName!=='qilyComVisualSway'"),label+' feedback stops when pointer leaves')
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    page=browser.new_page(viewport={'width':1363,'height':936},reduced_motion='no-preference')
    page.route('**/*',lambda route: route.continue_() if route.request.url.startswith(base) else route.abort())
    page.goto(base+'/',wait_until='domcontentloaded')
    hover_check(page,'#qilyCnPrimaryNavigation a[href="/archive/profile/tools/"]','header nav entry')
    hover_check(page,'#qily-project-stack .qily-home-project-visual>a:nth-child(1)','home image entry',caption=True)
    hover_check(page,'#qily-project-stack .qily-home-project-visual>a:nth-child(2)','home second image entry',caption=True)
    hover_check(page,'#qily-project-stack .qily-home-project-visual>a:nth-child(3)','home third image entry',caption=True)
    page.goto(base+'/archive/profile/tools/',wait_until='domcontentloaded')
    toc=page.locator('.hero-inner>.toc>a');require(toc.count()==7,'seven method entries present')
    require(len(set(toc.evaluate_all('els=>els.map(e=>Math.round(e.getBoundingClientRect().y))')))==1,'seven method entries one desktop row')
    hover_check(page,'.hero-inner>.toc>a','method menu entry')
    page.goto(base+'/archive/profile/capabilities/#lecture-directory',wait_until='domcontentloaded')
    hover_check(page,'#lecture-directory .module-actions>a','voice lecture CTA')
    hover_check(page,'#project-evidence .module-actions>a','project evidence resume CTA')
    page.goto(base+'/archive/knowledge/terminology/',wait_until='domcontentloaded')
    hover_check(page,'.term-card a.term-opl-open','OPL entry')
    page.set_viewport_size({'width':390,'height':844});page.goto(base+'/archive/profile/tools/',wait_until='domcontentloaded')
    require(page.evaluate('document.documentElement.scrollWidth <= innerWidth + 2'),'mobile tool page has no new horizontal overflow')
    page.set_viewport_size({'width':1363,'height':936});page.emulate_media(reduced_motion='reduce');page.goto(base+'/',wait_until='domcontentloaded')
    nav=page.locator('#qilyCnPrimaryNavigation a[href="/archive/profile/tools/"]');nav.scroll_into_view_if_needed();nav.hover();require(nav.evaluate('e=>getComputedStyle(e).animationName')=='none','reduced motion preference respected')
    browser.close()
server.shutdown()
print('FAIL' if errors else 'PASS',len(errors),'errors')
raise SystemExit(bool(errors))
