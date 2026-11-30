# PX15 feasibility test: build 法甲 from the owner's own 墨甲 pixels (ramp remap by material, brim removed, horn added). Prototype only.
import numpy as np, colorsys, sys
from PIL import Image
R='/home/claude/repo/art/px/qin-chibi/pixellab/characters/Idle_2/Idle/rotations/'
D=['south','south-east','east','north-east','north','north-west','west','south-west']
hx=lambda h:tuple(int(h[i:i+2],16) for i in (1,3,5))
RAMP={'lac':['#110d19','#1b0f20','#241626','#2f1e2d','#3c364f','#4b4561','#705265'],
      'cloth':['#57546d','#888d99','#aeb2b7','#c5c8cb','#dcd3bd','#e6e9e6','#f2ecd9'],
      'silver':['#3c364f','#57546d','#81809b','#8c97a7','#aeb2b7','#cbd2e4','#eff3f4'],
      'horn':['#5e3d27','#76512c','#97723d','#c19348','#f1c76c']}
def group(c):
    h,s,v=colorsys.rgb_to_hsv(*[x/255 for x in c])
    if v<0.13: return 'ink'
    if s<0.18: return 'grey'
    if 0.02<h<0.09 and v>0.75 and s<0.55: return 'skin'
    if h<0.03 or h>0.9: return 'red'
    if h<0.095: return 'orange'
    if h<0.17: return 'yellow'
    return 'dark'
MAP={'orange':'lac','yellow':'silver','red':'cloth'}
def lum(c): return 0.2126*c[0]+0.7152*c[1]+0.0722*c[2]
def remap(a):
    out=a.copy(); cols={}
    for y,x in zip(*np.where(a[...,3]>0)):
        c=tuple(int(v) for v in a[y,x,:3]); cols.setdefault(group(c),set()).add(c)
    table={}
    for g,t in MAP.items():
        src=sorted(cols.get(g,[]),key=lum); ramp=RAMP[t]
        for i,c in enumerate(src): table[c]=hx(ramp[min(len(ramp)-1,int(i*len(ramp)/max(1,len(src))))])
    for y,x in zip(*np.where(a[...,3]>0)):
        c=tuple(int(v) for v in a[y,x,:3])
        if c in table: out[y,x,:3]=table[c]
    return out
def reshape(a):
    al=a[...,3]>0; rows=np.where(al.any(1))[0]; top=rows.min()
    w=[int(al[y].sum()) for y in range(64)]
    brim=max(range(top,top+22),key=lambda y:w[y])                    # widest hat row
    face=range(brim+3,brim+8)
    x0=min(np.where(al[y])[0].min() for y in face)-1; x1=max(np.where(al[y])[0].max() for y in face)+1
    out=a.copy()
    for y in range(top,brim+3):
        k=(brim+2-y)/(brim+2-top+1e-6)                               # dome narrows toward the top
        out[y,:max(0,int(x0+3*k*k))]=0; out[y,int(x1-3*k*k)+1:]=0
    return out,(top,brim,x0,x1)
def ink_edge(a):
    al=a[...,3]>0; out=a.copy()
    for y in range(64):
        for x in range(64):
            if al[y,x] and any(not(0<=y+dy<64 and 0<=x+dx<64) or not al[y+dy,x+dx] for dy,dx in ((0,1),(1,0),(0,-1),(-1,0))): out[y,x]=(0,1,5,255)
    return out
strip=np.zeros((128,512,4),np.uint8)
for i,d in enumerate(D):
    a=np.array(Image.open(R+d+'.png').convert('RGBA')); strip[:64,i*64:(i+1)*64]=a
    b,(top,brim,x0,x1)=reshape(remap(a)); b=ink_edge(b); strip[64:,i*64:(i+1)*64]=b
bg=Image.new('RGBA',(512,128),(160,100,83,255)); bg.alpha_composite(Image.fromarray(strip))
bg.resize((2048,512),Image.NEAREST).convert('RGB').save('out/kit_test.png')
