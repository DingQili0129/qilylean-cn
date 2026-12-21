# -*- coding: utf-8 -*-
# logo translate overlap fix v3 nav start 2026-12-21
import pathlib
MARK='QILY-LOGO-TRANSLATE-OVERLAP-V3-20261221'
R='html:root:root:root:root:root:root:root:root:root:root body '
CSS=(
'\n/*'+MARK+'*/\n'
+R+'.header-inner{overflow:hidden!important}\n'
+R+'.header-inner>.brand{position:relative!important;z-index:3!important}\n'
+R+'.header-inner>.qily-cn-nav-shell{overflow:hidden!important;min-width:0!important}\n'
+R+'.header-inner nav.nav{justify-content:flex-start!important;overflow-x:auto!important;overflow-y:hidden!important;max-width:100%!important;width:100%!important;box-sizing:border-box!important}\n'
+R+'.header-inner nav.nav a:first-child{margin-left:0!important}\n'
+R+'.header-inner>.qily-cn-translate{position:relative!important;z-index:3!important}\n'
)
for p in ['assets/cn-translate-baidu-v1.css','assets/qilylean-vi-v2.css']:
 fp=pathlib.Path(p)
 if not fp.exists():
  continue
 s=fp.read_text(encoding='utf-8')
 if MARK not in s:
  fp.write_text(s+CSS,encoding='utf-8');print('patched',p)
