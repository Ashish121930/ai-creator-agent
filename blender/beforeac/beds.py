"""Pose the sleepers, drop real blankets on them (cl.c), save hum/bed_*.npz"""
import os,sys; from kit import *; import kit; from actor import *; import ctypes as CT,cv2
L=CT.CDLL('./cl.so'); f=np.ctypeslib.ndpointer(np.float32,flags='C'); I=np.ctypeslib.ndpointer(np.int32,flags='C'); c=CT.c_int;r_=CT.c_float
L.sim.argtypes=[f,c,c,f,c,c,r_,r_,r_,c,c,r_]; L.rast.argtypes=[f,I,c,f,c,c,r_,r_,r_]
def mattress(d,gw,gh,ox,oy):
    X,Y=np.meshgrid(ox+np.arange(gw)*d,oy+np.arange(gh)*d); u=np.clip(np.abs(X/.47),0,1);v=np.clip(np.abs(Y/.98),0,1); e=(1-u**10)*(1-v**18); return np.where(e>0,.04+.115*e**.35+.006*np.cos(X*13.4)*np.cos(Y*12.9),0).astype(np.float32)
def pose(a,P):
    k=a.k; Q=Ry(math.radians(P.get('roll',0)))@Rx(-math.pi/2); G={b:Q.copy() for b in a.bones}; sg=1 if P.get('roll',0)>=0 else -1
    for b in('Spine','Spine1'): G[b]=Q@Rx(math.radians(P.get('bend',3)))
    ch={b for b in a.bones if b.startswith(('LeftSh','RightSh','LeftArm','RightArm','LeftFore','RightFore','LeftH','RightH','LeftF','RightF','LThumb','RThumb'))and'Foot' not in b}
    for b in ch: G[b]=G['Spine1']
    n=P.get('nod',14); y=P.get('turn',0); G['Neck']=Q@Rx(math.radians(n*.5))@Rz(math.radians(y*.3)); G['Neck1']=Q@Rx(math.radians(n*.8))@Rz(math.radians(y*.6)); G['Head']=Q@Rx(math.radians(n))@Rz(math.radians(y))
    for sd,l in(('Left',P.get('LL',(-6,8,4))),('Right',P.get('RL',(-4,6,4)))):
        s=1 if sd=='Left' else -1; th=Rx(math.radians(l[0])); sh=Rx(math.radians(l[0]+l[1])); out=Ry(math.radians(-s*l[2])); G[sd+'UpLeg']=Q@out@th; G[sd+'Leg']=Q@out@sh; G[sd+'Foot']=Q@out@sh@Rx(math.radians(P.get('toe',28)))@Rz(math.radians(s*22)); G[sd+'ToeBase']=G[sd+'Foot']
    root=np.array([0,-.05*k,.30]); 
    for sd in 'LR':
        if sd in P:
            tg,pl,hr=P[sd]; tg=np.array(tg)*np.array([k,k,1]); a.ik(G,root,sd+'A',tg,pl); side='Left' if sd=='L' else 'Right'; a.hand(G,sd,rv(G[side+'ForeArm'][:,1]*0+np.array(hr[0],float),math.radians(hr[1]))@G[side+'ForeArm'])
    return G,root
back=lambda **k:dict(dict(L=((.08,.10,.36),(1,-.3,-.15),((0,0,1),0)),R=((-.33,-.02,.20),(-1,0,-.3),((0,0,1),0))),**k)
B=dict(man0=('man0',back(turn=28,R=((-.24,.86,.24),(-1,.1,-.4),((0,0,1),0)),RL=(-34,60,16)),{'open':.5}),man1=('man1',back(turn=-32,L=((.10,.12,.36),(1,-.3,-.15),((0,0,1),0)),R=((-.09,.02,.35),(-1,-.3,-.15),((0,0,1),0)),LL=(-30,52,18)),{}),
 man2=('man2',back(turn=8,L=((.35,-.03,.20),(1,0,-.3),((0,0,1),0)),R=((-.06,.14,.38),(-1,-.3,-.15),((0,0,1),0))),{'open':.6}),man3=('man1',dict(roll=78,turn=6,nod=10,bend=10,LL=(-52,78,0),RL=(-34,62,0),L=((-.26,.44,.20),(-.2,-1,.4),((0,0,1),0)),R=((-.22,.60,.18),(-.3,-1,-.3),((0,0,1),0))),{'open':.3}),
 wom0=('wom0',back(turn=-24,L=((.22,.80,.26),(1,.1,-.4),((0,0,1),0)),R=((-.08,.10,.36),(-1,-.3,-.15),((0,0,1),0)),LL=(-26,48,14)),{}),wom1=('wom1',dict(roll=-80,turn=-5,nod=12,bend=10,LL=(-34,60,0),RL=(-54,80,0),R=((.26,.42,.20),(.2,-1,.4),((0,0,1),0)),L=((.22,.60,.18),(.3,-1,-.3),((0,0,1),0))),{}),
 kid0=('kid0',dict(roll=-74,turn=-8,nod=14,bend=12,LL=(-40,70,0),RL=(-62,92,0),R=((.26,.46,.19),(.2,-1,.4),((0,0,1),0)),L=((.20,.62,.17),(.3,-1,-.3),((0,0,1),0))),{'open':.4}),kid1=('kid1',back(turn=30,R=((-.26,.80,.24),(-1,.1,-.4),((0,0,1),0)),RL=(-30,56,18)),{}),
 kid2=('kid2',back(turn=-20,L=((.32,.74,.22),(1,.1,-.4),((0,0,1),0)),R=((-.34,.70,.22),(-1,.1,-.4),((0,0,1),0)),LL=(-26,46,26),RL=(-20,40,24)),{'open':.25}))
