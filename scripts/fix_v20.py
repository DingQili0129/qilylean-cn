
import os, re, sys
ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
css_all = open(os.path.join(ROOT, "site-content-axis-v1.css"), encoding="utf-8", errors="ignore").read()
i = css_all.rfind("/*dual-fix-20261219v20")
assert i >= 0, "v20 css not found in synced site-content-axis-v1.css"
CSS = css_all[i:].strip()
marker = "dual-fix-20261219v20"
changed = 0
inline = 0
for dp, dn, fn in os.walk(ROOT):
    if ".git" in dp:
        continue
    for name in fn:
        if name != "index.html":
            continue
        p = os.path.join(dp, name)
        t = open(p, encoding="utf-8", errors="ignore").read()
        o = t
        t = re.sub(r"(site-content-axis-v1[.]css[?]v=)[A-Za-z0-9._-]+", r"\g<1>dual-fix-20261219v20", t)
        if marker + "-inline" not in t and "</head>" in t:
            t = t.replace("</head>", '<style id="dual-fix-20261219v20-inline">' + CSS + "</style></head>", 1)
            inline += 1
        if t != o:
            open(p, "w", encoding="utf-8").write(t)
            changed += 1
for rel in ["assets/source-content/site-content-axis-v1.css"]:
    p = os.path.join(ROOT, rel)
    if os.path.exists(p):
        t = open(p, encoding="utf-8", errors="ignore").read()
        if marker not in t:
            open(p, "a", encoding="utf-8").write(chr(10) + CSS + chr(10))
print("fix_v20 changed", changed, "inline", inline)
