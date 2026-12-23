import re,pathlib,sys
items=[('首页','/'),('能力体系','/archive/profile/capabilities/'),('改善工具','/archive/profile/tools/'),('精益生产','/lean/'),('代表项目','/notes/'),('信任中心','/trust/'),('知识资产','/knowledge/'),('资源协同','/resources/'),('关于我们','/about/')]
def header(path):
 nav=''
 for t,h in items:
  active=(h==path or (h!='/' and path.startswith(h)))
  style='flex:0 0 auto!important;padding:6px 12px!important;font-size:15px!important;white-space:nowrap!important;color:#123;text-decoration:none!important;'
  if active: style+='background:#0f4b5a!important;color:#fff!important;border-radius:999px!important'
  nav+=f'<a href="{h}" style="{style}">{t}</a>'
 return f'<style>.qily-cn-translate__provider{{display:none!important}}.qily-cn-translate{{position:static!important}}</style><header class="site-header" style="width:100%!important;padding:0!important;margin:0!important;overflow:visible!important"><div class="header-inner" style="display:grid!important;grid-template-columns:230px minmax(0,1fr) 170px;column-gap:16px!important;width:min(1180px,calc(100% - 32px))!important;max-width:none!important;margin:0 auto!important;align-items:center!important;box-sizing:border-box!important;position:relative!important;left:auto!important;transform:none!important"><a class="brand" href="/" style="white-space:nowrap!important">QilyLean | <span>启力精益</span></a><nav id="qilyCnPrimaryNavigation" style="display:flex!important;justify-content:space-between!important;flex-wrap:nowrap!important;width:100%!important;overflow:visible!important">{nav}</nav><div id="qilyCnTranslateV3" class="qily-cn-translate" style="justify-self:end!important;width:150px!important;position:static!important"></div></div></header>'
for f in sys.argv[1:]:
 p=pathlib.Path(f); t=p.read_text(); path='/'+str(p.parent)+'/' if p.name=='index.html' and str(p.parent)!='.' else '/'
 t2=re.sub(r'<header class="site-header".*?</header>',header(path),t,count=1,flags=re.S)
 t2=re.sub(r'<script id="qilyNavAxisJs20261222">.*?</script>','',t2,flags=re.S)
 if t2!=t: p.write_text(t2); print(f)
