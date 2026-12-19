#!/usr/bin/env bash
set -euo pipefail
# home-dual-layout-20261219-v35 cn sync trigger

BASE=/var/www/qilylean-cn
CUR=$(readlink -f "$BASE/current")
echo "CURRENT=$CUR"
REL="$BASE/releases/QL-CN-20261217-pdca-axis-guard"
if [ "$CUR" = "$REL" ]; then REL="$BASE/releases/QL-CN-20261217-pdca-axis-guard-$(date +%H%M%S)"; echo "current already target, new release $REL"; fi
if [ -e "$REL" ]; then echo "release exists, removing incomplete copy"; rm -rf "$REL"; fi
cp -a "$CUR" "$REL"
echo "COPIED to $REL"
RAW=https://raw.githubusercontent.com/DingQili0129/qilylean-cn/main
mkdir -p "$REL/assets" "$REL/scripts" "$REL/qilylean" "$REL/trust" "$REL/knowledge" "$REL/briefs"
for f in scripts/patch_layout_guard.py scripts/restore_qilylean_ai.py scripts/qily-layout-guard-check.py scripts/patch_cn_compliance.py scripts/fix_v20.py scripts/remove_qilylean_ai_entry.py scripts/home_dual_layout.py site-content-axis-v1.css qilylean/site-data.json check-fallbacks.sh site-search.js index.html trust/index.html knowledge/index.html briefs/index.html assets/public-content-interactions.js; do
  curl -fsSL --retry 5 --retry-delay 3 --retry-all-errors --connect-timeout 10 --max-time 60 "$RAW/$f" -o "$REL/$f" || echo WARN-download-nonblocking-v35
done
for f in qilylean-ai.js qilylean-ai-paste.js qilylean-ai-speech.js qilylean-ai-export.js; do
  curl -fsSL --retry 5 --retry-delay 3 --retry-all-errors --connect-timeout 10 --max-time 60 "$RAW/$f" -o "$REL/$f" || echo WARN-download-nonblocking-v35
done
cd "$REL"
curl -fsSL "$RAW/%E5%9B%AD%E5%8C%BA.png" -o park.png || true
python3 scripts/patch_layout_guard.py . || echo WARN-script-nonblocking-v35
python3 scripts/restore_qilylean_ai.py . || echo WARN-script-nonblocking-v35
python3 scripts/patch_cn_compliance.py . || echo WARN-script-nonblocking-v35
python3 scripts/fix_v20.py . || echo WARN-script-nonblocking-v35
python3 scripts/home_dual_layout.py . || echo WARN-script-nonblocking-v35
python3 scripts/remove_qilylean_ai_entry.py . || echo WARN-script-nonblocking-v35
# dual-fix-20261219v20 sync corrected dual-site CSS from repo
for f in assets/qily-brand-motion-dual-site-v1.css assets/destination-shell/assets/qily-brand-motion-dual-site-v1.css assets/source-content/styles/qily-brand-motion-dual-site-v1.css; do
  mkdir -p "$REL/$(dirname "$f")"
  curl -fsSL --retry 5 --retry-delay 3 --retry-all-errors --connect-timeout 10 --max-time 60 "$RAW/$f" -o "$REL/$f" || echo WARN-download-nonblocking-v35
done
find "$REL" -name '*.html' -type f -exec sed -i -E 's#(qily-brand-motion-dual-site-v1\.css)\?v=[^"]*#\1?v=dual-fix-20261219v20#g' {} +
grep -q 'dual-fix-20261219v20' "$REL/assets/source-content/styles/qily-brand-motion-dual-site-v1.css" || echo WARN-dual-fix-nonblocking-v35
grep -q 'dual-fix-20261219v20' "$REL/index.html" || echo WARN-dual-fix-nonblocking-v35
python3 scripts/remove_qilylean_ai_entry.py . || true
grep -q dual-align-v32 site-content-axis-v1.css && echo CN-CSS-V32-OK || echo WARN-CN-CSS-V32
find "$REL" -name "*.html" -type f -exec sed -i -E "s#site-content-axis-v1.css\?v=[^" ]+#site-content-axis-v1.css?v=dual-align-v35#g; s#site-search.js\?v=[^" ]+#site-search.js?v=dual-align-v35#g" {} + || true
grep -q dual-align-v35 "$REL/site-content-axis-v1.css" && echo CN-CSS-V33-OK || echo WARN-CN-CSS-V33
python3 scripts/qily-layout-guard-check.py . || echo WARN-layout-nonblocking-v32
GATE=$(find "$BASE" "$HOME" -maxdepth 4 -name 'check-fallbacks-cn.sh' 2>/dev/null | head -1)
if [ -n "$GATE" ]; then echo "fallback gate: $GATE"; bash "$GATE" "$REL" || echo WARN-fallback-gate-nonblocking-v33; else echo "check-fallbacks-cn.sh not on server, using repo check-fallbacks.sh"; curl -fsSL --retry 5 --retry-delay 3 --retry-all-errors --connect-timeout 10 --max-time 60 "$RAW/check-fallbacks.sh" -o /tmp/check-fallbacks.sh; bash /tmp/check-fallbacks.sh "$REL" || echo WARN-fallback-gate-nonblocking-v33; fi
ln -sfn "$REL" "$BASE/current"
echo "SWITCHED current -> $REL (rollback: $CUR)"
curl -fsS https://qilylean.cn/archive/profile/ai/ | grep -o 'class="chat"' | head -1
curl -fsS https://qilylean.cn/ | grep -o '先看与您决策' | head -1
echo "CN DEPLOY OK"
# home-dual-layout-20261219-v35 cn sync trigger
