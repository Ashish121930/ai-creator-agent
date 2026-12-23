"""30 warm-up + 150 steady + 70 dying frames of the hearth fire -> fire/NNN.npz (uint8, cropped)"""
import numpy as np,ctypes as C,random,sys
L=C.CDLL('./fire.so'); f=np.ctypeslib.ndpointer(np.float32,flags='C'); fl=C.c_float; L.fstep.argtypes=[fl]*5+[C.c_int,f]; L.fsrc.argtypes=[f]; L.fget.argtypes=[f,f]
X,Y,Z=112,112,144; dx=.0112; SUB=3; z,y,x=np.mgrid[0:Z,0:Y,0:X]*dx; x=x-X*dx/2;y=y-Y*dx/2; r=random.Random(4); B=[]
for i in range(24): a=r.uniform(0,6.28);q=.38*r.random()**.55; B.append((q*np.cos(a),q*np.sin(a),r.uniform(.03,.14),r.uniform(.028,.060)*(1.15-q),r.uniform(1.5,4),r.uniform(0,6),r.uniform(0,.5)))
E=[]
for n in range(-30,220):
    for s in range(SUB):
        t=(n+30+s/SUB)/24; S=np.zeros((Z,Y,X),np.float32); d0=max(0,(n+s/SUB-152)/24)
        for bx,by,bz,br,fr,ph,late in B:
            g=br*(1+.35*np.sin(t*fr*2+ph))*np.clip(1-(d0-late)/1.1,0,1)
            if g>.006: d=((x-bx)**2+(y-by)**2+((z-bz)*1.6)**2); S=np.maximum(S,np.where(d<g*g,1.+.25*np.sin(t*fr*3+ph*2),0))
        L.fsrc(S.astype(np.float32)); L.fstep(1/24/SUB,3.7,3.,3.5,11.,34,np.array([.8*np.sin(t*2.1),.6*np.sin(t*1.7+1)],np.float32))
    if n>=0: a=np.zeros((Z,Y,X),np.float32);b=a.copy(); L.fget(a,b); q=np.clip(a/1.25*255,0,255).astype(np.uint8); q[q<2]=0; E.append(float(a.sum())); np.savez_compressed(f'fire/{n:03d}.npz',y=q[:112])
np.save('fire/energy.npy',np.array(E)); print('done',E[::20])
