#!/usr/bin/env python3
# v46 中国站：清公开AI入口文案（保留术语与AI页本身）、换中国站专属图、无专属视频则移除共享视频留海报、阻断门禁。
# 用法：python3 scripts/cn_checklist_patch.py [root]  清理后校验，失败退出1阻断发布
#       python3 scripts/cn_checklist_patch.py --check [root]  只校验，按根目录 CNAME 区分国际站
import hashlib, html, json, pathlib, re, sys
from html.parser import HTMLParser
from urllib.parse import parse_qs, unquote, urlsplit
CHECK = '--check' in sys.argv
ARGS = [a for a in sys.argv[1:] if a != '--check']
ROOT = pathlib.Path(ARGS[0] if ARGS else '.')
CONTACT_CSS_V47 = '.qily-unified-qr-grid>*{min-width:0!important}.qily-unified-qr-card{overflow:hidden!important;min-width:0!important;box-sizing:border-box!important}.qily-unified-qr-card>*{max-width:100%!important;box-sizing:border-box!important}.qily-unified-qr-card :is(a,button,span){max-width:100%!important;box-sizing:border-box!important;white-space:normal!important;overflow-wrap:anywhere!important;text-align:center}.term-opl-contact-card{max-width:100%!important;box-sizing:border-box!important;overflow:hidden!important}.term-opl-contact-card>*{min-width:0!important}'
ICP = '湘ICP备2026041143号-1'
PSB = '湘公网安备43020002000443号'
FILING = '<div class="qily-filing-bar" style="text-align:center;padding:14px 12px;font-size:13px;line-height:1.8;color:#5b6b72;background:#f4f7f7;border-top:1px solid #e3ebec"><a href="https://beian.miit.gov.cn/" target="_blank" rel="noopener" style="color:#5b6b72;text-decoration:none">' + ICP + '</a> | <a href="https://beian.mps.gov.cn/#/query/webSearch?code=43020002000443" target="_blank" rel="noopener" style="color:#5b6b72;text-decoration:none">' + PSB + '</a></div>'
CN_IMG = 'QilyLean-cn-Cinematic.png'
BANNED_IMAGES = ['QilyLean-com-East.png', 'QilyLean-com-Cinematic.png', '国际站飞机模型.png', '中国站飞机模型.png']
SHARED_VIDEO = 'QilyLean-Flight-V2-Web.mp4'
EXEMPT_AI = {'archive/profile/ai/index.html', 'ai.html'}
AI_PATTERNS = [
    r'<style[^>]*id=["\']qily-ai-entry-shield["\'][^>]*>.*?</style>',
    r'<a\b[^>]*class=["\'][^"\']*qily-ai-entry[^"\']*["\'][^>]*>.*?</a>',
    r'<a\b[^>]*class=["\'][^"\']*qily-route-action[^"\']*["\'][^>]*>\s*<strong>QilyLean AI</strong>.*?</a>',
    r'<a\b[^>]*href=["\'][^"\']*/archive/profile/ai/?(?:[?#][^"\']*)?["\'][^>]*>.*?</a>',
    r'<a\b[^>]*href=["\'][^"\']*/ai\.html(?:[?#][^"\']*)?["\'][^>]*>\s*(?:<[^>]+>\s*)?QilyLean AI.*?</a>',
    r'<(?:a|button)\b[^>]*>\s*(?:<[^>]+>\s*)?QilyLean AI\s*(?:</[^>]+>\s*)?</(?:a|button)>',
]
def read(p):
    try:
        return p.read_text(errors='ignore')
    except Exception:
        return ''
def strip_ai(s):
    for pat in AI_PATTERNS:
        s = re.sub(pat, '', s, flags=re.I | re.S)
    return s
def fix_video(m):  # v48 plane image removed, keep video without poster
    tag = m.group(0)
    if CN_IMG not in tag and 'hero-video' not in tag:
        return tag
    if 'poster=' in tag:
        tag = re.sub(r'poster=["\'][^"\']*["\']', 'poster="/' + CN_IMG + '"', tag)
    else:
        tag = tag[:-1] + ' poster="/' + CN_IMG + '">'
    tag = re.sub(r'\s+(autoplay|loop|controls)(=["\'][^"\']*["\'])?', '', tag, flags=re.I)
    if 'preload=' in tag:
        tag = re.sub(r'preload=["\'][^"\']*["\']', 'preload="none"', tag)
    else:
        tag = tag[:-1] + ' preload="none">'
    return tag
