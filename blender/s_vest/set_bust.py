"""the vest on a display bust"""
env('studio_small_03_1k',.8,1.0,*BG); EXPO=-.15; STU(.85); M=Pax('afm'); act(M.a,0.,(0,0,0),0.,L=np.array([.62,0,1.15]),R=np.array([-.62,0,1.15]),seed=2); hide(M.a.objs); BV=Vest(M,'clay',.004,full=True); BV.fit(); V=Vest(M,'vcar',.030); V.fit(); C=np.array(M.a.Pw[M.a.I['Spine1']]); N9=np.array(M.a.Pw[M.a.I['Neck']]); ZB=float(BV.o.data.vertices[0].co[2]); co=np.array([v.co for v in V.o.data.vertices]); z0,z1=co[:,2].min(),co[:,2].max(); YF=float(co[np.abs(co[:,2]-(C[2]+.02))<.03][:,1].min())
p=P_(); p.tube('clay',[tuple(N9+[0,.0,-.10]),tuple(N9+[0,-.005,.05])],[.070,.055],28); p.lathe('wood9',[(0,.05),(.062,.05),(.066,.066),(.05,.085),(0,.09)],32,Matrix.Translation((N9[0],N9[1]-.005,N9[2]))); p.tube('wood9',[(0,C[1]+.01,z0+.08),(0,C[1]+.01,.05)],.028,20); p.lathe('wood9',[(0,.0),(.24,.0),(.24,.03),(.05,.06),(0,.06)],48,Matrix.Translation((0,C[1]+.01,0))); p.tube('clay',[tuple([0,C[1]+.01,z0+.12]),tuple([0,C[1]+.01,z0-.0])],[.115,.10],32); ob(p.make('stand')); p=P_()
for sz in(z0+.10,z0+.24):
    q=co[np.abs(co[:,2]-sz)<.022]; xm=np.abs(q[:,0]).max(); 
    for s in(-1,1): p.rbox('vstr',(s*(xm+.026),C[1]+.02,sz),(.012,.15,.045),.004,2)
ob(p.make('straps')); FW=np.array([0,YF-.031,C[2]+.02])
B=Bullet(.0105); B.o.rotation_mode='QUATERNION'; B.o.rotation_quaternion=Vector((0,1,0)).to_track_quat('Z','Y'); SK=Streaks('spk',120,.0014); rq=np.random.default_rng(4).normal(0,1,(120,4)); TR=Streaks('airl',3,.004) if em('airl',(.6,.8,1.),1.2) else None; HO=[ob(P_().lathe('lead',[(0,.0012),(.0065,.0012),(.0085,0)],20).lathe('copp',[(.0065,.001),(.010,.0022),(.013,0)],20).make('h')) for _ in range(46)]; hr=random.Random(9); HP=[]
VT=V.o.data; dg=bpy.context.evaluated_depsgraph_get(); from mathutils.bvhtree import BVHTree; bpy.context.view_layer.update(); BT=BVHTree.FromObject(V.o,bpy.context.evaluated_depsgraph_get())
def onv(x,z): h=BT.ray_cast(V3((x,-1,z)),V3((0,1,0))); return h[0],h[1]
while len(HP)<46:
    x,z=hr.uniform(-.125,.125),hr.uniform(z0+.06,z1-.13); h,n=onv(x,z)
    if h and n.y<-.6: HP.append((h,n))
for o,(h,n) in zip(HO,HP): o.location=h; o.rotation_mode='QUATERNION'; o.rotation_quaternion=n.to_track_quat('Z','Y')
FL9=ob(P_().rbox('swht',(0,0,0),(.01,.01,.01),0,1).make('d')); hide([FL9]); h0,n0=onv(0.0,C[2]+.02); FW=np.array(h0); base9=np.array([v.co for v in VT.vertices])
def dent(a,w=.045,ph=0.,rp=0.):
    d=np.hypot(base9[:,0]-FW[0],base9[:,2]-FW[2]); f=base9[:,1]<C[1]; y=a*np.exp(-(d/w)**2)*f; 
    if rp: y=y+rp*np.sin(60*d-ph)*np.exp(-d*9)*f
    q=base9.copy(); q[:,1]+=y; VT.vertices.foreach_set('co',q.astype(np.float32).ravel()); VT.update()
def sparks(y,c):
    if y<=0 or y>.5: SK.off(); return
    D=np.stack([rq[:,0],-np.abs(rq[:,1])*.7-.2,rq[:,2]],1)*.9; SK.o.hide_render=False; SK.set(np.array(c)+D*(1-math.exp(-5*y))/5+np.array([0,0,-1.2*y*y]),D*math.exp(-5*y),.022,rq[:,3]>-1.2+y*5)
