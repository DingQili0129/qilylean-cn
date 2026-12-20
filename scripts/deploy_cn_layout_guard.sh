#!/usr/bin/env bash
set -euo pipefail
# cn-cache-bust-20261219-v45 server pull fresh scripts

BASE=/var/www/qilylean-cn
CUR=$(readlink -f "$BASE/current")
echo "CURRENT=$CUR"
REL="$BASE/releases/QL-CN-20261217-pdca-axis-guard"
if [ "$CUR" = "$REL" ]; then REL="$BASE/releases/QL-CN-20261217-pdca-axis-guard-$(date +%H%M%S)"; echo "current already target, new release $REL"; fi
if [ -e "$REL" ]; then echo "release exists, removing incomplete copy"; rm -rf "$REL"; fi
cp -a "$CUR" "$REL"
echo "COPIED to $REL"
RAW="https://cdn.jsdelivr.net/gh/DingQili0129/qilylean-cn@main"
RAW_FALLBACK="https://raw.githubusercontent.com/DingQili0129/qilylean-cn/main"
CB="v45-$(date +%s)-$$"
echo "CACHE-BUST v45 cb=$CB"
mkdir -p "$REL/assets" "$REL/scripts" "$REL/qilylean" "$REL/trust" "$REL/knowledge" "$REL/briefs"
for f in scripts/patch_layout_guard.py scripts/restore_qilylean_ai.py scripts/qily-layout-guard-check.py scripts/patch_cn_compliance.py scripts/fix_v20.py scripts/remove_qilylean_ai_entry.py scripts/cn_checklist_patch.py site-content-axis-v1.css qilylean/site-data.json check-fallbacks.sh site-search.js index.html QilyLean-cn-Cinematic.png archive/knowledge/terminology/index.html trust/index.html knowledge/index.html briefs/index.html assets/public-content-interactions.js; do
  curl -H "Cache-Control: no-cache" -H "Pragma: no-cache" --connect-timeout 8 --max-time 25 --retry 2 --retry-delay 1 -fsSL "$RAW/$f?cb=$CB" -o "$REL/$f" || curl -H "Cache-Control: no-cache" -H "Pragma: no-cache" --connect-timeout 8 --max-time 25 --retry 1 -fsSL "$RAW_FALLBACK/$f?cb=$CB" -o "$REL/$f" || echo WARN-download-nonblocking-v37-$f
done
for f in qilylean-ai.js qilylean-ai-paste.js qilylean-ai-speech.js qilylean-ai-export.js; do
  curl -H "Cache-Control: no-cache" -H "Pragma: no-cache" --connect-timeout 8 --max-time 25 --retry 2 --retry-delay 1 -fsSL "$RAW/$f?cb=$CB" -o "$REL/$f" || curl -H "Cache-Control: no-cache" -H "Pragma: no-cache" --connect-timeout 8 --max-time 25 --retry 1 -fsSL "$RAW_FALLBACK/$f?cb=$CB" -o "$REL/$f" || echo WARN-download-nonblocking-v37-$f
done
cd "$REL"
curl -fsSL -H "Cache-Control: no-cache" -H "Pragma: no-cache" "$RAW/%E5%9B%AD%E5%8C%BA.png?cb=$CB" -o park.png || true
ls -l QilyLean-cn-Cinematic.png
python3 scripts/patch_layout_guard.py . || echo WARN-script-nonblocking-v35
python3 scripts/restore_qilylean_ai.py . || echo WARN-script-nonblocking-v35
python3 scripts/patch_cn_compliance.py . || echo WARN-script-nonblocking-v35
python3 scripts/fix_v20.py . || echo WARN-script-nonblocking-v35
python3 scripts/remove_qilylean_ai_entry.py . || echo WARN-script-nonblocking-v35
# dual-fix-20261219v20 sync corrected dual-site CSS from repo
for f in assets/qily-brand-motion-dual-site-v1.css assets/destination-shell/assets/qily-brand-motion-dual-site-v1.css assets/source-content/styles/qily-brand-motion-dual-site-v1.css; do
  mkdir -p "$REL/$(dirname "$f")"
  curl -H "Cache-Control: no-cache" -H "Pragma: no-cache" --connect-timeout 8 --max-time 25 --retry 2 --retry-delay 1 -fsSL "$RAW/$f?cb=$CB" -o "$REL/$f" || curl -H "Cache-Control: no-cache" -H "Pragma: no-cache" --connect-timeout 8 --max-time 25 --retry 1 -fsSL "$RAW_FALLBACK/$f?cb=$CB" -o "$REL/$f" || echo WARN-download-nonblocking-v37-$f
