# -*- coding: utf-8 -*-
# logo translate overlap v8 shell block nav fit 2026-12-21
import pathlib,re
MARK='QILY-LOGO-TRANSLATE-OVERLAP-V8-20261221'
R='html:root:root:root:root:root:root:root:root:root:root:root:root:root body '
CSS=(
'\n/*'+MARK+'*/\n'
+R+'.site-header .header-inner{width:100%!important;max-width:1560px!important;margin-left:auto!important;margin-right:auto!important}\n'
+R+'.site-header .header-inner>.brand{flex:0 0 auto!important}\n'
+R+'.site-header .header-inner>.qily-cn-nav-shell{display:block!important;flex:1 1 auto!important;min-width:0!important;overflow:hidden!important}\n'
+R+'.site-header .header-inner nav{justify-content:flex-start!important;width:100%!important;max-width:100%!important;overflow-x:auto!important}\n'
+R+'.site-header .header-inner nav a{font-size:15px!important;padding-left:7px!important;padding-right:7px!important}\n'
+R+'.site-header .header-inner>.qily-cn-translate{flex:0 0 auto!important}\n'
)
FILES=['assets/cn-translate-baidu-v1.css','assets/qilylean-vi-v2.css','assets/destination-shell/assets/qilylean-vi-v2.css','assets/source-content/site-header-axis-v1.css','assets/source-content/site-navigation-four-border-v3.css']
for p in FILES:
 fp=pathlib.Path(p)
 if not fp.exists():
  continue
 s=fp.read_text(encoding='utf-8')
 if MARK not in s:
  fp.write_text(s+CSS,encoding='utf-8');print('patched',p)
NAMES=['cn-translate-baidu-v1.css','qilylean-vi-v2.css','site-header-axis-v1.css','site-navigation-four-border-v3.css']
pat=re.compile(r'('+'|'.join(re.escape(n) for n in NAMES)+r')(\?v=[^"\'\s>]*)?')
changed=0
for fp in pathlib.Path('.').rglob('*.html'):
 if '.git' in fp.parts:
  continue
 s=fp.read_text(encoding='utf-8',errors='ignore')
 n=pat.sub(r'\1?v=20261221logo8',s)
 if n!=s:
  fp.write_text(n,encoding='utf-8');changed+=1
print('html cache bust',changed)
