"""Bakes the small tileable pictures once, so no surface is computed again per frame."""
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
g=np.random.default_rng(7); N=1024
def tn(f,o=5,seed=0,ax=1):
    r=np.random.default_rng(seed); a=np.zeros((N,N),np.float32); w=1
    for k in range(o):
        n=max(2,int(f*2**k)); m=max(2,int(f*2**k*ax)); q=r.random((n,m)).astype(np.float32); q=np.tile(q,(3,3)); a+=w*cv2.resize(q,(3*N,3*N),interpolation=cv2.INTER_CUBIC)[N:2*N,N:2*N]; w*=.55
    return (a-a.min())/(a.max()-a.min())
def nrm(h,s):
    h=np.tile(h,(3,3)); gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)[N:2*N,N:2*N]*s; gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)[N:2*N,N:2*N]*s; n=np.stack([-gx,gy,np.ones_like(gx)],-1); n/=np.linalg.norm(n,axis=2,keepdims=True); return ((n*.5+.5)*255).astype(np.uint8)
def sv(n,a): cv2.imwrite(f'tex/{n}.png',a[...,::-1] if a.ndim==3 else a)
# leather: voronoi cells
P=g.random((2600,2))*N; from scipy.spatial import cKDTree
Q=np.concatenate([P+np.array([i,j])*N for i in(-1,0,1) for j in(-1,0,1)]); Y,X=np.mgrid[0:N,0:N]; d,_=cKDTree(Q).query(np.stack([X.ravel(),Y.ravel()],1),k=2); e=(d[:,1]-d[:,0]).reshape(N,N).astype(np.float32); lea=np.clip(e/7,0,1)**.6; sv('leather_n',nrm(cv2.GaussianBlur(lea,(0,0),1.2),.8))
u=np.arange(N)*2*np.pi/N; w=(np.sin(u*96)[None]*np.sign(np.sin(u*48))[:,None]+np.sin(u*96)[:,None]*np.sign(np.cos(u*48))[None]).astype(np.float32)*.25+.5; sv('weave_n',nrm(w+.15*tn(200,2,3),.7)); sv('plastic_n',nrm(tn(160,2,4),.55))
b=tn(4,6,5,1); st=cv2.resize(g.random((N,6)).astype(np.float32),(N,N),interpolation=cv2.INTER_LINEAR); sv('brushed_n',nrm(st,.12)); sv('grime',(255*np.clip(.72+.42*(tn(5,6,9)-.45)+.10*(tn(40,3,2)-.5),0,1)).astype(np.uint8)); sv('rough',(255*np.clip(.35+.5*tn(7,6,21),0,1)).astype(np.uint8))
F='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; ft=lambda s:ImageFont.truetype(F,s)
W,H=2048,1024   # generator can: u round, v along
im=Image.new('RGB',(W,H),(196,198,200)); d=ImageDraw.Draw(im)
d.rectangle((150,170,1000,800),fill=(236,234,226)); d.rectangle((150,170,1000,290),fill=(196,38,28)); d.text((190,192),'WARNING  HOT',font=ft(78),fill=(255,255,255))
for i,t in enumerate(('CHEMICAL OXYGEN','GENERATOR','','Do not pull pin.','Surface may reach','500 °F in use.')): d.text((190,320+i*76),t,font=ft(66 if i<2 else 50),fill=(28,28,30))
d.rectangle((1180,170,1900,800),fill=(222,186,40)); 
for i,t in enumerate(('EXPENDED IF','BAND IS BLACK')): d.text((1220,330+i*100),t,font=ft(68),fill=(25,25,25))
im=np.asarray(im).astype(np.float32); im*=(.86+.20*cv2.resize(tn(6,6,31),(W,H))[...,None]); sv('can_label',np.clip(im,0,255).astype(np.uint8))
for nm,c in(('soda_a',(176,24,30)),('soda_b',(20,70,150))):
    im=Image.new('RGB',(W,H),c); d=ImageDraw.Draw(im)
    for k in range(3):
        x=k*W//3; d.polygon([(x,700),(x+W//3,480),(x+W//3,560),(x,790)],fill=(240,240,236)); d.text((x+90,250),'SODA',font=ft(190),fill=(244,244,240))
    sv(nm,np.asarray(im))
im=Image.new('L',(1024,1024),0); d=ImageDraw.Draw(im); sv('carpet_n',nrm(tn(300,2,8),1.3))
