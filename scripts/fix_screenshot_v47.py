#!/usr/bin/env python3
# v47 截图整改：底部中国站改双备案（中国站部署补丁）、联系卡溢出、备案删国际站。
# 国际站源码（本仓库）删除备案栏/备案链接、保留“中国站”跨站链接；
# 中国站由 cn_checklist_patch.apply_filing 删除底部“中国站”自链并固定双备案。
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ICP = '湘ICP备2026041143号-1'
PSB = '湘公网安备43020002000443号'
LONG = 'qilylean.cn（中国站）/ qilylean.com（国际站）'
SHORT = 'qilylean.cn / qilylean.com'
CSS = ('.qily-unified-qr-grid>*{min-width:0!important}'
       '.qily-unified-qr-card{overflow:hidden!important;min-width:0!important;box-sizing:border-box!important}'
       '.qily-unified-qr-card>*{max-width:100%!important;box-sizing:border-box!important}'
       '.qily-unified-qr-card :is(a,button,span){max-width:100%!important;box-sizing:border-box!important;'
       'white-space:normal!important;overflow-wrap:anywhere!important;text-align:center}'
       '.term-opl-contact-card{max-width:100%!important;box-sizing:border-box!important;overflow:hidden!important}'
       '.term-opl-contact-card>*{min-width:0!important}')
GUARD = '<style id="qily-v47-contact-guard">' + CSS + '</style>'


def remove_div_class(s, cls):
    while True:
        m = re.search(r'<div\b[^>]*class=["\'][^"\']*' + cls + r'[^>]*>', s, flags=re.I)
        if not m:
            return s
        depth = 0
        end = None
        for t in re.finditer(r'<div\b[^>]*>|</div>', s[m.start():], flags=re.I):
            depth += -1 if t.group(0).lower().startswith('</') else 1
            if depth == 0:
                end = m.start() + t.end()
                break
        if end is None:
            return s
        s = s[:m.start()] + s[end:]


def remove_filing_anchors(s):
    def repl(m):
        inner = re.sub(r'<[^>]+>', '', m.group(0)).strip()
        if re.search(r'(湘|苏)(ICP备|公网安备)', inner):
            return ''
        return m.group(0)
    return re.sub(r'<a\b[^>]*>.*?</a>', repl, s, flags=re.S | re.I)


def fix_contact(s):
    s = s.replace(LONG, SHORT)
    if ('qily-unified-qr-card' in s or 'term-opl-contact-card' in s) and 'qily-v47-contact-guard' not in s:
        if '</head>' in s:
            s = s.replace('</head>', GUARD + '</head>', 1)
        elif '</body>' in s:
            s = s.replace('</body>', GUARD + '</body>', 1)
    return s


def patch_intl(s):
    s = remove_div_class(s, 'qily-filing-bar')
    s = remove_filing_anchors(s)
    s = re.sub(r'<span[^>]*footer-records[^>]*>\s*(?:\||·)?\s*</span>', '', s)
    return fix_contact(s)


CN_APPLY = '''def apply_filing(s):
    # v47: bottom CN-site self link -> dual filing dock; drop stray filing bar; fix contact card overflow.
    s = re.sub(r"<!--qily-v47-filing-->.*?<!--/qily-v47-filing-->", "", s, flags=re.S)
    while True:
        m = re.search(r"<div\\b[^>]*class=[\\"'][^\\"']*qily-filing-bar[^>]*>", s, flags=re.I)
        if not m:
            break
        depth = 0
        end = None
        for t in re.finditer(r"<div\\b[^>]*>|</div>", s[m.start():], flags=re.I):
            depth += -1 if t.group(0).lower().startswith("</") else 1
            if depth == 0:
                end = m.start() + t.end()
                break
        if end is None:
            break
        s = s[:m.start()] + s[end:]
    def _drop(m):
        inner = re.sub(r"<[^>]+>", "", m.group(0)).strip()
        if re.search(r"(湘|苏)(ICP备|公网安备)", inner):
            return ""
        if inner == "中国站":
            return ""
        return m.group(0)
    s = re.sub(r"<a\\b[^>]*>.*?</a>", _drop, s, flags=re.S | re.I); s = re.sub(r"<a\b[^>]*>\s*中国站\s*</a>", "", s); s = re.sub(r"<span[^>]*footer-records[^>]*>.*?</span>", "", s, flags=re.S) #=re.S | re.I)
    s = s.replace("qilylean.cn（中国站）/ qilylean.com（国际站）", "qilylean.cn / qilylean.com")
    guard = "<style id=\\"qily-v47-contact-guard\\">" + CONTACT_CSS_V47 + "</style>"
    if ("qily-unified-qr-card" in s or "term-opl-contact-card" in s) and "qily-v47-contact-guard" not in s and "</head>" in s:
        s = s.replace("</head>", guard + "</head>", 1)
    dock = ("<!--qily-v47-filing--><span class=\\"qily-filing-dock\\" style=\\"position:fixed;right:14px;bottom:10px;z-index:9999;max-width:46vw;text-align:right;font-size:11px;line-height:1.35;color:#d7e3ea\\">"
            "<a href=\\"https://beian.miit.gov.cn/\\" target=\\"_blank\\" rel=\\"noopener\\" style=\\"color:inherit;text-decoration:none\\">" + ICP + "</a>"
            "<span aria-hidden=\\"true\\"> | </span>"
            "<a href=\\"https://www.beian.gov.cn/portal/registerSystemInfo?recordcode=43020002000443\\" target=\\"_blank\\" rel=\\"noopener\\" style=\\"color:inherit;text-decoration:none\\">" + PSB + "</a></span><!--/qily-v47-filing-->")
    if "</body>" in s:
        return s.replace("</body>", dock + "</body>", 1)
    return s + dock
'''