def clean_html(s, rel):
    if rel not in EXEMPT_AI:
        s = strip_ai(s)
    for b in BANNED_IMAGES:
        s = s.replace(b, CN_IMG)
    s = s.replace('qilylean.com/' + CN_IMG, 'qilylean.cn/' + CN_IMG)
    s = re.sub(r'<source\b[^>]*' + re.escape(SHARED_VIDEO) + r'[^>]*>', '', s, flags=re.I)
    s = re.sub(r'\s+src=["\'][^"\']*' + re.escape(SHARED_VIDEO) + r'["\']', '', s, flags=re.I)
    s = re.sub(r'<video\b[^>]*>', fix_video, s, flags=re.I)
    s = s.replace('飞机品牌形象与飞行视频', '中国站专属飞机品牌形象')
    s = s.replace('QilyLean飞机品牌飞行视频', 'QilyLean中国站专属品牌图')
    return s
def apply_filing(s):
    # v47: bottom CN-site self link -> dual filing dock; drop stray filing bar; fix contact card overflow.
    s = re.sub(r"<!--qily-v47-filing-->.*?<!--/qily-v47-filing-->", "", s, flags=re.S)
    while True:
        m = re.search(r"<div\b[^>]*class=[\"'][^\"']*qily-filing-bar[^>]*>", s, flags=re.I)
        if not m:
            break
        depth = 0
        end = None
        for t in re.finditer(r"<div\b[^>]*>|</div>", s[m.start():], flags=re.I):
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
    s = re.sub(r"<a\b[^>]*>.*?</a>", _drop, s, flags=re.S | re.I); s = re.sub(r"<a[^>]*>\s*中国站\s*</a>", "", s); s = re.sub(r"<span[^>]*footer-records[^>]*>.*?</span>", "", s, flags=re.S) #=re.S | re.I)
    s = re.sub(r"qilylean\.cn\s*[（(]中国站[）)]\s*/\s*qilylean\.com\s*[（(]国际站[）)]\s*", "qilylean.cn", s)  # v50 delete intl part
    s = s.replace(">qilylean.cn / qilylean.com</a>", ">qilylean.cn</a>")
    guard = "<style id=\"qily-v47-contact-guard\">" + CONTACT_CSS_V47 + "</style>"
    if ("qily-unified-qr-card" in s or "term-opl-contact-card" in s) and "qily-v47-contact-guard" not in s and "</head>" in s:
        s = s.replace("</head>", guard + "</head>", 1)
    dock = ("<!--qily-v47-filing--><span class=\"qily-filing-dock\" style=\"position:fixed;right:14px;bottom:10px;z-index:9999;max-width:46vw;text-align:right;font-size:11px;line-height:1.35;color:#d7e3ea\">"
            "<a href=\"https://beian.miit.gov.cn/\" target=\"_blank\" rel=\"noopener\" style=\"color:inherit;text-decoration:none\">" + ICP + "</a>"
            "<span aria-hidden=\"true\"> | </span>"
            "<a href=\"https://www.beian.gov.cn/portal/registerSystemInfo?recordcode=43020002000443\" target=\"_blank\" rel=\"noopener\" style=\"color:inherit;text-decoration:none\">" + PSB + "</a></span><!--/qily-v47-filing-->")
    if "</body>" in s:
        return s.replace("</body>", dock + "</body>", 1)
    return s + dock

def patch():
    changed = []
    for p in sorted(ROOT.rglob('*.html')):
        if '.git' in p.parts:
            continue
        rel = p.relative_to(ROOT).as_posix()
        s = read(p)
        t = apply_filing(clean_html(s, rel))
        if t != s:
            p.write_text(t)
            changed.append(rel)
    for ext in ('*.js', '*.json'):
        for p in sorted(ROOT.rglob(ext)):
            if '.git' in p.parts or 'qilylean-ai' in p.name:
                continue
            s = read(p)
            t = s
            for b in BANNED_IMAGES:
                t = t.replace(b, CN_IMG)
            t = t.replace('qilylean.com/' + CN_IMG, 'qilylean.cn/' + CN_IMG)
            t = t.replace(SHARED_VIDEO, '')
            if t != s:
                p.write_text(t)
                changed.append(p.relative_to(ROOT).as_posix())
    print('v46 patched files:', len(changed))
    for rel in changed[:80]:
        print(' -', rel)
    return changed
