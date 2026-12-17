#!/usr/bin/env python3
"""QilyLean layout guard patch 2026-12-17.

Fixes, in any site tree passed as argv[1] (default '.'):
1. PDCA loop connector lines: reset top/right/bottom/left to auto in the
   base ::before rule so the generic card left-gold-bar positioning
   (left:0;top:0;bottom:0) cannot over-constrain P->D / D->C lines.
2. Content-axis guard: audience band / core-delivery modules are forced
   inside the 1180px content axis in every site-content-axis copy, so a
   new module cannot exceed the site-wide content frame again.
3. Cache version bumps for the two patched CSS families in all HTML.

Aborts (non-zero, no partial success claim) if an expected file or
pattern is missing: wrong-version trees must fail loudly, not silently.
Idempotent: re-running on a patched tree is a no-op success.
"""
import pathlib, re, sys

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.')
AXIS_V = '20261217-axis-guard-v11'
PDCA_V = '20261217-pdca-guard-v2'
GUARD_MARKER = 'QILY-LAYOUT-GUARD-20261217'

GUARD_BLOCK = """
/* QILY-LAYOUT-GUARD-20261217 | institutional guard, do not remove.
 * Rule: every content module lives inside the 1180px content axis.
 * New modules must reuse an axis inner class or register their inner
 * class here; padding in vw (e.g. 48px 5vw) is NOT a content frame.
 * Audience band / core-delivery were added 2026-12-16 outside the axis
 * and exceeded the frame on qilylean.com; this block pins them in. */
html body section.aud-band,
html main:where([data-cn-source-content]) section.aud-band{
  padding-left:var(--qily-content-axis-gutter,clamp(18px,2.2vw,56px))!important;
  padding-right:var(--qily-content-axis-gutter,clamp(18px,2.2vw,56px))!important;
  box-sizing:border-box!important;
}
html body .aud-in,html body .aud-main,
html main:where([data-cn-source-content]) :is(.aud-in,.aud-main){
  width:min(var(--qily-content-axis,1180px),100%)!important;
  max-width:var(--qily-content-axis,1180px)!important;
  min-width:0!important;
  margin-left:auto!important;
  margin-right:auto!important;
  box-sizing:border-box!important;
}
/* English labels in new modules use the existing eyebrow standard
 * (INDUSTRY SCENES model): 21px, #b88b45 on light, #ffe39b on dark,
 * weight 400, letter-spacing .035em. Never invent a smaller label. */
html body .aud-k,
html main:where([data-cn-source-content]) .aud-k{
  font-size:21px!important;
  color:#b88b45!important;
  -webkit-text-fill-color:#b88b45!important;
  font-weight:400!important;
  letter-spacing:.035em!important;
  line-height:1.45!important;
}
html body .aud-hero .aud-k,
html main:where([data-cn-source-content]) .aud-hero .aud-k{
  color:#ffe39b!important;
  -webkit-text-fill-color:#ffe39b!important;
}
html body section.core-delivery-compact,
html body main section:has(>.aud-grid),
html main:where([data-cn-source-content]) section.core-delivery-compact,
html main:where([data-cn-source-content]) section:has(>.aud-grid){
  width:min(var(--qily-content-axis,1180px),calc(100% - (var(--qily-content-axis-gutter,clamp(18px,2.2vw,56px)) * 2)))!important;
  max-width:var(--qily-content-axis,1180px)!important;
  min-width:0!important;
  margin-left:auto!important;
  margin-right:auto!important;
  padding-left:0!important;
  padding-right:0!important;
  box-sizing:border-box!important;
}
"""

PDCA_OLD = '::before{content:"";display:block!important;position:absolute!important;z-index:2;background:#caa15f;pointer-events:none}'
PDCA_NEW = ('::before{content:"";display:block!important;position:absolute!important;z-index:2;'
            'top:auto;right:auto;bottom:auto;left:auto;'
            'background:#caa15f;pointer-events:none}')

def fail(msg):
    print('LAYOUT-GUARD PATCH ABORT:', msg)
    sys.exit(1)

def patch_pdca():
    files = [p for p in ROOT.rglob('capability-pdca-loop-v1.css') if '.git' not in p.parts]
    if not files:
        fail('capability-pdca-loop-v1.css not found under ' + str(ROOT))
    for p in files:
        t = p.read_text(encoding='utf-8')
        if 'top:auto;right:auto;bottom:auto;left:auto' in t:
            print('pdca already patched:', p); continue
        if PDCA_OLD not in t:
            fail(f'expected PDCA base ::before pattern missing in {p} (wrong version?)')
        t = t.replace(PDCA_OLD, PDCA_NEW, 1)
        if GUARD_MARKER not in t:
            t = ('/* ' + GUARD_MARKER + ' PDCA: base ::before resets all four sides to auto; '
                 'per-card rules then set only their own sides. Never remove the reset: '
                 'the generic card gold-bar (left:0;top:0;bottom:0) otherwise '
                 'over-constrains the P->D and D->C connector lines. */\n') + t
        p.write_text(t, encoding='utf-8')
        print('pdca patched:', p)