pick=sys.argv[1:] or list(B); AC={}
for i,(n,(an,P,mo)) in enumerate(B.items()):
    if n not in pick: continue
    a=AC.setdefault(an,Actor(an,0)); G,root=pose(a,P); a.apply(G,root,morph=dict({'blink':1.},**mo)); cloth_=[q for q in a.parts if q.startswith(('male','female'))][0]
    def co(o): v=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',v); return v.reshape(-1,3)
    v=co(a.parts[cloth_][0]); lo=np.percentile(v[(v[:,1]>-.2)][:,2],1.); dz=.142-lo; b=co(a.parts['body'][0]); hd=b[a.parts['body'][2][:,0]==a.I['Head']]; print(n,'head low',round(float(hd[:,2].min()+dz),3),'x',v[:,0].min().round(2),v[:,0].max().round(2),flush=True)
    d=.008;ox,oy=-1.2,-1.6;gw,gh=300,400; h=mattress(d,gw,gh,ox,oy); D={'names':[]}; ax=float(np.median(v[:,0]))*.6
    for q,p in a.parts.items():
        o=p[0]; x=co(o)+np.array([-ax,0,dz],np.float32); x[:,2]=np.maximum(x[:,2],.150*(1-np.clip((np.abs(x[:,0])-.44)/.03,0,1))+.004); D['names'].append(q); D[q]=x
        me=o.data; me.calc_loop_triangles(); tr=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',tr)
        if q in('body',cloth_): L.rast(np.ascontiguousarray(x),tr,len(tr)//3,h,gw,gh,ox,oy,d)
    D['actor']=an; D['names']=np.array(D['names']); hm=np.array([hd[:,0].mean()-ax,hd[:,1].mean(),hd[:,2].min()+dz]); D['head']=hm; np.savez_compressed(f'hum/bed_{n}.npz',**D)
    h=np.maximum(cv2.dilate(h,np.ones((3,3),np.uint8)),cv2.GaussianBlur(h,(0,0),2)); h=cv2.GaussianBlur(h,(0,0),.8); k=a.k
    for var in(0,1):
        R_=np.random.default_rng(i*2+var); w,H=1.36,[1.02,1.32][var]*max(k,.75); y0=[.02,.10][var]*k; nn=120;m=int(nn*H/w); g=np.zeros((m+1,nn+1,3),np.float32); u=np.linspace(-.5,.5,nn+1)*w; vv=-np.arange(m+1)/m*H; X,Y=np.meshgrid(u,vv); an_=R_.uniform(-.13,.13); g[...,0]=X*np.cos(an_)-Y*np.sin(an_)+np.sin(an_)*(-.4); g[...,1]=y0+Y*np.cos(an_)+X*np.sin(an_); ns=cv2.resize(R_.normal(size=(9,11)).astype(np.float32),(nn+1,m+1),interpolation=cv2.INTER_CUBIC); g[...,2]=.66*max(k,.75)+.03*ns
        Pp=np.ascontiguousarray(g.reshape(-1,3)); L.sim(Pp,nn,m,h.copy(order='C'),gw,gh,ox,oy,d,900,14,.05); ii=np.arange(m)[:,None]*(nn+1)+np.arange(nn); F=np.stack([ii,ii+nn+1,ii+nn+2,ii+1],-1).reshape(-1,4); np.savez_compressed(f'hum/B_{n}{var}.npz',v=Pp,f=F.astype(np.int32),n=np.array([nn,m]))
