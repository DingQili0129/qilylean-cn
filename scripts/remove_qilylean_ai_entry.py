#!/usr/bin/env python3
# Remove AI entry residue only; do not re-add a shield (v44).
import pathlib,re,sys
ROOT=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '.')
PATTERNS=[r'<style\b[^>]*id=["\']qily-ai-entry-shield[^"\']*["\'][^>]*>.*?</style>',r'<a\b[^>]*qily-ai-entry[^>]*>.*?</a>',r'<a\b[^>]*class=["\'][^"\']*qily-route-action[^"\']*["\'][^>]*>\s*<strong>QilyLean AI</strong>.*?</a>']
n=0
for p in ROOT.rglob('*.html'):
    if '.git' in p.parts or 'QL-CN-' in str(p): continue
    try: s=p.read_text(encoding='utf-8')
    except Exception: continue
    o=s
    for pat in PATTERNS: s=re.sub(pat,'',s,flags=re.I|re.S)
    if s!=o: p.write_text(s,encoding='utf-8');n+=1
print('AI entry residue removed files:',n)
