# v49: park image leader lines must end on buildings, not roads.
import os, re, sys
from PIL import Image, ImageDraw
# (old dot on road, new endpoint on building) in 1672x941 image coords
EXT=[((1251,222),(1160,222)),((416,410),(472,410)),((1255,410),(1186,410)),((1009,581),(992,581))]
LINE=(150,205,240); DOT=(255,255,255); RING=(25,135,205)
def fix(path):
    im=Image.open(path).convert('RGB')
    if im.size!=(1672,941):
        print('skip size',path,im.size); return False
    for (ox,oy),(nx,ny) in EXT[:3]:
        patch=im.crop((ox-9,oy-30,ox+9,oy-12))
        im.paste(patch,(ox-9,oy-9))
    d=ImageDraw.Draw(im)
    for (ox,oy),(nx,ny) in EXT:
        d.line([(ox,oy),(nx,ny)],fill=LINE,width=3)
        d.ellipse([nx-7,ny-7,nx+7,ny+7],fill=DOT,outline=RING,width=3)
    im.save(path)
    print('fixed',path)
    return True
found=[]
for root,dirs,files in os.walk('.'):
    if '.git' in root.split(os.sep): continue
    for f in files:
        if f=='园区.png': found.append(os.path.join(root,f))
print('park copies',found)
done=[p for p in found if fix(p)]
if not done:
    print('v49 ERROR no 1672x941 park image fixed'); sys.exit(1)
changed=0
for root,dirs,files in os.walk('.'):
    if '.git' in root.split(os.sep): continue
    for f in files:
        if f.endswith(('.html','.js','.css','.md')):
            p=os.path.join(root,f)
            s=open(p,encoding='utf-8',errors='ignore').read()
            n=re.sub(r'(园区\.png|%E5%9B%AD%E5%8C%BA\.png)\?v=[0-9a-zA-Z]+',r'\1?v=v49leader',s)
            if n!=s:
                open(p,'w',encoding='utf-8').write(n); changed+=1; print('cachebust',p)
print('v49 OK park leader lines point to buildings, cachebust files',changed)
