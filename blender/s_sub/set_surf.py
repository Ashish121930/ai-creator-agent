"""daylight: open sea, the raft"""
env('spruit_sunrise_1k',.9,2.0,(.050,.21,.62),(.78,.87,.93)); EXPO=-.45; SUN=bpy.data.lights.new('sun','SUN'); SUN.energy=2.6; SUN.color=(1,.93,.82); SUN.angle=.015; so=ob(SUN); so.rotation_euler=(.85,.30,.5)
sm('oce',(.006,.075,.13),.10,coat=.6); FC=(.62,.76,.86); sm('raft',(.95,.17,.012),.42,coat=.3); sm('rfl',(.10,.11,.12),.6); sm('foam',(.85,.90,.92),.8,emit=(.5,.55,.6,.2))
N1,N2=260,260; gx=np.concatenate([-np.geomspace(2400,9,50),np.linspace(-8.8,8.8,160),np.geomspace(9,2400,50)]); N1=len(gx); X,Y=np.meshgrid(gx,gx); me=bpy.data.meshes.new('sea'); me.from_pydata([(float(a),float(b),0.) for a,b in zip(X.ravel(),Y.ravel())],[],[(j*N1+i,j*N1+i+1,(j+1)*N1+i+1,(j+1)*N1+i) for j in range(N1-1) for i in range(N1-1)]); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(MT['oce']); SEA=ob(me); fogify(['oce'],60,1500,FC,.97)
WV=[(.16,.55,.3,1.2),(.10,.95,1.4,1.7),(.055,1.9,-.6,2.3),(.030,3.4,2.2,3.1),(.016,6.1,.9,4.3),(.010,9.5,-1.3,5.6)]
def hgt(x,y,t):
    d=np.hypot(x,y); z=0*x
    for a,k,th,w in WV: z=z+a*np.sin(k*(x*math.cos(th)+y*math.sin(th))+w*t)*np.exp(-(d*k/90)**2)
    return z
def sea(t,ring=None):
    z=hgt(X,Y,t)
    if ring is not None and ring>0: d=np.hypot(X,Y); z+=.22*np.exp(-ring*1.1)*np.sin(7*(d-2.2*ring))*np.exp(-((d-2.2*ring)/.9)**2)
    co=np.stack([X.ravel(),Y.ravel(),z.ravel()],1).astype(np.float32); SEA.data.vertices.foreach_set('co',co.ravel()); SEA.data.update()
M=Pax('dad'); SU=Suit(M); SU.show(True); SP=Streaks('spray',900,.010); sq=np.random.default_rng(3).normal(0,1,(900,4)); PF=Puffs(70,(.92,.95,.97),.9); pq=np.random.default_rng(4).uniform(-1,1,(70,3))
RF=empty(); p=P_(); R=[(.82*math.cos(a),.62*math.sin(a)) for a in np.linspace(0,2*pi,60)]; p.tube('raft',[(a,b,.10) for a,b in R],.135,20,False); p.tube('raft',[(a*.97,b*.97,.30) for a,b in R],.10,18,False); V=[(a,b,.05) for a,b in R[:-1]]; p.add(V,[tuple(range(len(V)))],'rfl',False); [p.rbox('refl',(1.0*.82*1.145*math.cos(a),1.0*.62*1.19*math.sin(a),.13),(.03,.16,.07),.01,1,Matrix.Rotation(a,3,'Z')) for a in(0.35,1.2,2.0,2.8,3.6,4.3,5.1,5.9)]; ob(p.make('raft'),par=RF)
def spl(t,b,k=1.):
    y=t-b
    if y<=0 or y>1.7: SP.off(); PF.off(); return
    q=sq; a=q[:,0]*3; r=1.1+.55*np.abs(q[:,1]); V=np.stack([np.cos(a)*r,np.sin(a)*r,3.4+1.6*q[:,2]],1)*k; P=np.stack([.22*np.cos(a),.22*np.sin(a),0*a],1)+V*y+np.array([0,0,-4.9*y*y]); SP.o.hide_render=False; SP.set(P,V+np.array([0,0,-9.8*y]),.030,P[:,2]>-.02); PF.set(np.stack([pq[:,0]*(.35+1.2*y),pq[:,1]*(.35+1.2*y),.1+.7*np.abs(pq[:,2])*math.sin(min(1,y*1.6)*pi)],1),.22+.5*y,.42*math.exp(-2.2*y),t)
def d2(t,x,u): b=49.35; y=t-b; sea(t,y); hide([RF]); z=-2.4+max(0,x)*2.4/.75 if y<0 else .55+3.2*y-4.9*y*y; z=z if y<.62 else -.62+.10*math.sin(t*2.2)-.0; z=max(z,-.62+.08*math.sin(t*2.2)) if y>.3 else z; rise(M,t,(0,0,z-.55),0,1.-.9*smooth((y-.5)/.5),lk=(0,-.25*(1-smooth((y-.6)/.4))),mor={'smile':.7,'open':.3}); SU.set(1.06); q=smooth(u); view(V3((1.4-.4*q,-5.6+.7*q,.75+.25*q))+hand(t,6),V3((0,0,.72)),32); spl(t,b)
ANIM['d2']=d2
def seat(t,s=1.,wave=0.):
    z=float(hgt(np.array(0.),np.array(0.),t))+.02; RF.location=(0,0,z); RF.rotation_euler=(.05*math.sin(t*1.3),.06*math.sin(t*1.1+1),0); RF.scale=(s,s,max(.15,s)); W=np.array([.42,-.05,1.12+.12*math.sin(t*8)]) if wave else None; M.sit(t,(0,.28,z-.30),L=None if not wave else W+[0,0,z],R=None,lk=(.15*math.sin(t*.9),-.08),lean=-.10,seed=2,mor={'smile':.8},seat=.44,legs=((.10,-.42,.40),(-.12,-.40,.42))); SU.set(1.04)
def d3(t,x,u): sea(t); SP.off(); PF.off(); hide([RF],False); s=min(1.06,bump(t,50.95,8,6)); seat(t,max(.12,s)); q=smooth(u); view(orbit((0,.1,.45),4.7-.4*q,-.75+.35*q,.20)+hand(t,5),V3((0,.08,.55)),32)
ANIM['d3']=d3
def e2(t,x,u): sea(t); SP.off(); PF.off(); hide([RF],False); seat(t,1.,1.); q=smooth(u); view(orbit((0,.1,.4),4.6+3.4*q,.55-.30*q,.16+.12*q)+hand(t,6),V3((0,.08,.72+.25*q)),32)
ANIM['e2']=e2