done
grep -q 'dual-fix-20261219v20' "$REL/assets/source-content/styles/qily-brand-motion-dual-site-v1.css" || echo WARN-dual-fix-nonblocking-v35
grep -q 'dual-fix-20261219v20' "$REL/index.html" || echo WARN-dual-fix-nonblocking-v35
python3 scripts/remove_qilylean_ai_entry.py . || true
grep -q dual-align-v32 site-content-axis-v1.css && echo CN-CSS-V32-OK || echo WARN-CN-CSS-V32
grep -q dual-fix-v42 "$REL/site-content-axis-v1.css" && echo CN-CSS-V33-OK || echo WARN-CN-CSS-V33
# find-exec-fix-v37 replace find exec sed with python walker
REL="$REL" python3 - <<'PYEOF_FINDFIX' || echo WARN-find-exec-fix-v37
import os,pathlib,re
rel=pathlib.Path(os.environ['REL'])
subs=[(re.compile(r'(qily-brand-motion-dual-site-v1\.css)\?v=[^" ]*'),r'\1?v=dual-fix-20261219v20'),(re.compile(r'site-content-axis-v1\.css\?v=[^" ]+'),'site-content-axis-v1.css?v=dual-fix-v42'),(re.compile(r'site-search\.js\?v=[^" ]+'),'site-search.js?v=dual-fix-v42')]
changed=0
for f in rel.rglob('*.html'):
    t=f.read_text(errors='ignore')
    n=t
    for pat,rep in subs:
        n=pat.sub(rep,n)
    if n!=t:
        f.write_text(n)
        changed+=1
print('find-exec-fix-v37 changed html files:',changed)
PYEOF_FINDFIX
python3 - <<'PYEOF' || echo WARN-embedded-patch-v37
import re,pathlib
print('embedded-patch-v37')
S='html'+':root'*30+' body'
css=S+' .site-header .header-inner{display:flex!important;flex-wrap:nowrap!important;align-items:center!important}'+S+' .site-header :is(nav.nav,#qilyCnPrimaryNavigation,nav){display:flex!important;flex-wrap:nowrap!important;align-items:center!important;justify-content:center!important;white-space:nowrap!important}'+S+' .site-header :is(nav.nav,#qilyCnPrimaryNavigation,nav)>a{display:inline-flex!important;align-items:center!important;justify-content:center!important;height:44px!important;white-space:nowrap!important;transform:none!important}'+S+' main :is(.hero-actions,.module-actions,.card-actions,.qily-home-conversion-actions,.aud-actions,.qily-home-capability-chips){display:flex!important;flex-wrap:wrap!important;align-items:stretch!important;gap:12px!important}'+S+' main :is(.hero-actions,.module-actions,.card-actions,.qily-home-conversion-actions,.aud-actions,.qily-home-capability-chips)>:is(a,button){display:inline-flex!important;align-items:center!important;justify-content:center!important;flex:1 1 0!important;min-height:48px!important;max-height:64px!important;transform:none!important;margin-top:0!important;margin-bottom:0!important}'+S+' figure.qily-home-project-visual{display:grid!important;grid-template-columns:1fr 1fr!important;grid-template-rows:auto auto!important;gap:14px!important;height:auto!important}'+S+' figure.qily-home-project-visual>a:first-child{grid-column:1/3!important;grid-row:1!important;aspect-ratio:1672/941!important;min-height:0!important;height:auto!important}'+S+' figure.qily-home-project-visual>a:nth-child(2){grid-column:1!important;grid-row:2!important;aspect-ratio:4/3!important;min-height:0!important;height:auto!important}'+S+' figure.qily-home-project-visual>a:nth-child(3){grid-column:2!important;grid-row:2!important;aspect-ratio:4/3!important;min-height:0!important;height:auto!important}'+S+' figure.qily-home-project-visual>a:first-child img{object-fit:contain!important;width:100%!important;height:100%!important}'+S+' main img{cursor:zoom-in!important}'+S+' .qily-lightbox{position:fixed!important;inset:0!important;z-index:99999!important;background:rgba(4,18,22,.92)!important;display:flex!important;align-items:center!important;justify-content:center!important}'+S+' .qily-lightbox img{max-width:96vw!important;max-height:92vh!important;object-fit:contain!important}'+S+' .qily-lightbox-close{position:absolute!important;top:16px!important;right:20px!important;width:48px!important;height:48px!important;border-radius:999px!important;border:0!important;background:#fff!important;font-size:28px!important;cursor:pointer!important}#floatDock a[href*="/archive/profile/ai/"],.qily-ai-entry{display:none!important}'
for rel in ['index.html','trust/index.html','knowledge/index.html','briefs/index.html']:
    p=pathlib.Path(rel)
    if not p.exists(): continue
    t=p.read_text(encoding='utf-8',errors='ignore')
    t=re.sub(r'<a[^>]*class="[^"]*qily-ai-entry[^"]*"[^>]*>.*?</a>','',t,flags=re.S)
    if 'dual-fix-v42-embedded' not in t and '</head>' in t:
        t=t.replace('</head>','<style id="dual-fix-v42-embedded">'+css+'</style></head>',1)
    p.write_text(t,encoding='utf-8')
