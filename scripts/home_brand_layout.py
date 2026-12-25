#!/usr/bin/env python3
"""Apply the home gallery and project spacing fix to a staged site copy only.

Run with a staging directory. The default is a read-only check. --apply
updates index.html in that directory and does not fetch assets or deploy.
Both host-specific East images and all navigation targets are preserved.
"""
import argparse
import re
from pathlib import Path

MARK = 'qily-home-brand-20261218-r1'
STYLE = """<style id="qily-home-brand-20261218-r1">
/* The action and all three project tiles share one measured gap. */
#qily-project-stack {
  --project-gap: 14px;
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: var(--project-gap);
  min-width: 0;
  width: 100%;
}
#qily-project-stack .qily-home-conversion-actions {
  display: flex !important;
  align-items: center;
  justify-content: flex-start;
  height: auto !important;
  margin: 0 !important;
  padding: 0 !important;
}
#qily-project-stack .qily-home-conversion-actions a.primary {
  position: static !important;
  inset: auto !important;
  transform: none !important;
  margin: 0 !important;
}
#qily-project-stack .qily-home-project-visual {
  gap: var(--project-gap) !important;
  margin: 0 !important;
  width: 100%;
}
/* Keep the original title outside each independently framed medium. */
#qily-home-brand-extension .qily-brand-motion-gallery {
  --caption-space: 12px;
  gap: var(--caption-space) !important;
}
#qily-home-brand-extension .qily-brand-motion-gallery__panel > h3.qily-brand-motion-gallery__label {
  margin: 0 0 var(--caption-space) !important;
  padding: 0 !important;
  background: transparent !important;
  border: 0 !important;
  box-shadow: none !important;
  text-align: left !important;
}
#qily-home-brand-extension .qily-brand-motion-gallery__panel > h3.qily-brand-motion-gallery__label > span {
  font-size: 21px !important;
  font-weight: 400 !important;
  letter-spacing: .035em !important;
  color: #b88b45 !important;
  -webkit-text-fill-color: #b88b45 !important;
}
#qily-home-brand-extension .qily-brand-motion-gallery__video-frame {
  margin: 0 !important;
  box-shadow: none !important;
}
#qily-home-brand-extension .qily-plane-video {
  display: block !important;
  width: 100% !important;
  height: auto !important;
  margin: 0 !important;
  object-fit: contain;
}
@media (max-width: 768px) {
  #qily-home-brand-extension .qily-brand-motion-gallery { --caption-space: 9px; }
}
main .aud-band .aud-grid .aud-card a.aud-btn {
  background: #fff !important;
  color: #073c47 !important;
  border: 1px solid #caa15f !important;
  transition: background-color .2s ease;
}
main .aud-band .aud-grid .aud-card a.aud-btn:is(:hover, :focus-visible, :active) {
  background: #ffe39b !important;
  color: #073c47 !important;
  border-color: #caa15f !important;
}
@media (prefers-reduced-motion: no-preference) {
  main .aud-band .aud-grid .aud-card a.aud-btn:is(:hover, :focus-visible) {
    animation: qily-aud-wiggle .45s ease-in-out;
  }
  @keyframes qily-aud-wiggle {
    0%, 100% { transform: translateX(0) rotate(0); }
    25% { transform: translateX(-2px) rotate(-1deg); }
    50% { transform: translateX(2px) rotate(1deg); }
    75% { transform: translateX(-1px) rotate(-.5deg); }
  }
}
</style>"""

def require(ok, label):
    if not ok:
        raise ValueError('Homepage guard failed: ' + label)

def single(rx, html):
    matches = list(re.finditer(rx, html, re.S))
    require(len(matches) == 1, rx[:62] + ' matched ' + str(len(matches)))
    return matches[0]

BUTTON = r'<a\b(?=[^>]*\bclass=["\x27]?aud-btn\b)[^>]*>'
ACTION = r'<div class="qily-home-conversion-actions">\s*<a\b[^>]*>查看代表案例</a>\s*</div>'
FIGURE = r'<figure class="qily-home-project-visual"[^>]*>.*?</figure>'
TITLE = '<h3 class="qily-brand-motion-gallery__label"><span>BRAND VISION</span>'
PANEL = '<div class="qily-brand-motion-gallery__panel">'
INLINE = r"""\s+style=(?:"[^"]*"|'[^']*'|[^\s>]+)"""

