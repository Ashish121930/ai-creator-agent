import numpy as np,ctypes as C,cv2
L=C.CDLL('./cl.so'); f=np.ctypeslib.ndpointer(np.float32,flags='C'); I=np.ctypeslib.ndpointer(np.int32,flags='C'); c=C.c_int;r=C.c_float
L.sim.argtypes=[f,c,c,f,c,c,r,r,r,c,c,r]; L.rast.argtypes=[f,I,c,f,c,c,r,r,r]
def mattress(d,gw,gh,ox,oy,k=1):
    X,Y=np.meshgrid(ox+np.arange(gw)*d,oy+np.arange(gh)*d); u=np.clip(np.abs(X/.47),0,1);v=np.clip(np.abs(Y/.98),0,1); e=(1-u**10)*(1-v**18); return np.where(e>0,.04+.115*e**.35+.006*np.cos(X*13.4)*np.cos(Y*12.9),0).astype(np.float32)
def run(fig,var,k,seed):
    R=np.random.default_rng(seed); q=np.load(f'assets/L_{fig}.npz'); V=q['v'].copy(); V[:,2]+=.150; d=.008; ox,oy=-1.2,-1.6; gw,gh=300,400
    h=mattress(d,gw,gh,ox,oy); L.rast(np.ascontiguousarray(V),np.ascontiguousarray(q['f']),len(q['f']),h,gw,gh,ox,oy,d); h=np.maximum(cv2.dilate(h,np.ones((3,3),np.uint8)),cv2.GaussianBlur(h,(0,0),2)); h=cv2.GaussianBlur(h,(0,0),.8)
    w,H=1.36,[.98,1.28][var]*max(k,.75); y0=[.0,.06][var]*k; n=96;m=int(n*H/w); g=np.zeros((m+1,n+1,3),np.float32); u=np.linspace(-.5,.5,n+1)*w; v=-np.arange(m+1)/m*H
    X,Y=np.meshgrid(u,v); a=R.uniform(-.13,.13); g[...,0]=X*np.cos(a)-Y*np.sin(a)*1+np.sin(a)*(-.4); g[...,1]=y0+Y*np.cos(a)+X*np.sin(a); 
    ns=cv2.resize(R.normal(size=(9,11)).astype(np.float32),(n+1,m+1),interpolation=cv2.INTER_CUBIC); g[...,2]=.62*max(k,.75)+.03*ns
    P=np.ascontiguousarray(g.reshape(-1,3)); L.sim(P,n,m,h,gw,gh,ox,oy,d,900,14,.05)
    i=np.arange(m)[:,None]*(n+1)+np.arange(n); F=np.stack([i,i+n+1,i+n+2,i+1],-1).reshape(-1,4); np.savez_compressed(f'assets/B_{fig}{var}.npz',v=P,f=F.astype(np.int32),n=np.array([n,m])); print(fig,var,P.min(0).round(2),P.max(0).round(2))
K=dict(man0=1,man1=1,wom0=.97,wom1=.97,kid0=.68,kid1=.72,kid2=.60)
for a,(n,k) in enumerate(K.items()):
    for v in(0,1): run(n,v,k,a*2+v)

# empty bed at roof edge: sheet slipping over the side (edge at x=.66, drop 3 m), several stages
d=.008;ox,oy=-1.6,-1.6;gw,gh=420,400
for st,sh in enumerate((.10,.30,.50,.70)):
    h=mattress(d,gw,gh,ox,oy); X=ox+np.arange(gw)*d; R=np.random.default_rng(7); ns=cv2.resize(R.normal(size=(9,11)).astype(np.float32),(105,81),interpolation=cv2.INTER_CUBIC); h[:,X>.66]=-3
    n,m=104,80; g=np.zeros((m+1,n+1,3),np.float32); u=np.linspace(-.5,.5,n+1)*1.5+sh; v=np.linspace(.5,-.5,m+1)*1.2-.25; g[...,0],g[...,1]=np.meshgrid(u,v); g[...,2]=.42+.05*ns; g[...,1]*=1-.10*np.clip(g[...,0]-.4,0,1); P=np.ascontiguousarray(g.reshape(-1,3)); L.sim(P,n,m,h.copy(order='C'),gw,gh,ox,oy,d,700,14,.05)
    i=np.arange(m)[:,None]*(n+1)+np.arange(n); F=np.stack([i,i+n+1,i+n+2,i+1],-1).reshape(-1,4); np.savez_compressed(f'assets/B_edge{st}.npz',v=P,f=F.astype(np.int32),n=np.array([n,m])); print('edge',st,P.min(0),P.max(0))
