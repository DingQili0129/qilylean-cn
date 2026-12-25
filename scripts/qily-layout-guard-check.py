#!/usr/bin/env python3
"""QilyLean layout guard check (institutional, 2026-12-17).

Run before any deploy that touches CSS or adds a module:
    python3 scripts/qily-layout-guard-check.py [tree-root]

Fails (exit 1) when:
- a capability-pdca-loop-v1.css copy lacks the four-side auto reset
  (generic card gold-bar would misplace P->D / D->C connector lines);
- a site-content-axis-v1.css copy lacks the QILY-LAYOUT-GUARD block
  (audience / core-delivery modules could exceed the content frame);
- HTML still references a pre-guard CSS version (stale cache version).
"""
import pathlib, re, sys

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.')
errors = []

pdca = [p for p in ROOT.rglob('capability-pdca-loop-v1.css') if '.git' not in p.parts]
if not pdca:
    errors.append('capability-pdca-loop-v1.css not found')
for p in pdca:
    t = p.read_text(encoding='utf-8', errors='replace')
    if 'top:auto;right:auto;bottom:auto;left:auto' not in t:
        errors.append(f'{p}: PDCA ::before four-side auto reset missing')

axis = [p for p in ROOT.rglob('site-content-axis-v1.css') if '.git' not in p.parts]
if not axis:
    errors.append('site-content-axis-v1.css not found')
for p in axis:
    t = p.read_text(encoding='utf-8', errors='replace')
    if 'QILY-LAYOUT-GUARD-20261217' not in t:
        errors.append(f'{p}: layout guard block missing')
    if '.aud-k' not in t or 'font-size:21px!important' not in t:
        errors.append(f'{p}: English-label eyebrow standard (21px) missing')

stale = re.compile(r'(?:site-content-axis-v1|capability-pdca-loop-v1)\.css\?v=(?!20261217-)')
for p in ROOT.rglob('*.html'):
    if '.git' in p.parts:
        continue
    try:
        t = p.read_text(encoding='utf-8')
    except (UnicodeDecodeError, OSError):
        continue
    if stale.search(t):
        errors.append(f'{p}: stale pre-guard CSS version reference')

# QilyLean AI chat window must exist (lost once, restored 2026-12-17)
ai_page = ROOT / 'archive/profile/ai/index.html'
if not ai_page.exists() or 'class="chat"' not in ai_page.read_text(encoding='utf-8', errors='replace'):
    errors.append('AI chat window missing on archive/profile/ai')
for n in ['qilylean-ai.js','qilylean-ai-paste.js','qilylean-ai-speech.js','qilylean-ai-export.js','ai.html']:
    if not (ROOT / n).exists():
        errors.append(f'AI restore file missing: {n}')

# Homepage must not repeat Hero core-delivery tags/button (2026-12-17)
home = ROOT / 'index.html'
if home.exists() and 'core-delivery-compact' in home.read_text(encoding='utf-8', errors='replace'):
    errors.append('homepage duplicate CORE DELIVERY row present')

cap_page = ROOT / 'archive/profile/capabilities/index.html'
if home.exists() and 'id="qily-digital-enablers"' in home.read_text(encoding='utf-8', errors='replace'):
    errors.append('enablers on homepage (must live on capabilities)')
if not cap_page.exists() or 'id="qily-digital-enablers"' not in cap_page.read_text(encoding='utf-8', errors='replace'):
    errors.append('enablers 04/05/06 missing on capabilities')

if errors:
    print('LAYOUT GUARD CHECK FAILED:')
    for e in errors[:50]:
        print(' -', e)
    sys.exit(1)
print(f'LAYOUT GUARD CHECK OK (pdca copies={len(pdca)}, axis copies={len(axis)})')
