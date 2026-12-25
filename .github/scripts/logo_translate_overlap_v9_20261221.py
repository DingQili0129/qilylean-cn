# -*- coding: utf-8 -*-
# logo translate overlap v9 inject head style 2026-12-21
import pathlib
MARK='QILY-LOGO-TRANSLATE-OVERLAP-V9-20261221'
R='html:root:root:root:root:root:root:root:root:root:root:root:root:root:root body '
CSS=(
'<style>/*'+MARK+'*/'
+R+'.site-header .header-inner{display:grid!important;grid-template-columns:max-content minmax(0,1fr) max-content!important;grid-template-areas:"brand nav translate"!important;align-items:center!important;gap:10px 14px!important;width:100%!important;max-width:1560px!important;margin-left:auto!important;margin-right:auto!important;overflow:hidden!important;box-sizing:border-box!important}'
+R+'.site-header .header-inner>.brand{grid-area:brand!important;position:static!important;transform:none!important;margin:0!important;white-space:nowrap!important;overflow:hidden!important;text-overflow:ellipsis!important;min-width:0!important}'
+R+'.site-header .header-inner>.qily-cn-nav-shell,'+R+'.site-header .header-inner>nav{grid-area:nav!important;display:block!important;position:static!important;transform:none!important;margin:0!important;min-width:0!important;max-width:100%!important;overflow:hidden!important}'
+R+'.site-header .header-inner nav{display:flex!important;flex-wrap:nowrap!important;justify-content:flex-start!important;align-items:center!important;gap:2px!important;width:100%!important;max-width:100%!important;min-width:0!important;overflow-x:auto!important;overflow-y:hidden!important;scrollbar-width:none!important;margin:0!important;padding:0!important;box-sizing:border-box!important}'
+R+'.site-header .header-inner nav a{white-space:nowrap!important;flex:0 0 auto!important;position:static!important;transform:none!important;font-size:15px!important;padding-left:7px!important;padding-right:7px!important}'
+R+'.site-header .header-inner>.qily-cn-translate{grid-area:translate!important;position:static!important;transform:none!important;margin:0!important;justify-self:end!important}'
'@media(max-width:900px){'+R+'.site-header .header-inner{grid-template-columns:minmax(0,1fr) max-content!important;grid-template-areas:"brand translate" "nav nav"!important}'+R+'.site-header .header-inner>.brand{font-size:19px!important}'+R+'.site-header .header-inner>.qily-cn-translate{width:138px!important;flex-basis:138px!important}'+R+'.qily-cn-translate__select{width:112px!important;max-width:112px!important}}'
'</style>'
)
changed=0
for fp in pathlib.Path('.').rglob('*.html'):
 if '.git' in fp.parts:
  continue
 s=fp.read_text(encoding='utf-8',errors='ignore')
 if 'site-header' not in s or MARK in s or '</head>' not in s:
  continue
 fp.write_text(s.replace('</head>',CSS+'</head>',1),encoding='utf-8');changed+=1
print('injected',changed)
