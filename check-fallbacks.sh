#!/usr/bin/env bash
# check-fallbacks.sh —— 首屏统计回退值预发布门禁
#
# 【REQUIRED pre-deploy gate：每次内容发布前必须运行本脚本。】
# 本脚本以 qilylean/site-data.json 为唯一事实来源，逐项核对站内已知统计位置
# （首屏回退值）的 HTML 硬编码值；任一不一致即退出非零，该次发布禁止上线。
# 不要绕过本门禁发布，不要手工改 HTML 后不跑本脚本。
#
# 事实来源说明：
#   - 术语数、简报数、最新简报（日期/标题/摘要/链接）、工具数：site-data.json。
#   - 最早精选日期：briefs/index.html 全部卡片 data-date 的最小值
#     （与 assets/brief-trust-sync-v1.js 的计算口径一致）。
#   - 站内搜索索引条目数：site-data.json 暂无 search 字段，暂以核定值 760 为准；
#     若将来 site-data.json 增加 search 字段，应改为从 JSON 读取。
#   - archive/ 与 briefs/archive/year/ 下的快照页不在检查范围：它们是历史快照，
#     其 data-qily-brief-total 等为冻结的元数据，不参与首屏回退。
#
# 用法：
#   bash check-fallbacks.sh [站点根目录]     # 默认：脚本所在目录
# 退出码：0 全部通过；1 任一检查失败或事实来源缺失。
set -u

ROOT="${1:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}"
DATA="$ROOT/qilylean/site-data.json"
SEARCH_EXPECTED=760
FAIL=0

[ -f "$DATA" ] || { echo "失败 事实来源缺失: $DATA"; exit 1; }

TERM_COUNT=$(python3 -c "import json;print(json.load(open('$DATA'))['terminology']['count'])")
BRIEF_COUNT=$(python3 -c "import json;print(json.load(open('$DATA'))['briefings']['count'])")
TOOLS_COUNT=$(python3 -c "import json;print(json.load(open('$DATA'))['tools']['count'])")
LATEST_DATE=$(python3 -c "import json;print(json.load(open('$DATA'))['briefings']['latest']['date'])")
LATEST_TITLE=$(python3 -c "import json;print(json.load(open('$DATA'))['briefings']['latest']['title'])")
LATEST_SUMMARY=$(python3 -c "import json;print(json.load(open('$DATA'))['briefings']['latest']['summary'])")
LATEST_URL=$(python3 -c "import json;print(json.load(open('$DATA'))['briefings']['latest']['url'])")

BRIEF_DATES=$(grep -o -E 'data-date="[0-9]{4}-[0-9]{2}-[0-9]{2}"' "$ROOT/briefs/index.html" | cut -d'"' -f2 | sort)
CARD_COUNT=$(printf '%s\n' "$BRIEF_DATES" | grep -c .)
EARLIEST_DATE=$(printf '%s\n' "$BRIEF_DATES" | head -n 1)
LATEST_CARD=$(printf '%s\n' "$BRIEF_DATES" | tail -n 1)
ok() { echo "通过 $1"; }
bad() { echo "失败 $1"; FAIL=1; }
check_eq() { # $1 描述 $2 期望 $3 实际
  if [ "$2" = "$3" ]; then ok "$1 ($3)"; else bad "$1：期望 [$2]，实际 [$3]"; fi
}
check_has() { # $1 描述 $2 文件 $3 精确字符串
  if grep -q -F -- "$3" "$2"; then ok "$1"; else bad "$1：在 $2 中未找到 [$3]"; fi
}
check_no() { # $1 描述 $2 文件 $3 不应出现的字符串
  if grep -q -F -- "$3" "$2"; then bad "$1：在 $2 中仍存在过期值 [$3]"; else ok "$1"; fi
}
val() { # $1 文件 $2 PCRE
  grep -o -P "$2" "$1" | head -n 1
}

TRUST="$ROOT/trust/index.html"
HOME_PAGE="$ROOT/index.html"
KNOW="$ROOT/knowledge/index.html"
BRIEFS="$ROOT/briefs/index.html"

