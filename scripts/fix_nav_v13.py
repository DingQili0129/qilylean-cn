import os, re, sys
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
CSS = """/*dual-fix-20261218v13 nav inline stripped; 9 items visible opaque; role hover light gold shake*/
@media(min-width:1024px){
html body header{overflow:visible!important}
html body header .header-inner{max-width:1680px!important;width:100%!important;padding-left:20px!important;padding-right:20px!important;gap:12px!important;overflow:visible!important}
html body header .qily-cn-nav-shell,html body header nav#qilyCnPrimaryNavigation, html body header nav{display:flex!important;flex-wrap:nowrap!important;gap:0!important;overflow:visible!important;max-width:none!important;width:auto!important;flex:1 1 auto!important;min-width:0!important;justify-content:center!important;align-items:center!important;transform:none!important;opacity:1!important;visibility:visible!important}
html:root:root:root:root:root:root:root:root:root:root:root:root body header nav#qilyCnPrimaryNavigation a[data-qily-nav-key], html body header nav a[data-qily-nav-key]{display:inline-flex!important;align-items:center!important;justify-content:center!important;visibility:visible!important;opacity:1!important;transform:none!important;position:static!important;flex:0 0 auto!important;white-space:nowrap!important;margin:0!important;padding:8px 7px!important;font-size:15px!important;line-height:1.2!important;text-indent:0!important;clip-path:none!important;filter:none!important}
html:root:root:root:root:root:root:root:root:root:root:root:root body header nav#qilyCnPrimaryNavigation a[data-qily-nav-key]:not([data-qily-nav-key="home"]), html body header nav a[data-qily-nav-key]:not([data-qily-nav-key="home"]){color:#12343b!important;-webkit-text-fill-color:#12343b!important;background:transparent!important;background-color:transparent!important}
html:root:root:root:root:root:root:root:root:root:root:root:root body header nav#qilyCnPrimaryNavigation a[data-qily-nav-key="home"], html body header nav a[data-qily-nav-key="home"]{padding:8px 14px!important;opacity:1!important;visibility:visible!important}
html body header .qily-primary-nav-scroll-rail{display:none!important}
}
@media(min-width:1024px) and (max-width:1399px){html:root:root:root:root:root:root:root:root:root:root:root:root body header nav#qilyCnPrimaryNavigation a[data-qily-nav-key], html body header nav a[data-qily-nav-key]{font-size:14px!important;padding:8px 5px!important}html:root:root:root:root:root:root:root:root:root:root:root:root body header nav#qilyCnPrimaryNavigation a[data-qily-nav-key="home"], html body header nav a[data-qily-nav-key="home"]{padding:8px 10px!important}}
@media(min-width:1024px) and (max-width:1199px){html body header .header-inner{padding-left:12px!important;padding-right:12px!important;gap:8px!important}html:root:root:root:root:root:root:root:root:root:root:root:root body header nav#qilyCnPrimaryNavigation a[data-qily-nav-key], html body header nav a[data-qily-nav-key]{font-size:13px!important;padding:8px 4px!important}}
html body a.aud-btn{display:inline-flex!important;align-items:center!important;opacity:1!important;visibility:visible!important;transition:background-color .2s ease,color .2s ease!important;will-change:transform}
html body .aud-btn.aud-btn.aud-btn:hover,html body .aud-btn.aud-btn.aud-btn:focus-visible{background:#f7e7bd!important;background-color:#f7e7bd!important;color:#12343b!important;-webkit-text-fill-color:#12343b!important;animation:qily-role-shake-v13 .45s ease-in-out!important}
@keyframes qily-role-shake-v13{0%,100%{transform:translateX(0) rotate(0)}25%{transform:translateX(-3px) rotate(-1deg)}50%{transform:translateX(3px) rotate(1deg)}75%{transform:translateX(-2px) rotate(-.5deg)}}
main a[href="/notes/"]{transform:translateY(23px)!important}
.qily-brand-motion-gallery__label,.qily-brand-motion-label{background:transparent!important;background-color:transparent!important;box-shadow:none!important}
/*dual-fix-v15 normal flow*/@media(min-width:1024px){html body header .header-inner{display:flex!important;align-items:center!important;justify-content:space-between!important;flex-wrap:nowrap!important}html body header .qily-cn-nav-shell{position:static!important;left:auto!important;right:auto!important;transform:none!important;flex:1 1 auto!important;min-width:0!important;display:flex!important;justify-content:center!important;align-items:center!important;overflow:visible!important;margin:0!important;padding:0!important}html:root:root:root:root:root:root:root:root:root:root:root:root body header nav#qilyCnPrimaryNavigation{position:static!important;left:auto!important;right:auto!important;top:auto!important;transform:none!important;display:flex!important;flex-wrap:nowrap!important;flex:0 1 auto!important;width:auto!important;max-width:100%!important;min-width:0!important;justify-content:center!important;align-items:center!important;gap:2px!important;column-gap:2px!important;margin:0!important;padding:0!important;overflow:visible!important}html:root:root:root:root:root:root:root:root:root:root:root:root body header nav#qilyCnPrimaryNavigation a[data-qily-nav-key="home"], html body header nav a[data-qily-nav-key="home"]{color:#fff!important;-webkit-text-fill-color:#fff!important;background:#12343b!important;background-color:#12343b!important;border-radius:999px!important;opacity:1!important;visibility:visible!important}}
/*dual-fix-v16 min-width zero*/@media(min-width:1024px){html:root:root:root:root:root:root:root:root:root:root:root:root body header nav#qilyCnPrimaryNavigation a[data-qily-nav-key], html body header nav a[data-qily-nav-key]{min-width:0!important;width:auto!important;max-width:none!important}}
"""
STYLE = '<style id="dual-fix-20261218v13">' + CSS + '</style>'
C = {'strip': 0, 'files': 0, 'nav': 0, 'css': 0}
def clean(m):
    tag = m.group(0)
    new = re.sub(r'\sstyle="[^"]*"', '', tag)
    new = re.sub(r"\sstyle='[^']*'", '', new)
    if new != tag:
        C['strip'] += 1
    return new
