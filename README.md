# QilyLean 国际站静态站点源码

本仓库仅承担国际站 GitHub Pages 发布。中国站 qilylean.cn 独立由腾讯云管理、发布与验收；不得另建中国站 GitHub 仓库、不得将中国站候选分支合并到国际站 main、不得用历史同步工作流中转。两站共同遵循合规前提、可视化第一追求及知识含金量基本原则。

**Public repository:** 本仓库为公开仓库，禁止提交账号、密码、Token、私钥、Cookie 或敏感内部信息。

## 当前发布关系（2026-12-25）

- **GitHub Pages production:** https://qilylean.com/
- **GitHub Pages source:** branch `main`, directory `/(root)`, custom domain `qilylean.com`, HTTPS enforced.
- **China site (Tencent Cloud):** https://qilylean.cn/
- **Canonical for the international homepage:** https://qilylean.com/
- `hreflang=zh-CN` 指向中国站，`zh` 指向国际站，`en`、`x-default` 指向国际知识入口；保留国际站的域名、备案差异与非商业公开知识分享定位。

## 国际站版本治理

1. 所有整改在已验收的完整国际站文件树基础上建立候选版本，禁止空树、探针或中国站分支覆盖 main。
2. 国际站原有页面、项目证据、术语、简报、媒体、VI 和用户确认的交互必须保留。在不影响现状的前提下修改共享规则。
3. 先通过 `accepted-site-integrity` 静态完整性门禁以及实际浏览器 `interaction-visual-stability`，检查差异和回归，再进行正式合并、Pages 发布和公网复验。
4. 导航、菜单、正文的真实可点击按钮和模块统一浅金色、高对比度文字及短促视觉晃动；动画只改变视觉反馈，不能移动命中区域或父卡片。尊重减少动态效果的系统偏好。静态文本不是按钮。
5. 97条历史工作流已归档，禁止无审核恢复自动写入。只保留现行发布、巡检及门禁。中国站不受国际站发布牵连。
6. 任何回退先从已验收的完整版本定位，验证差异后原子恢复；不能强制推送、不能以旧脚本重放替代复原。

## 历史备份记录（仅用于追溯，不是当前发布基准）

- **Backed-up release:** `QL-CN-EVIDENCE-20261127.pdffix01`（腾讯云中国站于 2026-11-27 约 16:55 CST 上线）
- **Backup date:** 2026-11-27
- **Contents at backup time:** 1,465 files, 342,935,932 bytes — the complete live release directory, copied directly from the server (1,462 files from the `0809fix01` inventory plus the 3 evidence PDFs restored in this release).
- The 3 PDFs (5 + 9 + 3 = 17 pages) were byte-exact against the `.com` protected origin copy; the evidence page, homepage, latest briefing, site-data.json and lecture player script matched their known SHA-256 values.
- **Repo root = site root:** `index.html` is at the repo root, so the repository root is directly servable as a static site.

## How it was obtained

Direct copy of the live release directory on the Tencent Cloud server (`cp -aL` from `current`), plus this README and RESTORE.md. No server files were modified and no production, DNS or Tencent Cloud publish flow was touched during that copy.

The snapshot contains no `.env`, keys, tokens, credentials, logs, database dumps or git history. (The earlier `0809fix01` snapshot was built by a public crawl and verified byte-exact against the server manifest; this release continues from that inventory.)


## Resource page maintenance boundary

- resources/index.html is maintained as a factual index of public manufacturing knowledge categories; do not publish personal career-history cards, company endorsements, promotional copy, contact routes, or commercial lead-generation features.
- Preserve the `PUBLIC KNOWLEDGE INITIATIVE` entry in `resources/index.html` and its original paper at `links/hometown-manufacturing/index.html`, including all 17 lecture audio assets. Do not remove or overwrite this public-knowledge asset without explicit user approval.
- This page is published to the international GitHub Pages site. The Tencent Cloud .cn site is a separate production release; do not copy this path to .cn automatically. Review and release the China-site version separately.
- The 100-company directory dataset remains isolated in assets/cn-public-tech-directory-v1.js; resource taxonomy changes must not alter that file.

## Restore

See [RESTORE.md](RESTORE.md).