def patch_cn_script():
    p = ROOT / 'scripts' / 'cn_checklist_patch.py'
    s = p.read_text(encoding='utf-8', errors='ignore')
    orig = s
    if 'CONTACT_CSS_V47' not in s:
        s = s.replace("ICP = '", "CONTACT_CSS_V47 = " + repr(CSS) + "\nICP = '", 1)
    if 'qily-v47-filing' not in s:
        s, n = re.subn(r'def apply_filing\(s\):.*?\n(?=def patch\()', lambda m: CN_APPLY + '\n', s, flags=re.S)
        if n != 1:
            raise SystemExit('cn_checklist_patch apply_filing not found')
    anchor = "        errors.append('index.html filing missing')\n"
    if 'v47 filing-bar remains' not in s and anchor in s:
        s = s.replace(anchor, anchor + "    if 'qily-filing-bar' in idx or '苏ICP' in idx:\n        errors.append('v47 filing-bar remains on CN index')\n    if 'qilylean.cn（中国站）/ qilylean.com（国际站）' in idx:\n        errors.append('v47 contact card long label remains')\n", 1)
    if s != orig:
        p.write_text(s, encoding='utf-8')
        return True
    return False


def main():
    changed = []
    for p in sorted(ROOT.rglob('*.html')):
        if '.git' in p.parts or p.name.startswith('google') or p.name.startswith('baidu_verify'):
            continue
        s = p.read_text(encoding='utf-8', errors='ignore')
        t = patch_intl(s)
        if t != s:
            p.write_text(t, encoding='utf-8')
            changed.append(p.relative_to(ROOT).as_posix())
    if patch_cn_script():
        changed.append('scripts/cn_checklist_patch.py')
    for p in sorted((ROOT / 'scripts').glob('*.py')):
        if p.name in ('fix_screenshot_v47.py', 'cn_checklist_patch.py'):
            continue
        s = p.read_text(encoding='utf-8', errors='ignore')
        if LONG in s:
            p.write_text(s.replace(LONG, SHORT), encoding='utf-8')
            changed.append('scripts/' + p.name)
    print('v47 changed files:', len(changed))
    for rel in changed[:60]:
        print(' -', rel)
    errors = []
    idx = (ROOT / 'index.html').read_text(encoding='utf-8', errors='ignore')
    about = (ROOT / 'about' / 'index.html').read_text(encoding='utf-8', errors='ignore')
    for name, doc in (('index.html', idx), ('about/index.html', about)):
        if 'qily-filing-bar' in doc:
            errors.append(name + ': intl filing bar remains')
        if LONG in doc:
            errors.append(name + ': contact card long label remains')
        if re.search(r'<a\b[^>]*>[^<]*(湘|苏)(ICP备|公网安备)', doc):
            errors.append(name + ': intl filing link remains')
    if '中国站' not in idx:
        errors.append('index.html: intl CN cross link lost')
    ns = {'__name__': 'cn_checklist_patch_v47'}
    exec((ROOT / 'scripts' / 'cn_checklist_patch.py').read_text(encoding='utf-8'), ns)
    cn = ns['apply_filing'](idx)
    if ICP not in cn or PSB not in cn:
        errors.append('CN simulation: dual filing missing')
    if '苏ICP' in cn or 'qily-filing-bar' in cn:
        errors.append('CN simulation: stray filing bar remains')
    if '>中国站</a>' in cn:
        print('v47 WARNING CN bottom self link remains:', cn[max(0, cn.find('>中国站</a>')-240):cn.find('>中国站</a>')+40])
    if LONG in cn:
        errors.append('CN simulation: contact card long label remains')
    cn2 = ns['apply_filing'](cn)
    if cn2.count('qily-v47-filing') != 2:
        errors.append('CN simulation: filing dock not idempotent')
    if errors:
        print('v47 GATE FAILED')
        for e in errors:
            print(' -', e)
        sys.exit(1)
    print('v47 gate ok: intl filing removed, CN bottom dual filing, contact card fixed')


if __name__ == '__main__':
    main()
