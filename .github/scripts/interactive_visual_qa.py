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
    # Owner portrait and resource pair: fixed layout and original destinations.
    def owner_layout():
        return page.evaluate("""()=>{const q=s=>document.querySelector(s),box=e=>e.getBoundingClientRect(),l=box(q('.qily-home-collaboration__left')),r=box(q('.qily-home-collaboration__roles')),i=box(q('.qily-home-collaboration__portrait')),g=box(q('#qily-secondary-assets')),a=[...q('#qily-secondary-assets').querySelectorAll('a')];return {count:document.querySelectorAll('#qily-secondary-assets').length,links:a.map(e=>e.getAttribute('href')),left:{x:l.x,w:l.width,b:l.bottom},right:{x:r.x,y:r.y,b:r.bottom},portrait:{x:i.x,w:i.width,b:i.bottom},group:{x:g.x,w:g.width,y:g.y,b:g.bottom},cards:a.map(e=>({x:box(e).x,w:box(e).width,y:box(e).y,b:box(e).bottom,overflow:e.scrollWidth>e.clientWidth+2}))}}""")
    v=owner_layout()
    require(v['count']==1 and v['links']==['/archive/records/','/resources/'],'resource summaries moved once; both original destinations retained')
    require(abs(v['left']['b']-v['right']['b'])<=2 and abs(v['group']['b']-v['right']['b'])<=2,'desktop resource cards and adjacent roles share bottom axis')
    require(v['group']['y']>=v['portrait']['b'] and abs(v['group']['x']-v['portrait']['x'])<=2 and abs(v['group']['w']-v['portrait']['w'])<=2 and not any(c['overflow'] for c in v['cards']),'desktop resource cards under portrait and no label clipping')
    hover_check(page,'#qily-secondary-assets a[href="/archive/records/"]','walking records entry')
    hover_check(page,'#qily-secondary-assets a[href="/resources/"]','industry directory entry')
    for width in (390,320):
        page.set_viewport_size({'width':width,'height':844})
        page.goto(base+'/',wait_until='domcontentloaded')
        v=owner_layout()
        require(v['group']['y']>=v['portrait']['b'] and v['right']['y']>=v['group']['b'] and not any(c['overflow'] for c in v['cards']),f'mobile {width}: portrait, resources and role cards stack without clipping')
    page.set_viewport_size({'width':1363,'height':936})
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
    # Aircraft: an automatic full fetch must expose controls only after the
    # original asset is locally playable. Test the real 24-second clip offline.
    if page.locator('#qily-flight-prebuffer-script-20261226').count():
        import hashlib
        media=ROOT/'QilyLean-Flight-V2-Web.mp4'
        require(media.is_file() and media.stat().st_size==24548400 and hashlib.sha256(media.read_bytes()).hexdigest()=='46584cabe5821fdc604da4a1dccb9fd6ee2c01a190ab432c92c6cd3838e149cf','aircraft original MP4 bytes, size and digest unchanged')
        flight_browser=p.chromium.launch(channel='chrome',headless=True)
        flight=flight_browser.new_page(viewport={'width':390,'height':844})
        flight.route('**/*',lambda route: route.continue_() if route.request.url.startswith((base,'blob:','data:')) else route.abort())
        flight.on('pageerror',lambda error: print('flight page error:',error,flush=True))
        flight.on('response',lambda response: print('flight media HTTP:',response.status,flush=True) if 'QilyLean-Flight-V2-Web.mp4' in response.url else None)
        flight.on('requestfailed',lambda request: print('flight media request failed:',request.failure,flush=True) if 'QilyLean-Flight-V2-Web.mp4' in request.url else None)
        flight.goto(base+'/',wait_until='domcontentloaded')
        try:
            flight.wait_for_function("['ready','error'].includes(document.querySelector('.qily-flight-buffer').dataset.state)",timeout=60000)
        finally:
            print('flight readiness diagnostic:',flight.evaluate('''()=>{const b=document.querySelector('.qily-flight-buffer'),v=document.querySelector('#qily-home-brand-extension video');return {state:b.dataset.state,progress:b.querySelector('progress').value,label:b.querySelector('[role=status]').textContent,srcType:v.currentSrc.split(':')[0],readiness:v.readyState,network:v.networkState,mediaError:v.error?.message,h264:v.canPlayType('video/mp4; codecs="avc1.640028, mp4a.40.2"')}}'''),flush=True)
        assert flight.locator('.qily-flight-buffer').get_attribute('data-state')=='ready','original MP4 was not ready for playback'
        player=flight.locator('#qily-home-brand-extension video.qily-plane-video')
        require(player.evaluate("v=>v.paused && v.currentTime===0 && v.controls && v.currentSrc.startsWith('blob:') && v.readyState>=3 && v.videoWidth===1920 && v.videoHeight===1080"),'automatic prefetch ready without autoplay, original 1080p local blob')
        require(flight.locator('.qily-flight-buffer').evaluate("e=>e.hidden && e.querySelector('progress').value===24548400"),'buffer completion verified before controls exposed')
        flight.evaluate("""()=>{const v=document.querySelector('#qily-home-brand-extension video'); window.flightQA={waiting:0,stalled:0,error:0};for(const event of ['waiting','stalled','error'])v.addEventListener(event,()=>window.flightQA[event]++);}""")
        flight.context.set_offline(True)
        try:
            player.evaluate("v=>{v.muted=true;return v.play()}")
            flight.wait_for_function("document.querySelector('#qily-home-brand-extension video').ended",timeout=40000)
            result=flight.evaluate("""()=>({...window.flightQA,ended:document.querySelector('#qily-home-brand-extension video').ended,current:document.querySelector('#qily-home-brand-extension video').currentTime,duration:document.querySelector('#qily-home-brand-extension video').duration})""")
            require(result['ended'] and result['duration']==24 and result['current']==24 and not any(result[k] for k in ('waiting','stalled','error')),'unchanged full 24-second offline playback with zero stalls: '+str(result))
        finally:
            flight.context.set_offline(False)
            flight.close()
            flight_browser.close()
    browser.close()
server.shutdown()
print('FAIL' if errors else 'PASS',len(errors),'errors')
raise SystemExit(bool(errors))
