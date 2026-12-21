# -*- coding: utf-8 -*-
# logo translate overlap fix v5 all header bundles 2026-12-21
import pathlib
MARK='QILY-LOGO-TRANSLATE-OVERLAP-V5-20261221'
R='html:root:root:root:root:root:root:root:root:root:root:root:root body '
CSS=(
'\n/*'+MARK+'*/\n'
+R+'.header-inner{display:grid!important;grid-template-columns:max-content minmax(0,1fr) max-content!important;grid-template-areas:"brand nav translate"!important;align-items:center!important;gap:10px 14px!important;overflow:hidden!important;min-width:0!important;max-width:100%!important;box-sizing:border-box!important}\n'
+R+'.header-inner>.brand{grid-area:brand!important;position:static!important;transform:none!important;translate:none!important;margin:0!important;white-space:nowrap!important;overflow:hidden!important;text-overflow:ellipsis!important;min-width:0!important}\n'
+R+'.header-inner>.qily-cn-nav-shell,'+R+'.header-inner>nav.nav{grid-area:nav!important;position:static!important;transform:none!important;translate:none!important;margin:0!important;min-width:0!important;max-width:100%!important;overflow:hidden!important}\n'
+R+'.header-inner nav.nav{display:flex!important;flex-wrap:nowrap!important;justify-content:flex-start!important;align-items:center!important;gap:2px!important;width:100%!important;max-width:100%!important;overflow-x:auto!important;overflow-y:hidden!important;scrollbar-width:none!important;margin:0!important;padding:0!important;box-sizing:border-box!important}\n'
+R+'.header-inner nav.nav a{white-space:nowrap!important;flex:0 0 auto!important;position:static!important;transform:none!important}\n'
+R+'.header-inner>.qily-cn-translate{grid-area:translate!important;position:static!important;transform:none!important;translate:none!important;margin:0!important;justify-self:end!important}\n'
'@media(max-width:900px){'+R+'.header-inner{grid-template-columns:minmax(0,1fr) max-content!important;grid-template-areas:"brand translate" "nav nav"!important}'+R+'.header-inner>.brand{font-size:19px!important}'+R+'.header-inner>.qily-cn-translate{width:138px!important;flex-basis:138px!important}'+R+'.qily-cn-translate__select{width:112px!important;max-width:112px!important}}\n'
)
FILES=['assets/cn-translate-baidu-v1.css','assets/qilylean-vi-v2.css','assets/destination-shell/assets/qilylean-vi-v2.css','assets/source-content/site-header-axis-v1.css','assets/source-content/site-navigation-four-border-v3.css']
for p in FILES:
 fp=pathlib.Path(p)
 if not fp.exists():
  print('missing',p);continue
 s=fp.read_text(encoding='utf-8')
 if MARK not in s:
  fp.write_text(s+CSS,encoding='utf-8');print('patched',p)
 else:
  print('already',p)
