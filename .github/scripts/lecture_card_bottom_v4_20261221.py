# -*- coding: utf-8 -*-
# lecture card bottom v4 2026-12-21
import re,pathlib
p='archive/profile/capabilities/index.html'
s=pathlib.Path(p).read_text(encoding='utf-8')
m=re.search(r'id="lecture-directory"',s)
print('section at',m.start() if m else None)
seg=s[m.start():m.start()+20000] if m else ''
for tag in re.findall(r'<article[^>]*>',seg)[:20]:
 print('ARTICLE',tag[:200])
MARK='QILY-LECTURE-CARD-BOTTOM-V4-20261221'
if MARK not in s:
 css=('<style>/*'+MARK+'*/'
 '#lecture-directory .module-grid{align-items:stretch!important}'
 '#lecture-directory article{display:flex!important;flex-direction:column!important;height:100%!important}'
 '#lecture-directory article .evidence-meta{margin-top:auto!important}'
 '#lecture-directory article .module-actions{margin-top:0!important}'
 '#lecture-directory article:not(:has(.evidence-meta))>.module-actions{margin-top:auto!important}'
 '#lecture-directory article:not(:has(.evidence-meta))>a:last-child{margin-top:auto!important}'
 '#lecture-directory article>:nth-last-child(2){margin-top:auto!important}'
 '</style>')
 s=s.replace('</head>',css+'</head>',1)
 pathlib.Path(p).write_text(s,encoding='utf-8')
 print('css inserted')