echo "事实来源 $DATA：术语 $TERM_COUNT，简报 $BRIEF_COUNT，最新 $LATEST_DATE，最早 $EARLIEST_DATE，工具 $TOOLS_COUNT，搜索 $SEARCH_EXPECTED"

# 1. 信任页
check_eq "信任页术语数" "$TERM_COUNT" "$(val "$TRUST" 'data-trust-stat="terminology">\K[^<]+')"
check_eq "信任页简报数" "$BRIEF_COUNT" "$(val "$TRUST" 'data-trust-stat="briefs">\K[^<]+')"
check_eq "信任页最早日期" "$EARLIEST_DATE" "$(val "$TRUST" 'data-trust-stat="earliest-date">\K[^<]+')"
check_eq "信任页最新日期" "$LATEST_DATE" "$(val "$TRUST" 'data-trust-stat="latest-date">\K[^<]+')"
check_eq "信任页搜索索引" "$SEARCH_EXPECTED" "$(val "$TRUST" 'data-trust-stat="search">\K[^<]+')"
check_eq "信任页同步版本" "$LATEST_DATE" "$(val "$TRUST" 'data-trust-sync-version>\K[^<]+')"
check_has "信任页最新简报链接" "$TRUST" "href=\"$LATEST_URL\""
check_has "信任页最新简报标题" "$TRUST" "打开${LATEST_DATE}精选简报"
check_no "信任页无过期日期" "$TRUST" "2026-11-21"

# 2. 首页
check_has "首页术语数" "$HOME_PAGE" "<strong>${TERM_COUNT}项</strong>"
check_has "首页简报数" "$HOME_PAGE" "<strong>${BRIEF_COUNT}篇</strong>"
check_has "首页最新日期" "$HOME_PAGE" "$LATEST_DATE"
check_no "首页无过期术语数" "$HOME_PAGE" "<strong>195项</strong>"

# 3. 知识页
check_eq "知识页术语数" "$TERM_COUNT" "$(val "$KNOW" 'data-site-count="terminology">\K[0-9]+')"
check_eq "知识页简报数" "$BRIEF_COUNT" "$(val "$KNOW" 'data-site-count="briefings">\K[0-9]+')"
check_eq "知识页工具数" "$TOOLS_COUNT" "$(val "$KNOW" 'data-site-count="tools">\K[0-9]+')"
check_has "知识页术语词典" "$KNOW" "全站术语词典｜${TERM_COUNT}项"
check_eq "知识页最新日期属性" "$LATEST_DATE" "$(val "$KNOW" 'data-latest-brief-date="\K[^"]+')"
check_has "知识页最新更新句" "$KNOW" "最新精选更新至 $LATEST_DATE"
check_has "知识页最新简报 meta" "$KNOW" "最新精选：$LATEST_DATE｜$LATEST_TITLE"
check_eq "知识页最新简报标题" "$LATEST_TITLE" "$(val "$KNOW" 'data-latest-brief-title>\K[^<]+')"
check_eq "知识页最新简报摘要" "$LATEST_SUMMARY" "$(val "$KNOW" 'data-latest-brief-summary>\K[^<]+')"
check_eq "知识页最新简报链接" "$LATEST_URL" "$(val "$KNOW" 'data-latest-brief-link[^>]*href="\K[^"]+')"
check_no "知识页无过期日期" "$KNOW" "2026-11-26"
check_no "知识页无过期标题" "$KNOW" "让改善走在制造之前"

# 4. 简报索引页
check_eq "简报页声明总数" "$BRIEF_COUNT" "$(val "$BRIEFS" 'data-qily-brief-total="\K[^"]+')"
check_eq "简报页卡片数" "$BRIEF_COUNT" "$CARD_COUNT"
check_eq "简报页最新卡片" "$LATEST_DATE" "$LATEST_CARD"
check_has "简报页当前篇数" "$BRIEFS" "当前 ${BRIEF_COUNT} 篇精选"
check_no "简报页无过期篇数" "$BRIEFS" "当前 390 篇精选"

if [ "$FAIL" -eq 0 ]; then
  echo "门禁通过：全部回退值与 site-data.json 一致，可以发布。"
  exit 0
else
  echo "门禁未通过：存在过期回退值，禁止发布。请先更新 HTML 回退值后重新运行本脚本。"
  exit 1
fi
