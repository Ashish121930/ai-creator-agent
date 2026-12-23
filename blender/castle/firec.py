import numpy as np,ctypes as C,time,sys,os,cv2,random
L=C.CDLL('./fire.so'); f=np.ctypeslib.ndpointer(np.float32,flags='C'); fl=C.c_float; L.fstep.argtypes=[fl,fl,fl,fl,fl,C.c_int,f]; L.fsrc.argtypes=[f]; L.fget.argtypes=[f,f]
X,Y_,Z=112,112,144; dx=.0112; N=int(sys.argv[1]); SUB=3; z,y,x=np.mgrid[0:Z,0:Y_,0:X]*dx; x=x-X*dx/2;y=y-Y_*dx/2
r=random.Random(4); B=[]
for i in range(20): a=r.uniform(0,6.28);q=.36*r.random()**.6; B.append((q*np.cos(a),q*np.sin(a),r.uniform(.03,.14),r.uniform(.028,.062)*(1.15-q),r.uniform(1.5,4),r.uniform(0,6)))
os.makedirs('fire',exist_ok=True); T0=time.time(); pic=[]
for n in range(N):
    for s in range(SUB):
        t=(n+s/SUB)/24; S=np.zeros((Z,Y_,X),np.float32)
        for bx,by,bz,br,fr,ph in B:
            g=br*(1+.35*np.sin(t*fr*2+ph)); d=((x-bx)**2+(y-by)**2+((z-bz)*1.6)**2); S=np.maximum(S,np.where(d<g*g,1.+.25*np.sin(t*fr*3+ph*2),0))
        L.fsrc(S.astype(np.float32)); L.fstep(1/24/SUB,*map(float,sys.argv[4].split(',')),26,np.array([.8*np.sin(t*2.1),.6*np.sin(t*1.7+1)],np.float32))
    if n>=N-int(sys.argv[2]):
        a=np.zeros((Z,Y_,X),np.float32);b=a.copy(); L.fget(a,b); np.savez_compressed(f'fire/{n:04d}.npz',y=a.astype(np.float16),t=b.astype(np.float16)); im=a.sum(1)[::-1]; pic.append(im/12)
print(round(time.time()-T0),'s',a.max(),b.max()); cv2.imwrite(sys.argv[3],np.clip(np.hstack(pic[-4:])*255,0,255).astype(np.uint8))