def shoot(t,b,sl=1.):
    y=t-b; hide([B.o],False)
    if y<0: B.set(0); B.o.location=(FW[0],FW[1]+y*2.6*sl,FW[2]); d=1.-0*y; TR.o.hide_render=False; TR.set(np.array([[FW[0]+k*.006,FW[1]+y*2.6*sl-.24,FW[2]+.004*(k==0)] for k in(-1,0,1)]),np.array([[0,8.,0]]*3),.05); dent(0)
    else: TR.off(); k=smooth(y/.07); B.set(k); B.o.location=(FW[0],FW[1]+.022*k-.0*y,FW[2]); a=.030*math.exp(-3*y)*(1-.45*math.sin(26*y)*math.exp(-6*y))*min(1,y/.05); dent(a,.05,70*y,.008*math.exp(-6*y)); sparks(y,FW)
def a1(t,x,u): hide(HO); shoot(t,.92); q=smooth(u); view(V3((.80-.30*q,-1.62+.30*q,C[2]+.12))+hand(t,2+16*math.exp(-9*max(0,t-.92))*(t>.92)),V3((0,-.06,C[2]+.0)),36)
ANIM['a1']=a1
def a2(t,x,u):
    hide([B.o]); TR.off(); n=int(46*min(1,smooth((t-1.75)/1.75)+.02)); 
    for i,o in enumerate(HO): hide([o],i>=n); k=1 if i<n-2 else 1.7; o.scale=(k*1.25,k*1.25,1)
    j=.006*math.sin(t*61)*(t<3.5); dent(.006*abs(math.sin(t*40))*(t<3.5),.08); sparks((t*14%1)*.12 if t<3.5 else 9,HP[max(0,n-1)][0]); q=smooth(u); view(V3((-.62+.5*q,-1.42+.12*q,C[2]+.05+j))+hand(t,2),V3((0,-.05,C[2]-.005)),40)
ANIM['a2']=a2
FLOOR=C[2]-.30
def a3(t,x,u): [hide([o],False) for o in HO]; [o.__setattr__('scale',(1.25,1.25,1)) for o in HO]; SK.off(); TR.off(); dent(0); hide([B.o],False); B.set(1); y=max(0,t-4.75); B.o.rotation_mode='XYZ'; B.o.rotation_euler=(-pi/2+7*y,.8*y,2*y); B.o.location=(FW[0]+.03*y,FW[1]-.012-.16*y,FW[2]-.5*3.0*y*y); q=smooth(u); z=FW[2]-min(.10,.5*3.0*y*y*.5); view(V3((.16,FW[1]-.62+.05*q,FW[2]+.04))+hand(t,1),V3((0,FW[1],z)),44)
ANIM['a3']=a3
def c1(t,x,u): hide(HO+[B.o]); SK.off(); TR.off(); dent(0); a=-.9+1.1*smooth(x/1.5); s=min(1.03,.90+.10*bump(t,20.0,10,8)); view(orbit((0,.0,C[2]-.02),1.55,a,.06)+hand(t,2),V3((0,0,C[2]-.02)),38)
ANIM['c1']=c1
HM=empty(); p=P_(); p.lathe('spst',[(0,-.055),(.026,-.055),(.030,-.050),(.030,-.030),(.022,-.022),(.022,.03),(.028,.04),(.026,.055),(0,.055)],36,Matrix.Rotation(pi/2,4,'X')); p.tube('wood9',[(0,0,0),(0,0,-.30)],[.014,.017],20); p.tube('rub',[(0,0,-.17),(0,0,-.31)],.019,20); ob(p.make('ham'),par=HM); hide([HM])
def d6(t,x,u):
    hide(HO+[B.o]); TR.off(); SK.off(); hide([HM],False); b=38.35; y=t-b; k=smooth((t-37.75)/.55); A9=-1.5*(1-k**2.2) if y<0 else -.0-.45*(1-math.exp(-5*y))*1; pv=np.array([FW[0],FW[1]-.055,FW[2]-.30]); HM.rotation_euler=(-A9 if False else -A9*-1,0,0); c=np.array([0,-math.sin(-A9)*-.0,0]); HM.location=(FW[0],FW[1]-.055-.30*math.sin(-A9),FW[2]-.30*(1-math.cos(A9))); dent(0 if y<0 else .040*math.exp(-3.5*y)*(1-.4*math.sin(24*y)*math.exp(-6*y)),.055,60*max(0,y),0 if y<0 else .012*math.exp(-5*y)); q=smooth(u); view(V3((1.15-.2*q,-.95-.1*q,C[2]+.14))+hand(t,2+18*math.exp(-9*max(0,y))*(y>0)),V3((0,-.12,C[2]-.03)),36)
ANIM['d6']=d6
def f3(t,x,u): [o.__setattr__('scale',(1.25,1.25,1)) for o in HO]; hide([B.o,HM]); hide(HO,False); TR.off(); SK.off(); dent(0); q=smooth(u); view(orbit((0,0,C[2]-.02),1.62-.12*q,.55-.45*q,.05)+hand(t,2),V3((0,0,C[2]-.02)),38)
ANIM['f3']=f3
hide([HM])
_c1=ANIM['c1']; _w=lambda f:(lambda t,x,u:(hide([HM]),f(t,x,u)))
for k in('a1','a2','a3','c1'): ANIM[k]=_w(ANIM[k])
