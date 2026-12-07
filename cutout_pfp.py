from PIL import Image, ImageFilter
import numpy as np
from scipy import ndimage
im=np.array(Image.open('pfp.png').convert('RGB')).astype(float)
H,W,_=im.shape
bg=np.median(np.concatenate([im[:200,:200].reshape(-1,3),im[:200,-200:].reshape(-1,3)]),axis=0)
d=np.sqrt(((im-bg)**2).sum(2))
# background = bg-coloured pixels connected to the top/side edges
lab,_n=ndimage.label(d<28)
edge=set(lab[0,:])|set(lab[:int(H*.8),0])|set(lab[:int(H*.8),-1]); edge.discard(0)
back=np.isin(lab,list(edge))
yy,xx=np.mgrid[0:H,0:W]
r,g,b=im[...,0],im[...,1],im[...,2]
# trapped navy pockets between hair spikes (head area only)
pocket=(yy<700)&(b-r>30)&(r<85)&(g<100)&(b<165)&~((xx>490)&(xx<770)&(yy>380))
back=back|(pocket&ndimage.binary_dilation(back,iterations=14))
# soft matte only in a thin band next to the background
band=ndimage.binary_dilation(back,iterations=3)
a=np.ones((H,W))
a[band]=np.clip((d[band]-14)/70,0,1)
a[back]=0
# remove old navy spill from edge pixels
soft=(a>0)&(a<1)
fg=im.copy()
fg[soft]=np.clip((im[soft]-(1-a[soft][:,None])*bg)/np.maximum(a[soft][:,None],.25),0,255)
al=np.array(Image.fromarray((a*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6)))
out=Image.fromarray(np.dstack([fg.astype(np.uint8),al]),'RGBA')
out.save('pfp-cutout.png',optimize=True)
chk=Image.new('RGBA',out.size,(16,20,43,255)); chk.alpha_composite(out); chk.convert('RGB').save('chk.png')
print(out.size,bg)
