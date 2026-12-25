# -*- coding: utf-8 -*-
# logo translate overlap fix v4 revert desktop, mobile only 2026-12-21
import pathlib,re
MARK='QILY-LOGO-TRANSLATE-OVERLAP-V4-20261221'
R='html:root:root:root:root:root:root:root:root:root:root:root body '
CSS=(
'\n/*'+MARK+'*/\n'
'@media(max-width:900px){'
+R+'.header-inner{display:grid!important;grid-template-columns:minmax(0,1fr) max-content!important;grid-template-areas:"brand translate" "nav nav"!important;align-items:center!important;gap:8px 10px!important;overflow:hidden!important}'
+R+'.header-inner>.brand{grid-area:brand!important;min-width:0!important;white-space:nowrap!important;overflow:hidden!important;text-overflow:ellipsis!important;position:static!important;transform:none!important;margin:0!important}'
+R+'.header-inner>.qily-cn-nav-shell,'+R+'.header-inner>nav.nav{grid-area:nav!important;min-width:0!important;max-width:100%!important;overflow-x:auto!important;overflow-y:hidden!important;position:static!important;transform:none!important;margin:0!important}'
+R+'.header-inner nav.nav{justify-content:flex-start!important;flex-wrap:nowrap!important}'
+R+'.header-inner>.qily-cn-translate{grid-area:translate!important;position:static!important;transform:none!important;margin:0!important;justify-self:end!important;width:138px!important;flex-basis:138px!important}'
+R+'.qily-cn-translate__select{width:112px!important;max-width:112px!important}'
'}\n'
)
for p in ['assets/cn-translate-baidu-v1.css','assets/qilylean-vi-v2.css']:
 fp=pathlib.Path(p)
 if not fp.exists():
  continue
 s=fp.read_text(encoding='utf-8')
 s=re.sub(r'\n/\*QILY-LOGO-TRANSLATE-OVERLAP(?:-V[123])?-20261221\*/.*?(?=\n/\*QILY-|\Z)','',s,flags=re.S)
 if MARK not in s:
  s=s+CSS
 fp.write_text(s,encoding='utf-8');print('patched',p)
