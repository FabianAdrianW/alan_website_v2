import numpy as np, cv2, glob, os
from PIL import Image, ImageDraw, ImageFilter
from rembg import remove, new_session
OUT='/home/claude/alan_website_v2/scene/'
f0=Image.open('f_001.png').convert('RGB'); W,H=f0.size
trip=np.asarray(remove(f0,session=new_session('isnet-general-use'),only_mask=True)).astype(float)/255
# skała: grabcut z wielokąta przeskalowanego ze zdjęcia
sc=W/2576
poly=[(int(x*sc),int(y*sc)) for x,y in [(918,1438),(936,1245),(978,1192),(1180,1165),(1450,1140),(1700,1135),(1900,1150),(2195,1152),(2205,1062),(2350,1035),(2576,1028),(2576,1438)]]
poly=[(x,min(y,H)) for x,y in poly]+[(W,H)]
P=Image.new('L',(W,H),0);ImageDraw.Draw(P).polygon(poly,fill=1);P=np.asarray(P)
inner=np.asarray(Image.fromarray(P*255).filter(ImageFilter.MinFilter(45)))>0
outer=np.asarray(Image.fromarray(P*255).filter(ImageFilter.MaxFilter(31)))>0
im=cv2.cvtColor(np.asarray(f0),cv2.COLOR_RGB2BGR)
gm=np.full((H,W),cv2.GC_BGD,np.uint8);gm[outer]=cv2.GC_PR_BGD;gm[P>0]=cv2.GC_PR_FGD;gm[inner]=cv2.GC_FGD
y0=650;sub=gm[y0:].copy();cv2.grabCut(im[y0:],sub,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
rock=np.zeros((H,W),np.uint8);rock[y0:]=np.where((sub==1)|(sub==3),255,0)
rock=cv2.morphologyEx(rock,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
rock=cv2.GaussianBlur(rock.astype(float)/255,(0,0),.9)
m=np.maximum(trip,rock)
fg=f0.copy();fg.putalpha(Image.fromarray((m*255).astype('uint8')))
fg.save(OUT+'fg.webp','WEBP',quality=90,method=6)
np.save('/home/claude/vf/trip.npy',trip)
pv=Image.new('RGB',(W,H),(255,0,180));pv.paste(fg,(0,0),fg);pv.resize((960,540)).save('/home/claude/vfgprev.jpg')
