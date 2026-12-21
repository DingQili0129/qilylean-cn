# -*- coding: utf-8 -*-
# logo translate overlap fix 2026-12-21
import pathlib
MARK='QILY-LOGO-TRANSLATE-OVERLAP-20261221'
R='html:root:root:root:root:root:root:root:root body '
CSS=(
'\n/*'+MARK+'*/\n'
+R+'.header-inner{display:flex!important;flex-wrap:wrap!important;align-items:center!important;gap:10px 14px!important;min-width:0!important;max-width:100%!important;box-sizing:border-box!important}\n'
+R+'.header-inner>.brand{flex:0 1 auto!important;min-width:0!important;max-width:100%!important;white-space:nowrap!important;overflow:hidden!important;text-overflow:ellipsis!important;position:relative!important;z-index:1!important}\n'
+R+'.header-inner>.qily-cn-nav-shell,'+R+'.header-inner>nav.nav{flex:1 1 320px!important;min-width:0!important;max-width:100%!important;overflow-x:auto!important;overflow-y:hidden!important;scrollbar-width:none!important;position:relative!important;z-index:1!important}\n'
+R+'.header-inner nav.nav a{white-space:nowrap!important;flex:0 0 auto!important}\n'
+R+'.header-inner>.qily-cn-translate{flex:0 0 auto!important;margin-left:auto!important;position:relative!important;z-index:2!important}\n'
'@media(max-width:1500px){'+R+'.header-inner{gap:8px 10px!important}'+R+'.header-inner nav.nav a{font-size:13px!important;padding-left:8px!important;padding-right:8px!important}'+R+'.header-inner>.qily-cn-translate{flex-basis:150px!important;width:150px!important}}\n'
'@media(max-width:820px){'+R+'.header-inner>.brand{flex:1 1 0!important;font-size:19px!important}'+R+'.header-inner>.qily-cn-translate{flex-basis:138px!important;width:138px!important;margin-left:0!important}'+R+'.qily-cn-translate__select{width:112px!important;max-width:112px!important}'+R+'.header-inner>.qily-cn-nav-shell,'+R+'.header-inner>nav.nav{flex:1 1 100%!important;order:3!important}}\n'
)
for p in ['assets/cn-translate-baidu-v1.css','assets/qilylean-vi-v2.css']:
 fp=pathlib.Path(p)
 if not fp.exists():
  print('missing',p);continue
 s=fp.read_text(encoding='utf-8')
 if MARK not in s:
  fp.write_text(s+CSS,encoding='utf-8');print('patched',p)
 else:
  print('already',p)
