# QilyLean 双站静态站点源码

本仓库是 QilyLean 双站的公开静态站点源码仓库，同时承担中国站源码镜像／备份和国际域名 GitHub Pages 发布源两项职责。

**Public repository:** 本仓库当前为 Public。不要把它描述为 Private backup，也不要在仓库中提交密码、Token、私钥、Cookie、MFA 恢复码或其他凭据。

## 当前发布关系（2026-12-03 已核实）

- **GitHub Pages production:** https://qilylean.com/
- **GitHub Pages source:** branch `main`, directory `/(root)`, custom domain `qilylean.com`, HTTPS enforced.
- **China site (Tencent Cloud):** https://qilylean.cn/
- 本仓库的根目录由 GitHub Pages 发布到 `qilylean.com`；中国站 `qilylean.cn` 仍由腾讯云独立承载和发布。
- 本仓库也保存从腾讯云中国站发布目录同步的源码镜像／备份。将中国站版本同步到本仓库并合并到 `main`，会触发 GitHub Pages 更新 `.com`；这不会自动部署腾讯云上的 `.cn`。

## 域名与 SEO 规则（不要误改）

当前根目录首页是中文站点内容镜像，两个域名承担不同角色：

- **Canonical for the Chinese-language homepage:** https://qilylean.cn/
- 首页 `hreflang="zh-CN"` 指向 `.cn`；`hreflang="en"` 和 `x-default` 指向 `https://qilylean.com/global-knowledge/`。
- `CNAME` 保持 `qilylean.com`；`robots.txt` 的 sitemap 和 `sitemap.xml` 使用 `.com` 地址。
- **不要仅因 CNAME 是 `.com` 就把中文首页 canonical 自动改成 `.com`。** Canonical 与 Pages 发布域名是不同配置，变更前必须完成双站内容、语言版本和 SEO 关系核对。

## 当前镜像版本记录

- **Backed-up release:** `QL-CN-EVIDENCE-20261127.pdffix01`（腾讯云中国站于 2026-11-27 约 16:55 CST 上线）
- **Backup date:** 2026-11-27
- **Contents at backup time:** 1,465 files, 342,935,932 bytes — the complete live release directory, copied directly from the server (1,462 files from the `0809fix01` inventory plus the 3 evidence PDFs restored in this release).
- The 3 PDFs (5 + 9 + 3 = 17 pages) were byte-exact against the `.com` protected origin copy; the evidence page, homepage, latest briefing, site-data.json and lecture player script matched their known SHA-256 values.
- **Repo root = site root:** `index.html` is at the repo root, so the repository root is directly servable as a static site.

## How it was obtained

Direct copy of the live release directory on the Tencent Cloud server (`cp -aL` from `current`), plus this README and RESTORE.md. No server files were modified and no production, DNS or Tencent Cloud publish flow was touched during that copy.

The snapshot contains no `.env`, keys, tokens, credentials, logs, database dumps or git history. (The earlier `0809fix01` snapshot was built by a public crawl and verified byte-exact against the server manifest; this release continues from that inventory.)

## Sync and release rules

1. A future `.cn` release must first pass Tencent Cloud production acceptance.
2. Sync the accepted `.cn` source snapshot to a dedicated Git branch; record release date and source commit SHA.
3. Review the diff and run the repository preflight checks before merging to `main`.
4. Merging to `main` updates the GitHub Pages site at `qilylean.com`; verify the live `.com` site after deployment.
5. Tencent Cloud `.cn` remains a separate production release and must be verified independently. A GitHub Pages deployment is not proof that `.cn` was deployed.

## Resource page maintenance boundary

- resources/index.html is maintained as a factual index of public manufacturing knowledge categories; do not publish personal career-history cards, company endorsements, promotional copy, contact routes, or commercial lead-generation features.
- Preserve the `PUBLIC KNOWLEDGE INITIATIVE` entry in `resources/index.html` and its original paper at `links/hometown-manufacturing/index.html`, including all 17 lecture audio assets. Do not remove or overwrite this public-knowledge asset without explicit user approval.
- This page is published to the international GitHub Pages site. The Tencent Cloud .cn site is a separate production release; do not copy this path to .cn automatically. Review and release the China-site version separately.
- The 100-company directory dataset remains isolated in assets/cn-public-tech-directory-v1.js; resource taxonomy changes must not alter that file.

## Restore

See [RESTORE.md](RESTORE.md).
