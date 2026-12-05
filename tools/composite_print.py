import numpy as np
from PIL import Image, ImageFilter
bg=Image.open('src/studio_flow.jpg').convert('RGB')
al=Image.open('photos/002_Cvx4EUmMLyB.jpg').convert('L')
dst=[(793,252),(1211,274),(1219,896),(796,911)]   # TL TR BR BL
W,H=al.size; r=(1211-793)/(906-250)
cw=int(H*r); x0=int(W*0.52-cw/2); x0=max(0,min(W-cw,x0))
al=al.crop((x0,0,x0+cw,H))
from PIL import ImageOps
al=ImageOps.autocontrast(al,cutoff=(0.5,0.3))
# homography: dst->src
def coeffs(src,dst):
    A=[];B=[]
    for (x,y),(u,v) in zip(dst,src):
        A+=[[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]];B+=[u,v]
    return np.linalg.solve(np.array(A,float),np.array(B,float))
src=[(0,0),(cw,0),(cw,H),(0,H)]
c=coeffs(src,dst)
warp=al.transform(bg.size,Image.PERSPECTIVE,tuple(c),Image.BICUBIC)
mask=Image.new('L',(cw,H),255).transform(bg.size,Image.PERSPECTIVE,tuple(c),Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.2))
B=np.asarray(bg).astype(float); A=np.asarray(warp).astype(float)[...,None]; M=np.asarray(mask).astype(float)[...,None]/255
# lighting: soft gradient taken from original print area (very blurred) -> keeps haze falloff
lum=np.asarray(bg.convert('L').filter(ImageFilter.GaussianBlur(60))).astype(float)[...,None]
shade=np.clip(lum/ (lum[575,1000]+1e-3),0.75,1.35)
# tone: print blacks lifted like original (paper black ~ 38), whites ~ 205
A2=18+np.power(A/255,1.25)*(185-18)
A2=A2*shade
haze=np.asarray(bg.filter(ImageFilter.GaussianBlur(40))).astype(float)
A3=A2*0.9+haze.mean(axis=2,keepdims=True)*0.1
tint=np.array([1.0,1.0,1.02])
out=B*(1-M)+np.clip(A3*tint,0,255)*M
Image.fromarray(out.astype('uint8')).save('studio.jpg',quality=86,optimize=True,progressive=True)