def check(s):
    require(s.count(MARK) == 1 and STYLE in s, 'missing shared home style')
    require(s.count(PANEL+TITLE) == 2, 'both labels must be panel children')
    require(TITLE+'以制造工程为翼</h3>' in s and TITLE+'让专业能力抵达更多工厂</h3>' in s, 'title text')
    require(s.count('class="qily-brand-motion-gallery__label"') == 2, 'duplicate title')
    require(s.count('class="qily-plane-video"') == 1 and 'QilyLean-Flight-V2-Web.mp4' in s, 'flight video')
    require(re.search(r'QilyLean-(cn|com)-East\.png', s), 'East image')
    require(len(re.findall(BUTTON, s)) == 3, 'role count')
    require(all('style=' not in a for a in re.findall(BUTTON, s)), 'role inline style')
    require('<div id="qily-project-stack">'+single(ACTION,s).group()+single(FIGURE,s).group()+'</div>' in s, 'CTA and project tiles')
    require('gap: var(--project-gap)' in s and '--project-gap: 14px;' in s, 'tile spacing')

def patch(s):
    if MARK in s:
        check(s)
        return s
    original = s
    require(s.count('</head>') == 1, 'head')
    # Only extract the existing, localized CTA. Keep the three tiles intact.
    action = single(ACTION, s).group()
    figure = single(FIGURE, s).group()
    s = s.replace(action, '', 1).replace(figure, '<div id="qily-project-stack">'+action+figure+'</div>', 1)
    # The previous markup placed the title and video inside the still's figure.
    # Close its image-slot and panel first. Do not use a white border as spacing.
    media = single(r'</picture>\s*<h3 class="qily-brand-motion-gallery__label"[^>]*>\s*<span>BRAND VISION</span>让专业能力抵达更多工厂</h3>\s*(?:<style>\s*\.aud-btn\s*\{[^<]*</style>\s*)?(<video class="qily-plane-video"[^>]*>.*?</video>)\s*</figure>\s*</section>\s*</div>\s*</div>', s)
    video = re.sub(INLINE,'',media.group(1),count=1)
    pair = ('</picture>\n  </figure>\n</section></div></div>\n'
            + PANEL + TITLE + '让专业能力抵达更多工厂</h3>\n'
            + '<figure class="qily-brand-motion-gallery__video-frame">' + video + '</figure></div>')
    s = s[:media.start()] + pair + s[media.end():]
    s = s.replace('aria-label="飞机品牌静态形象"', 'aria-label="飞机品牌形象与飞行视频"', 1)
    def clean_role(m):
        tag = m.group()
        for style in re.findall(INLINE, tag):
            require(all(x.split(':', 1)[0].strip() in ('background','background-image','color','border')
                        for x in style.split('=', 1)[1].strip(chr(34)+chr(39)).split(';') if x.strip()), 'unexpected role style')
        return re.sub(INLINE, '', tag)
    s = re.sub(BUTTON, clean_role, s)
    # Remove the old, contradictory fixed offsets on the homepage.
    s = re.sub(r'@media\(min-width:901px\)\{html(?::root)+ body\[data-qily-site\] main \.qily-home-conversion-actions a\.primary\{top:\d+px!important\}\}\n?', '', s)
    s = re.sub(r'(\.qily-home-conversion-actions a\.primary\{)position:absolute!important;left:calc\(100% \+ clamp\(28px,4vw,64px\)\)!important;top:132px!important;', r'\1', s)
    s = s.replace('</head>', STYLE+'\n</head>', 1)
    for rx in (r'(?:href|src|poster)=[^\s>]+', r'<img\b[^>]*>', r'<script\b.*?</script>', r'<meta\b[^>]*>'):
        require(re.findall(rx, original, re.S)==re.findall(rx, s, re.S) if rx.startswith('<') else
                sorted(re.findall(rx, original, re.S))==sorted(re.findall(rx, s, re.S)), 'changed reference '+rx)
    check(s)
    return s

if __name__ == '__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('stage',type=Path)
    ap.add_argument('--apply',action='store_true')
    args=ap.parse_args()
    path=args.stage/'index.html'
    require(path.is_file() and not path.is_symlink(), 'regular staged index required')
    old=path.read_text(encoding='utf-8')
    if args.apply:
        updated=patch(old)
        if updated!=old:
            path.write_text(updated, encoding='utf-8')
    check(path.read_text(encoding='utf-8'))
    print('PASS', MARK)
