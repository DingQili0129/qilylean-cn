import os, re, sys
root = sys.argv[1] if len(sys.argv) > 1 else '.'
changed = removed = 0
shield = '<style id="qily-ai-entry-shield-20261219">#floatDock a[href*="/archive/profile/ai/"],#floatDock a[href="/ai.html"],.footer-actions a[href*="/archive/profile/ai/"],.footer-actions a[href="/ai.html"],a.qily-ai-entry{display:none!important;visibility:hidden!important;pointer-events:none!important}</style>'
pat_class = re.compile(r'<a\b[^>]*\bqily-ai-entry\b[^>]*>.*?</a>\s*', re.S | re.I)
pat_btn = re.compile(r'<a\b[^>]*href=(["\'])(?:https?://(?:www\.)?qilylean\.(?:com|cn))?(?:/archive/profile/ai/?|/ai\.html)\1[^>]*>\s*QilyLean\s*AI[^<]*</a>\s*', re.S | re.I)
for base, dirs, fs in os.walk(root):
    dirs[:] = [d for d in dirs if d not in ('.git', '.github')]
    for f in fs:
        if not f.endswith('.html'):
            continue
        p = os.path.join(base, f)
        s = open(p, encoding='utf-8', errors='ignore').read()
        o = s
        s, n1 = pat_class.subn('', s)
        s, n2 = pat_btn.subn('', s)
        removed += n1 + n2
        if 'qily-ai-entry-shield-20261219' not in s and '</head>' in s:
            s = s.replace('</head>', shield + '</head>', 1)
        if s != o:
            open(p, 'w', encoding='utf-8').write(s)
            changed += 1
print('ai-entry-remove changed', changed, 'anchors removed', removed)
