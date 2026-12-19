import os,re,sys,glob
root=sys.argv[1] if len(sys.argv)>1 else '.'
ICP='湘ICP备2026041143号-1';PSB='湘公网安备43020002000443号'
filing='<div class="cn-filing"><a href="https://beian.miit.gov.cn/" target="_blank" rel="noopener">'+ICP+'</a> <a href="https://beian.mps.gov.cn/#/query/webSearch?code=43020002000443" target="_blank" rel="noopener">'+PSB+'</a></div>'
cnvids=[os.path.basename(x) for x in glob.glob(os.path.join(root,'*cn*.mp4'))+glob.glob(os.path.join(root,'*CN*.mp4'))]
cnvid=cnvids[0] if cnvids else ''
print('cn exclusive video',cnvid or 'none-use-poster')
changed=0
for base,dirs,fs in os.walk(root):
    dirs[:]=[d for d in dirs if d not in ('.git','.github','scripts')]
    for f in fs:
        if not f.endswith('.html'): continue
        p=os.path.join(base,f);s=open(p,encoding='utf-8',errors='ignore').read();o=s
        s=re.sub(r'<style[^>]*id="home-dual-layout"[^>]*>.*?</style>','',s,flags=re.S)
        s=re.sub(r'<style[^>]*id="dual-fix[^"]*"[^>]*>.*?</style>','',s,flags=re.S)
        s=re.sub(r'<a\b[^>]*\bqily-ai-entry\b[^>]*>.*?</a>\s*','',s,flags=re.S|re.I)
        s=re.sub(r'<a\b[^>]*href=(["\'])(?:https?://(?:www\.)?qilylean\.(?:com|cn))?(?:/archive/profile/ai/?|/ai\.html)\1[^>]*>\s*QilyLean\s*AI[^<]*</a>\s*','',s,flags=re.S|re.I)
        s=s.replace('QilyLean-com-East.png','QilyLean-cn-Cinematic.png').replace('QilyLean-com-Cinematic.png','QilyLean-cn-Cinematic.png')
        if cnvid:
            s=s.replace('QilyLean-Flight-V2-Web.mp4',cnvid)
        else:
            s=re.sub(r'<source[^>]*QilyLean-Flight-V2-Web\.mp4[^>]*>','',s)
            s=re.sub(r'(<video[^>]*)\ssrc="[^"]*QilyLean-Flight-V2-Web\.mp4[^"]*"',r'\1 poster="/QilyLean-cn-Cinematic.png"',s)
        if '<footer' in s and '</footer>' in s:
            if ICP not in s or PSB not in s:
                s=s.replace('</footer>',filing+'</footer>',1)
        if s!=o:
            open(p,'w',encoding='utf-8').write(s);changed+=1
print('cn checklist changed files',changed)
idx=open(os.path.join(root,'index.html'),encoding='utf-8',errors='ignore').read()
term=open(os.path.join(root,'archive/knowledge/terminology/index.html'),encoding='utf-8',errors='ignore').read()
cards=term.count('class="term-card"')
checks={'dual-filing':ICP in idx and PSB in idx,'cn-image':'QilyLean-cn-Cinematic.png' in idx,'no-com-image':'QilyLean-com-East.png' not in idx and 'QilyLean-com-Cinematic.png' not in idx,'no-com-video':'QilyLean-Flight-V2-Web.mp4' not in idx,'no-clone-layout':'home-dual-layout' not in idx and 'dual-fix-v42-embedded' not in idx,'no-ai-entry':'qily-ai-entry' not in idx,'terms-239':cards==239,'cn-image-file':os.path.exists(os.path.join(root,'QilyLean-cn-Cinematic.png'))}
print('GATE',checks,'cards',cards)
assert all(checks.values()),checks
print('CN-CHECKLIST-GATE-OK')