def patch_axis():
    files = [p for p in ROOT.rglob('site-content-axis-v1.css') if '.git' not in p.parts]
    if not files:
        fail('site-content-axis-v1.css not found under ' + str(ROOT))
    for p in files:
        t = p.read_text(encoding='utf-8')
        if GUARD_MARKER in t:
            print('axis already guarded:', p); continue
        if '--qily-content-axis' not in t:
            fail(f'content-axis variable missing in {p} (wrong version?)')
        p.write_text(t.rstrip() + '\n' + GUARD_BLOCK, encoding='utf-8')
        print('axis guarded:', p)

def bump_versions():
    axis_re = re.compile(r'(site-content-axis-v1\.css\?v=)[^"\'&\s]+')
    pdca_re = re.compile(r'(capability-pdca-loop-v1\.css\?v=)[^"\'&\s]+')
    n_axis = n_pdca = n_files = 0
    for p in ROOT.rglob('*.html'):
        if '.git' in p.parts:
            continue
        try:
            t = p.read_text(encoding='utf-8')
        except (UnicodeDecodeError, OSError):
            continue
        t2, a = axis_re.subn(r'\g<1>' + AXIS_V, t)
        t2, b = pdca_re.subn(r'\g<1>' + PDCA_V, t2)
        if a or b:
            p.write_text(t2, encoding='utf-8')
            n_axis += a; n_pdca += b; n_files += 1
    print(f'version bumps: axis refs={n_axis} pdca refs={n_pdca} html files={n_files}')
    if n_axis == 0:
        fail('no site-content-axis references bumped (wrong tree?)')
    if n_pdca == 0:
        print('WARN: no capability-pdca-loop references found to bump')

def patch_wording():
    # Hunter 2026-12-17: heading addresses the reader as 您, not 你.
    n = 0
    for p in ROOT.rglob('*.html'):
        if '.git' in p.parts:
            continue
        try:
            t = p.read_text(encoding='utf-8')
        except (UnicodeDecodeError, OSError):
            continue
        if '先看与你决策' in t:
            p.write_text(t.replace('先看与你决策', '先看与您决策'), encoding='utf-8')
            n += 1
            print('wording 你->您:', p)
    print('wording files changed:', n)

def patch_homepage_dedup():
    # Hunter 2026-12-17: Hero already shows the three core-delivery
    # tags + 查看代表案例 button; the CORE DELIVERY row below repeats
    # them verbatim. Remove that row from the homepage only.
    home = ROOT / 'index.html'
    if not home.exists():
        return
    ht = home.read_text(encoding='utf-8')
    ht2 = re.sub(r'<section class="?core-delivery-compact"?[^>]*>.*?</section>', '', ht, flags=re.S)
    if ht2 != ht:
        home.write_text(ht2, encoding='utf-8')
        print('homepage CORE DELIVERY duplicate row removed')
    else:
        print('homepage dedup: row already absent')

def patch_move_enablers():
    # Hunter 2026-12-17: derivative business 04/05/06 moves from
    # homepage to capabilities page, content unchanged.
    home = ROOT / 'index.html'
    cap = ROOT / 'archive/profile/capabilities/index.html'
    if not home.exists() or not cap.exists():
        return
    ht = home.read_text(encoding='utf-8')
    ct = cap.read_text(encoding='utf-8')
    m = re.search(r'<section[^>]*id="qily-digital-enablers"[^>]*>.*?</section>', ht, flags=re.S)
    if m and 'id="qily-digital-enablers"' not in ct:
        section = m.group(0)
        anchor = re.search(r'<section[^>]*id="lecture-directory"', ct)
        if anchor:
            ct = ct[:anchor.start()] + section + ct[anchor.start():]
        else:
            ct = ct.replace('</main>', section + '</main>', 1)
        cap.write_text(ct, encoding='utf-8')
        print('enablers 04/05/06 moved to capabilities')
    if m:
        home.write_text(ht.replace(m.group(0), '', 1), encoding='utf-8')
        print('enablers section removed from homepage')
    else:
        print('enablers: homepage already clean')


if __name__ == '__main__':
    patch_pdca()
    patch_axis()
    patch_wording()
    patch_homepage_dedup()
    patch_move_enablers()
    bump_versions()
    import subprocess,sys
    subprocess.run([sys.executable,'scripts/patch_cn_compliance.py',str(ROOT)],check=True)
    print('LAYOUT-GUARD PATCH OK')
