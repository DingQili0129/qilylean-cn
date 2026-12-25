# -*- coding: utf-8 -*-
# logo translate overlap v7 cache bust 2026-12-21
import pathlib,re
NAMES=['cn-translate-baidu-v1.css','qilylean-vi-v2.css','site-header-axis-v1.css','site-navigation-four-border-v3.css']
pat=re.compile(r'('+'|'.join(re.escape(n) for n in NAMES)+r')(\?v=[^"\'\s>]*)?')
changed=0
for fp in pathlib.Path('.').rglob('*.html'):
 if '.git' in fp.parts:
  continue
 s=fp.read_text(encoding='utf-8',errors='ignore')
 n=pat.sub(r'\1?v=20261221logo7',s)
 if n!=s:
  fp.write_text(n,encoding='utf-8');changed+=1
print('html cache bust',changed)
