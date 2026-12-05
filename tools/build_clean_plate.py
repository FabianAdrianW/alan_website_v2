import numpy as np, cv2, glob
trip=np.load('/home/claude/vf/trip.npy')
hole=(cv2.dilate((trip>0.08).astype('uint8'),np.ones((19,19),np.uint8))*255)
k=cv2.GaussianBlur(hole.astype(float)/255,(0,0),5)[...,None]
fs=sorted(glob.glob('f_*.png'));N=len(fs);H,W=hole.shape
hs=cv2.resize(hole,(W//2,H//2),interpolation=cv2.INTER_NEAREST)
rng=np.random.default_rng(1)
frames=[]
for f in fs:
    im=cv2.imread(f).astype(float)
    sm=cv2.resize(im.astype('uint8'),(W//2,H//2),interpolation=cv2.INTER_AREA)
    ip=cv2.inpaint(sm,hs,7,cv2.INPAINT_TELEA)
    up=cv2.GaussianBlur(cv2.resize(ip,(W,H),interpolation=cv2.INTER_CUBIC),(0,0),3).astype(float)
    up+=rng.normal(0,3,(H,W,1))
    frames.append(np.clip(im*(1-k)+up*k,0,255).astype('uint8'))
X=24; L=N-X
for i in range(L):
    if i<X:
        a=i/X; fr=(frames[i]*a+frames[L+i]*(1-a)).astype('uint8')
    else: fr=frames[i]
    cv2.imwrite(f'out/o_{i:03d}.png',fr)
cv2.imwrite('/home/claude/alan_website_v2/scene/poster.jpg',cv2.imread('out/o_000.png'),[cv2.IMWRITE_JPEG_QUALITY,84,cv2.IMWRITE_JPEG_PROGRESSIVE,1])
print(L)
