#!/usr/bin/env bash
set -euo pipefail
BASE=/var/www/qilylean-cn
CUR=$(readlink -f "$BASE/current")
echo "CURRENT=$CUR"
REL="$BASE/releases/QL-CN-20261217-pdca-axis-guard"
if [ -e "$REL" ]; then echo "release exists, removing incomplete copy"; rm -rf "$REL"; fi
cp -a "$CUR" "$REL"
echo "COPIED to $REL"
RAW=https://raw.githubusercontent.com/DingQili0129/qilylean-cn/main
mkdir -p "$REL/scripts"
for f in scripts/patch_layout_guard.py scripts/restore_qilylean_ai.py scripts/qily-layout-guard-check.py; do
  curl -fsSL "$RAW/$f" -o "$REL/$f"
done
for f in qilylean-ai.js qilylean-ai-paste.js qilylean-ai-speech.js qilylean-ai-export.js; do
  curl -fsSL "$RAW/$f" -o "$REL/$f"
done
cd "$REL"
python3 scripts/patch_layout_guard.py .
python3 scripts/restore_qilylean_ai.py .
python3 scripts/qily-layout-guard-check.py .
if [ -f check-fallbacks-cn.sh ]; then bash check-fallbacks-cn.sh; elif [ -f scripts/check-fallbacks-cn.sh ]; then bash scripts/check-fallbacks-cn.sh; else echo "check-fallbacks-cn.sh NOT FOUND in release"; find . -maxdepth 3 -name 'check-fallbacks*' ; exit 1; fi
ln -sfn "$REL" "$BASE/current"
echo "SWITCHED current -> $REL (rollback: $CUR)"
curl -fsS https://qilylean.cn/archive/profile/ai/ | grep -o 'class="chat"' | head -1
curl -fsS https://qilylean.cn/ | grep -o '先看与您决策' | head -1
echo "CN DEPLOY OK"
