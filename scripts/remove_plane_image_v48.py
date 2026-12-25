#!/usr/bin/env python3
# v48: delete homepage plane model image, keep video (no poster).
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IMG = 'QilyLean-cn-Cinematic.png'
VIDEO = 'QilyLean-Flight-V2-Web.mp4'


def strip_plane(s):
    s = re.sub(r'<img\b[^>]*' + re.escape(IMG) + r'[^>]*>', '', s, flags=re.I)
    s = re.sub(r'\s+poster=(["\'])[^"\']*' + re.escape(IMG) + r'[^"\']*\1', '', s, flags=re.I)
    return s


def patch_cn():
    p = ROOT / 'scripts' / 'cn_checklist_patch.py'
    s = p.read_text(encoding='utf-8', errors='ignore')
    orig = s
    # fix_video: strip poster instead of adding plane poster
    s = s.replace("tag = re.sub(r'\\s+poster=([\"\\'])[^\"\\']*\\1', '', tag, flags=re.I) if False else tag", 'tag')
    if 'v48 plane image removed' not in s:
        s = s.replace("def fix_video(m):", "def fix_video(m):  # v48 plane image removed, keep video without poster", 1)
        s = re.sub(r"if CN_IMG in tag and 'hero-video' not in tag:\n\s+return tag\n", lambda m: "tag = re.sub(r'\\s+poster=([\"\\'])[^\"\\']*\\1', '', tag, flags=re.I)\n    if 'hero-video' not in tag:\n        return tag\n", s, count=1)
    # clean_html: strip plane img on homepage only
    if 'strip plane image v48' not in s:
        s = s.replace("    s = apply_filing(s)\n", "    s = apply_filing(s)\n    if rel == 'index.html':  # strip plane image v48, keep video\n        s = re.sub(r'<img\\b[^>]*QilyLean-cn-Cinematic\\.png[^>]*>', '', s, flags=re.I)\n        s = re.sub(r'\\s+poster=([\"\\'])[^\"\\']*QilyLean-cn-Cinematic\\.png[^\"\\']*\\1', '', s, flags=re.I)\n", 1)
    # check(): plane image must be gone, video kept
    s = s.replace("if CN_IMG not in idx:", "if CN_IMG in idx:")
    s = s.replace("errors.append('cn-image not in index.html')", "errors.append('v48 plane image still in index.html')")
    if s != orig:
        p.write_text(s, encoding='utf-8')
        return True
    return False


def main():
    changed = []
    p = ROOT / 'index.html'
    s = p.read_text(encoding='utf-8', errors='ignore')
    t = strip_plane(s)
    if t != s:
        p.write_text(t, encoding='utf-8')
        changed.append('index.html')
    if patch_cn():
        changed.append('scripts/cn_checklist_patch.py')
    print('v48 changed:', changed)
    idx = p.read_text(encoding='utf-8', errors='ignore')
    errors = []
    if IMG in idx:
        errors.append('plane image/poster still in index.html')
    if 'qily-plane-video' not in idx or '<video' not in idx:
        errors.append('video lost from index.html')
    ns = {'__name__': 'cn_checklist_patch_v48'}
    exec((ROOT / 'scripts' / 'cn_checklist_patch.py').read_text(encoding='utf-8'), ns)
    cn = ns['clean_html'](idx, 'index.html')
    if IMG in cn:
        errors.append('CN simulation: plane image/poster remains')
    if '<video' not in cn:
        errors.append('CN simulation: video lost')
    if errors:
        print('v48 GATE FAILED')
        for e in errors:
            print(' -', e)
        sys.exit(1)
    print('v48 gate ok: plane image removed, video kept')


if __name__ == '__main__':
    main()