def check():
    errors = []
    idx = read(ROOT / 'index.html')
    if CN_IMG in idx:
        errors.append('index.html missing CN exclusive image ' + CN_IMG)
    if ICP not in idx or PSB not in idx:
        errors.append('index.html filing missing')
    if 'qily-filing-bar' in idx or '苏ICP' in idx:
        errors.append('v47 filing-bar remains on CN index')
    if 'qilylean.cn（中国站）/ qilylean.com（国际站）' in idx:
        errors.append('v47 contact card long label remains')
    about = read(ROOT / 'about/index.html')
    if re.search(r'qilylean\.cn\s*[（(]中国站[）)]\s*/\s*qilylean\.com', about):
        errors.append('v50 contact card intl label remains on about')
    if '>qilylean.cn / qilylean.com</a>' in about:
        errors.append('v50 contact card dual label remains on about')
    for term in ('能力体系', '信任中心', '知识资产'):
        if term not in idx:
            errors.append('index.html nav missing ' + term)
    img = ROOT / CN_IMG
    if not img.exists() or img.stat().st_size < 10000:
        errors.append('CN exclusive image file missing or too small: ' + CN_IMG)
    files = []
    for ext in ('*.html', '*.js', '*.json'):
        files.extend(sorted(ROOT.rglob(ext)))
    for p in files:
        if '.git' in p.parts or 'qilylean-ai' in p.name:
            continue
        rel = p.relative_to(ROOT).as_posix()
        s = read(p)
        for b in BANNED_IMAGES:
            if b in s:
                errors.append(rel + ': non-CN image remains ' + b)
        if SHARED_VIDEO in s:
            errors.append(rel + ': shared video remains ' + SHARED_VIDEO)
        if p.suffix == '.html' and rel not in EXEMPT_AI:
            if re.search(r'<a\b[^>]*href=["\'][^"\']*/archive/profile/ai/', s, flags=re.I):
                errors.append(rel + ': public AI entry link remains')
            if re.search(r'class=["\'][^"\']*qily-ai-entry', s, flags=re.I):
                errors.append(rel + ': qily-ai-entry remains')
            if re.search(r'<a\b[^>]*>\s*(?:<[^>]+>\s*)?QilyLean AI\s*(?:</[^>]+>\s*)?</a>', s, flags=re.I | re.S):
                errors.append(rel + ': QilyLean AI entry copy remains')
    term = read(ROOT / 'archive/knowledge/terminology/index.html')
    if term and '239' not in term:
        errors.append('terminology 239 missing')
    if term and '人工' not in term and 'AI' not in term:
        errors.append('terminology AI terms missing (must be retained)')
    if not (ROOT / 'archive/profile/ai/index.html').exists() and not (ROOT / 'ai.html').exists():
        errors.append('AI chat page missing (must be retained, only public entry copy is cleared)')
    if errors:
        print('CN-AI-EXCLUSIVE-GATE FAIL v46')
        for e in errors[:120]:
            print(' -', e)
        return 1
    print('CN-AI-EXCLUSIVE-GATE PASS v46: no public AI entry copy, CN exclusive image only, no shared video, terminology retained')
    return 0
class HomeTags(HTMLParser):
    """Inspect actual elements, ignoring inline CSS and JavaScript."""
    def __init__(self):
        super().__init__()
        self.videos = []
        self.nav = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'video':
            self.videos.append(attrs)
        if tag == 'a' and attrs.get('href') and 'data-qily-nav-key' in attrs:
            self.nav.add(attrs['data-qily-nav-key'])