PATTERNS = [
    r'<a\b[^>]*\bdata-qily-nav-key\b[^>]*>',
    r'<a\b[^>]*class="[^"]*\baud-btn\b[^"]*"[^>]*>',
    r'<nav\b[^>]*id="qilyCnPrimaryNavigation"[^>]*>',
    r'<div\b[^>]*class="[^"]*qily-cn-nav-shell[^"]*"[^>]*>',
]
SKIP = {'.git', 'node_modules', 'archive', 'archives', 'backup', 'backups'}
home_nav = 0
for dirpath, dirs, files in os.walk(ROOT):
    dirs[:] = [d for d in dirs if d not in SKIP]
    if 'index.html' not in files:
        continue
    p = os.path.join(dirpath, 'index.html')
    s = open(p, encoding='utf-8', errors='ignore').read()
    orig = s
    nav_here = s.count('data-qily-nav-key="')
    C['nav'] += nav_here
    if os.path.abspath(dirpath) == os.path.abspath(ROOT):
        home_nav = nav_here
    for pat in PATTERNS:
        s = re.sub(pat, clean, s)
    s = re.sub(r'(?:html(?::root)+ )?#qilyCnPrimaryNavigation a\{font-size:17px!important[^}]*\}', '', s)  # AUDIT_NAV
    s = re.sub(r'<style id="dual-fix-20261218v1[123]">.*?</style>\s*', '', s, flags=re.S)
    s = s.replace('dual-fix-20261218v11', 'dual-fix-20261218v13')
    s = s.replace('dual-fix-20261218v12', 'dual-fix-20261218v13')
    if ('data-qily-nav-key' in s or 'aud-btn' in s) and '</head>' in s:
        s = s.replace('</head>', STYLE + '</head>', 1)
    if s != orig:
        open(p, 'w', encoding='utf-8').write(s)
        C['files'] += 1
CSS_NAMES = {'qily-brand-motion-dual-site-v1.css', 'style.css', 'home.css', 'qily-clean.css'}
for dirpath, dirs, files in os.walk(ROOT):
    dirs[:] = [d for d in dirs if d not in SKIP]
    for fn in files:
        if fn not in CSS_NAMES:
            continue
        p = os.path.join(dirpath, fn)
        s = open(p, encoding='utf-8', errors='ignore').read()
        if 'dual-fix-20261218v13' not in s:
            open(p, 'w', encoding='utf-8').write(s.rstrip() + '\n' + CSS)
            C['css'] += 1
deploy = os.path.join(ROOT, 'scripts', 'deploy_cn_layout_guard.sh')
if os.path.isfile(deploy):
    s = open(deploy, encoding='utf-8').read()
    orig = s
    s = s.replace('dual-fix-20261218v11', 'dual-fix-20261218v13')
    s = s.replace('dual-fix-20261218v12', 'dual-fix-20261218v13')
    if 'fix_nav_v13.py' not in s:
        s = s.replace('scripts/patch_cn_compliance.py; do', 'scripts/patch_cn_compliance.py scripts/fix_nav_v13.py; do')
        s = s.replace('python3 scripts/patch_cn_compliance.py .', 'python3 scripts/patch_cn_compliance.py .\npython3 scripts/fix_nav_v13.py .')
    if s != orig:
        open(deploy, 'w', encoding='utf-8').write(s)
        print('deploy script updated')
print('v13 stripped inline styles:', C['strip'], 'html files:', C['files'], 'nav keys:', C['nav'], 'css files:', C['css'], 'home nav:', home_nav)
home = os.path.join(ROOT, 'index.html')
if os.path.isfile(home):
    s = open(home, encoding='utf-8', errors='ignore').read()
    bad = re.findall(r'<a\b[^>]*\bdata-qily-nav-key\b[^>]*\bstyle=', s)
    print('home nav inline remaining:', len(bad))
    if bad:
        raise SystemExit('nav inline style still present on home')
    if 'dual-fix-20261218v13' not in s:
        raise SystemExit('v13 style missing on home')
