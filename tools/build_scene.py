import numpy as np, cv2, glob, json
from PIL import Image, ImageFilter, ImageEnhance
from rembg import remove, new_session
OUT='/home/claude/alan_website_v2/scene/'
S=new_session('isnet-general-use')
src=Image.open(glob.glob('/home/claude/alan_website_v2/photos/029_*.jpg')[0])  # placeholder (not used)
p=Image.open('/home/claude/p027.jpg').convert('RGB')
IW,IH=2560,1442
bg=p.resize((IW,IH),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2))
B=np.asarray(bg).astype(float)
C=B.copy()
# --- statyw z kadru Flow
st=Image.open('/mnt/user-data/uploads/d2619419-image.jpg').convert('RGB')
tm=np.asarray(Image.open('/home/claude/layers/mask_isnet-general-use.png').convert('L')).astype(float)/255
ys,xs=np.where(tm>0.3);x0,x1,y0,y1=xs.min()-6,xs.max()+6,ys.min()-6,ys.max()+6
T=np.asarray(st).astype(float)[y0:y1,x0:x1].copy();A=tm[y0:y1,x0:x1].copy()
# odkażenie krawędzi: kolory pasa krawędziowego z wnętrza (bez jasnej mgły z tła Flow)
inner=(A>0.97).astype('uint8')
band=((A>0.02)&(A<=0.97)).astype('uint8')*255
T=cv2.inpaint(T.astype('uint8'),band,3,cv2.INPAINT_TELEA).astype(float)
A=np.clip((A-0.08)/0.92,0,1)
# LCD: kadr z postacią (aparat celuje w nią)
L=(1861-x0,275-y0,141,117)
cx,cy=720,430;cw,ch=760,int(760*117/141)
view=p.crop((cx-cw//2,cy-ch//2,cx+cw//2,cy+ch//2)).resize((L[2],L[3]),Image.LANCZOS)
v=np.asarray(view).astype(float)*0.62+18      # ekran: ciemniej, mniejszy kontrast
v=cv2.GaussianBlur(v,(0,0),.5)
T[L[1]:L[1]+L[3],L[0]:L[0]+L[2]]=v
# korekta pod światło z tyłu: ciemniej, chłodny kontur od słońca (prawo-góra)
Tg=T*0.58+10
a=(A>0.5).astype(float)
def shift(m,dx,dy):
    return np.roll(np.roll(m,dy,0),dx,1)
rim=np.clip(a-shift(a,-7,6),0,1)            # krawędzie zwrócone w prawo/górę
rim=cv2.GaussianBlur(rim,(0,0),2.2)*a
Tg=Tg+rim[...,None]*np.array([205,205,200])
# zostaw LCD jaśniejszy niż korpus
Tg[L[1]:L[1]+L[3],L[0]:L[0]+L[2]]=v
Tg=np.clip(Tg,0,255)
# skala i pozycja
th=y1-y0;target=0.70*IH;s=target/th
nw,nh=int((x1-x0)*s),int(th*s)
Ti=cv2.GaussianBlur(cv2.resize(Tg,(nw,nh),interpolation=cv2.INTER_AREA),(0,0),.8);Ai=cv2.resize(A,(nw,nh),interpolation=cv2.INTER_AREA)
feetY=int(IH*0.935);ox=int(IW*0.745-nw/2);oy=feetY-nh
fg=np.zeros((IH,IW,4));
ya,yb=max(0,oy),min(IH,oy+nh);xa,xb=max(0,ox),min(IW,ox+nw)
fg[ya:yb,xa:xb,:3]=Ti[ya-oy:yb-oy,xa-ox:xb-ox];fg[ya:yb,xa:xb,3]=Ai[ya-oy:yb-oy,xa-ox:xb-ox]*255
# ziarno jak w zdjęciu
g=np.random.default_rng(5).normal(0,9,(IH,IW,1));fg[...,:3]=np.clip(fg[...,:3]+g*(fg[...,3:]>0),0,255)
Image.fromarray(fg.astype('uint8'),'RGBA').save(OUT+'fg.webp','WEBP',quality=90,method=6)
# cień statywu na piasku: słońce z tyłu po prawej → cień do widza i w lewo
am=fg[...,3]/255
M=np.float32([[1,0.9,-0.9*feetY],[0,-0.38,1.38*feetY]])
sh=cv2.warpAffine(am,M,(IW,IH))
sh=cv2.GaussianBlur(sh,(0,0),5)*0.5+cv2.GaussianBlur(sh,(0,0),16)*0.25
# styk stóp z piaskiem
rows=am[feetY-40:feetY+4]
cols=np.where(rows.max(0)>0.4)[0]
groups=np.split(cols,np.where(np.diff(cols)>8)[0]+1)
cs=np.zeros_like(am)
for gp in groups:
    if len(gp)<4: continue
    fx=int(gp.mean());cv2.ellipse(cs,(fx,feetY-2),(int(len(gp)*0.9)+6,9),0,0,360,1,-1)
cs=cv2.GaussianBlur(cs,(0,0),5)*0.7
sh=np.clip(sh+cs,0,0.85)
C=C*(1-sh[...,None])
Image.fromarray(np.clip(C,0,255).astype('uint8')).save(OUT+'bg.jpg',quality=86,optimize=True,progressive=True)
lcd=dict(x=round(ox+L[0]*s,1),y=round(oy+L[1]*s,1),w=round(L[2]*s,1),h=round(L[3]*s,1))
print(json.dumps(dict(IW=IW,IH=IH,LCD=lcd,scale=s)))
comp=Image.open(OUT+'bg.jpg').convert('RGBA');comp.alpha_composite(Image.open(OUT+'fg.webp'))
comp.convert('RGB').resize((1280,721)).save('/home/claude/comp027.jpg')