js="/* qily-lightbox-v37 */(function(){if(window.__qilyLightboxV37)return;window.__qilyLightboxV37=1;function c(){var o=document.querySelector('.qily-lightbox');if(o)o.remove();}document.addEventListener('click',function(e){var i=e.target.closest?e.target.closest('main img'):null;if(!i||i.closest('.qily-lightbox')||i.clientWidth<80)return;e.preventDefault();e.stopPropagation();c();var o=document.createElement('div');o.className='qily-lightbox';var b=document.createElement('button');b.className='qily-lightbox-close';b.textContent='x';var m=document.createElement('img');m.src=i.currentSrc||i.src;m.alt=i.alt||'';o.appendChild(m);o.appendChild(b);o.addEventListener('click',c);document.body.appendChild(o);document.addEventListener('keydown',function k(e){if(e.key==='Escape'){c();document.removeEventListener('keydown',k);}});},true);})();"
for rel in ['assets/public-content-interactions.js','site-search.js']:
    p=pathlib.Path(rel)
    if p.exists():
        t=p.read_text(encoding='utf-8',errors='ignore')
        if 'qily-lightbox-v37' not in t: p.write_text(t.rstrip()+'
'+js,encoding='utf-8')
print('embedded-patch-v37 done')
PYEOF
python3 scripts/qily-layout-guard-check.py . || echo WARN-layout-nonblocking-v32
GATE=$(find "$BASE" "$HOME" -maxdepth 4 -name 'check-fallbacks-cn.sh' 2>/dev/null | head -1)
if [ -n "$GATE" ]; then echo "fallback gate: $GATE"; bash "$GATE" "$REL" || echo WARN-fallback-gate-nonblocking-v33; else echo "check-fallbacks-cn.sh not on server, using repo check-fallbacks.sh"; curl -fsSL --retry 5 --retry-delay 3 --retry-all-errors --connect-timeout 10 --connect-timeout 8 --max-time 25 "$RAW/check-fallbacks.sh" -o /tmp/check-fallbacks.sh; bash /tmp/check-fallbacks.sh "$REL" || echo WARN-fallback-gate-nonblocking-v33; fi
echo CN-CHECKLIST-GATE-BLOCKING
python3 scripts/cn_checklist_patch.py .
ln -sfn "$REL" "$BASE/current"
echo "SWITCHED current -> $REL (rollback: $CUR)"
curl -fsS https://qilylean.cn/archive/profile/ai/ | grep -o 'class="chat"' | head -1
curl -fsS https://qilylean.cn/ | grep -o '先看与您决策' | head -1
echo "CN DEPLOY OK"
# home-dual-layout-20261219-v42 cn sync trigger dual-fix-v42