def check_com_terms(errors):
    directory = '/archive/knowledge/terminology/'
    terms = read(ROOT / directory.lstrip('/') / 'index.html')
    cards = re.findall(r'<article\b[^>]*\bdata-term-card\b[^>]*>.*?</article>', terms, re.S | re.I)
    targets = set()
    for card in cards:
        tag = card.split('>', 1)[0]
        slug = re.search(r'\bdata-term-slug="([^"]+)"', tag)
        code = re.search(r'class="term-code">([^<]+)<', card)
        if not slug or not code or ' id="term-' + slug[1] + '"' not in tag:
            errors.append('invalid terminology card id, slug or code')
            continue
        targets.add(('term-' + slug[1], html.unescape(code[1]).strip()))
    if len(cards) != 239 or len({anchor for anchor, _ in targets}) != 239:
        errors.append('expected 239 terminology cards with unique anchors')
    if ('term-ai', 'AI') not in targets or '人工智能' not in terms:
        errors.append('AI terminology must be retained')
    try:
        manifest = json.loads(read(ROOT / 'archive/content-manifest.json'))
        linked = set()
        for row in manifest['terms']:
            url = urlsplit(row['url'])
            query = parse_qs(url.query).get('term', [])
            if url.scheme or url.netloc or url.path != directory or len(query) != 1:
                errors.append('invalid terminology search URL: ' + row['url'])
                continue
            linked.add((unquote(url.fragment), query[0]))
        if len(manifest['terms']) != 239 or linked != targets:
            errors.append('search terms do not match all 239 card codes and anchors')
        paths = {urlsplit(row['url']).path.rstrip('/') for row in manifest['items']}
        if '/archive/ai' not in paths or paths & {'/archive/profile/ai', '/ai.html'}:
            errors.append('search must retain AI knowledge and exclude chat entry')
    except (ValueError, KeyError, TypeError) as exc:
        errors.append('invalid content manifest: ' + str(exc))


def check_com():
    """Read-only GitHub Pages checks. The mainland release uses check() separately."""
    errors = []
    idx = read(ROOT / 'index.html')
    home = HomeTags()
    home.feed(idx)
    home.close()
    if not {'capabilities', 'trust', 'knowledge'} <= home.nav:
        errors.append('index.html missing primary navigation links')
    if any(image in idx for image in BANNED_IMAGES) or 'AI助手' in idx:
        errors.append('index.html aircraft still image or AI promotion remains')
    video = home.videos[0] if len(home.videos) == 1 else {}
    if (not {'controls', 'playsinline'} <= video.keys() or 'poster' in video
            or (video.get('src') or '').split('?')[0] != '/' + SHARED_VIDEO):
        errors.append('index.html requires one inline international video with controls and no poster')
    movie = ROOT / SHARED_VIDEO
    # Pin the accepted 24-second film, not an empty placeholder or the China-site path.
    expected = '46584cabe5821fdc604da4a1dccb9fd6ee2c01a190ab432c92c6cd3838e149cf'
    if not movie.is_file() or hashlib.sha256(movie.read_bytes()).hexdigest() != expected:
        errors.append('missing or unverified international film: ' + SHARED_VIDEO)
    for p in ROOT.rglob('*'):
        if '.git' in p.parts or p.suffix not in {'.html', '.js', '.json', '.css'}:
            continue
        rel = p.relative_to(ROOT).as_posix()
        s = p.read_text(encoding='utf-8')
        if any(token in s for token in (CN_IMG, '中国站飞机模型.png', 'QilyLean-CN-Flight', 'ICP备', '公网安备')):
            errors.append(rel + ': China-only media or filing found')
        if p.suffix != '.html':
            continue
        for footer in re.findall(r'<footer\b[^>]*>.*?</footer>', s, re.I | re.S):
            if '中国站' in footer or 'qilylean.cn' in footer:
                errors.append(rel + ': China-site footer link remains')
        if rel not in EXEMPT_AI and (
                re.search(r'<a\b[^>]*href=["\'][^"\']*/(?:archive/profile/ai/?|ai\.html)(?:[?#][^"\']*)?["\']', s, re.I)
                or re.search(r'class=["\'][^"\']*qily-ai-entry', s, re.I)
                or re.search(r'<(?:a|button)\b[^>]*>\s*(?:<[^>]+>\s*)?QilyLean AI\s*(?:</[^>]+>\s*)?</(?:a|button)>', s, re.I)):
            errors.append(rel + ': public AI chat entry remains')
    chat = read(ROOT / 'archive/profile/ai/index.html')
    if 'class="chat"' not in chat or 'qilylean-ai.js' not in chat or not (ROOT / 'qilylean-ai.js').is_file():
        errors.append('AI chat page and script must be retained')
    check_com_terms(errors)
    if errors:
        print('COM-AI-EXCLUSIVE-GATE FAIL:', len(errors))
        for error in errors[:20]:
            print(' -', error)
        return 1
    print('COM-AI-EXCLUSIVE-GATE PASS: international film, footer, AI knowledge and 239 search targets')
    return 0


if __name__ == '__main__':
    cname = ROOT / 'CNAME'
    if CHECK and cname.is_file() and cname.read_bytes().strip() == b'qilylean.com':
        sys.exit(check_com())
    if not CHECK:
        patch()
    sys.exit(check())
