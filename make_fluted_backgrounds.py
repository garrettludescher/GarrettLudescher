import numpy as np
from PIL import Image, ImageOps
from scipy import ndimage
W,H=1080,1350; U='images/source/'
# slide -> (image, crop focus x, crop focus y, mirror, zoom)
plan={"Main":("sagittal-mri-head",.45,.40,False,1.0),"Profile":("blood-vessels-poster",.30,.52,False,1.15),"Menu":("spine-brain-plate",.40,.45,False,1.0),
"Loans":("heart-lungs-engraving",.5,.5,False,1.0),"Sponsors":("brain-scan-collage",.5,.45,False,1.0),"Disclaimer":("neck-chest-engraving",.5,.5,True,1.0),"Follow":("blood-vessels-poster",.72,.52,False,1.15)}
BLUE=np.array([0,150,255.])
rng=np.random.default_rng(5)
edges=[0]
while edges[-1]<W: edges.append(edges[-1]+int(rng.choice([22,28,34,40,46])))
edges=np.array(edges,float)
yy,xx=np.mgrid[0:H,0:W].astype(float)
idx=np.searchsorted(edges,xx[0],side='right')-1
L=edges[idx]; R=edges[idx+1]; w=R-L
local=np.repeat(((xx[0]-L)/w-0.5)[None,:],H,0); wid=np.repeat(w[None,:],H,0)
sx=np.clip(xx-local*wid*0.9,0,W-1); sy=np.clip(yy+local*10,0,H-1)
bright=np.exp(-((local+0.5)/0.05)**2); dark=np.exp(-((local-0.47)/0.05)**2)
curve=1+0.10*np.cos(local*np.pi)-0.05
for n,(f,fx,fy,mir,z) in plan.items():
    im=ImageOps.grayscale(Image.open(U+f+'.jpg'))
    if np.array(im).mean()>110: im=ImageOps.invert(im)
    if mir: im=ImageOps.mirror(im); fx=1-fx if n!="Disclaimer" else fx
    im=ImageOps.autocontrast(im,cutoff=1)
    s=max(W/im.width,H/im.height)*z; im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
    l=int(np.clip(fx*im.width-W/2,0,im.width-W)); t=int(np.clip(fy*im.height-H/2,0,im.height-H))
    g=ndimage.gaussian_filter(np.array(im.crop((l,t,l+W,t+H)),float)/255,2.2)
    gs=np.clip((g-0.05)/0.95,0,1)
    rgb=gs[...,None]*np.array([240,240,240.])
    hot=np.clip((gs-0.8)/0.2,0,1)**1.6
    rgb=rgb*(1-0.45*hot[...,None])+hot[...,None]*np.array([30,160,255.])*0.9
    # darken so text reads, stronger behind the centre
    vig=np.exp(-(((xx-W/2)/(W*.55))**2+((yy-H/2)/(H*.55))**2))
    rgb*= (0.34-0.14*vig)[...,None]
    out=np.stack([ndimage.map_coordinates(rgb[...,c],[sy,sx],order=1) for c in range(3)],-1)
    sheen=np.exp(-(((xx*0.6+yy-900)/170)**2))
    out=out*curve[...,None]+bright[...,None]*(22+70*sheen)[...,None]*np.array([.7,.88,1.])-dark[...,None]*16+sheen[...,None]*np.array([20,60,110.])*0.28
    out=ndimage.gaussian_filter1d(out,2.0,axis=0)
    Image.fromarray(np.clip(out,0,255).astype(np.uint8)).save(f'images/backgrounds/bg-{n}.jpg',quality=90)
