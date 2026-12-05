import numpy as np, cv2, glob, json
from PIL import Image, ImageFilter
OUT='/home/claude/alan_website_v2/scene/'
src=Image.open(glob.glob('/home/claude/alan_website_v2/photos/082_*.jpg')[0]).convert('RGB')
CROP=(0,118,1440,928)                      # 16:9, zostaw pomost na dole
p=src.crop(CROP)
IW,IH=2560,1440
bg=p.resize((IW,IH),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,50,2))
C=np.asarray(bg).astype(float)
# statyw z kadru Flow (lustrzane odbicie → obiektyw w prawo, na postać)
st=Image.open('/mnt/user-data/uploads/d2619419-image.jpg').convert('RGB')
tm=np.asarray(Image.open('/home/claude/layers/mask_isnet-general-use.png').convert('L')).astype(float)/255
ys,xs=np.where(tm>0.3);x0,x1,y0,y1=xs.min()-6,xs.max()+6,ys.min()-6,ys.max()+6
T=np.asarray(st).astype(float)[y0:y1,x0:x1].copy();A=tm[y0:y1,x0:x1].copy()
band=((A>0.02)&(A<=0.97)).astype('uint8')*255
T=cv2.inpaint(T.astype('uint8'),band,3,cv2.INPAINT_TELEA).astype(float)
A=np.clip((A-0.08)/0.92,0,1)
L=[1861-x0,275-y0,141,117]
T=T[:,::-1].copy();A=A[:,::-1].copy();L[0]=T.shape[1]-L[0]-L[2]
# LCD: kadr z postacią
cx,cy,cw=905,560,620;ch=int(cw*L[3]/L[2])
view=src.crop((cx-cw//2,cy-ch//2,cx+cw//2,cy+ch//2)).resize((L[2],L[3]),Image.LANCZOS)
v=np.asarray(view.convert('L').convert('RGB')).astype(float)*0.7+12
# światło: flesz od widza — twardo, kontrastowo
Tg=np.clip((T-40)*1.3+44,0,255).mean(axis=2,keepdims=True).repeat(3,2)
Tg[L[1]:L[1]+L[3],L[0]:L[0]+L[2]]=v
th=y1-y0;s=0.74*IH/th
nw,nh=int(T.shape[1]*s),int(th*s)
Ti=cv2.GaussianBlur(cv2.resize(Tg,(nw,nh),interpolation=cv2.INTER_AREA),(0,0),.6)
Ai=cv2.resize(A,(nw,nh),interpolation=cv2.INTER_AREA)
feetY=int(IH*0.955);ox=int(IW*0.165-nw/2);oy=feetY-nh
fg=np.zeros((IH,IW,4))
ya,yb=max(0,oy),min(IH,oy+nh);xa,xb=max(0,ox),min(IW,ox+nw)
fg[ya:yb,xa:xb,:3]=Ti[ya-oy:yb-oy,xa-ox:xb-ox];fg[ya:yb,xa:xb,3]=Ai[ya-oy:yb-oy,xa-ox:xb-ox]*255
# ziarno jak w zdjęciu + winieta sceny (statyw dalej od środka flesza)
g=np.random.default_rng(5).normal(0,7,(IH,IW,1));fg[...,:3]=np.clip(fg[...,:3]+g*(fg[...,3:]>0),0,255)
yy,xx=np.mgrid[0:IH,0:IW];vig=np.clip(1.15-((xx-IW*.55)**2/(IW*.75)**2+(yy-IH*.5)**2/(IH*.85)**2),0.55,1)
fg[...,:3]*=vig[...,None]
Image.fromarray(fg.astype('uint8'),'RGBA').save(OUT+'fg.webp','WEBP',quality=90,method=6)
# cienie: twardy cień flesza za statywem (lekko w górę-prawo) + styk stóp
am=fg[...,3]/255
M=np.float32([[1,-0.10,0.10*feetY],[0,0.22,0.78*feetY]])
sh=cv2.GaussianBlur(cv2.warpAffine(am,M,(IW,IH)),(0,0),2.5)*0.55
rows=am[feetY-40:feetY+4];cols=np.where(rows.max(0)>0.4)[0]
cs=np.zeros_like(am)
for gp in np.split(cols,np.where(np.diff(cols)>8)[0]+1):
    if len(gp)>=4: cv2.ellipse(cs,(int(gp.mean()),feetY-2),(int(len(gp)*0.9)+5,7),0,0,360,1,-1)
sh=np.clip(sh+cv2.GaussianBlur(cs,(0,0),4)*0.75,0,0.85)
C=C*(1-sh[...,None])
Image.fromarray(np.clip(C,0,255).astype('uint8')).save(OUT+'bg.jpg',quality=86,optimize=True,progressive=True)
lcd=dict(x=round(ox+L[0]*s,1),y=round(oy+L[1]*s,1),w=round(L[2]*s,1),h=round(L[3]*s,1))
view.save('/home/claude/lcdview.png')
print(json.dumps(dict(IW=IW,IH=IH,LCD=lcd,crop=[cx-cw//2,cy-ch//2-CROP[1],cw,ch])))
c=Image.open(OUT+'bg.jpg').convert('RGBA');c.alpha_composite(Image.open(OUT+'fg.webp'));c.convert('RGB').resize((1280,720)).save('/home/claude/comp082.jpg')
