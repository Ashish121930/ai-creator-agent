env('studio_small_03_1k',.75,1.0,(.030,.110,.34),(.006,.018,.075))
area((.35,-.5,.55),(.05,0,-.03),.45,2.2,(1,.97,.92)); area((-.45,.35,.25),(0,0,0),.3,2.6,(.55,.75,1)); area((.55,.35,-.05),(.1,0,-.05),.25,1.8,(1,.80,.55))
C=Noz(True); W=Noz(False,fluid=False); K=Neck(C.e)
def front(fn): return fn(['nred','ninn','nred'])
def halfb():
    e=empty(); o=body(False,e); s=Sol(['nred','ninn','nsec']); s.o=o; s.cut((0,.25,0),(1,.5,1)); s.done(e,.6); o=spout(False,e); s=Sol(['spst','ninn','spsec']); s.o=o; s.cut((0,.25,0),(1,.5,1)); s.done(e,.6); return e
FR=halfb()
# props
em('xred',(1.,.03,.02),1.4); sm('pcb',(.01,.22,.09),.4,coat=.3); sm('gold',(.95,.65,.22),.25,1); sm('camw',(.85,.86,.88),.3,coat=.3); sm('lens',(.01,.012,.03),.04,coat=1); sm('pyel',(.98,.62,.02),.35,coat=.4); sm('wood',(.80,.56,.33),.7); sm('lead',(.05,.05,.055),.45,.3); em('ring',(1.,.78,.05),2.2)
def chip():
    p=P_().rbox('blk',(0,0,0),(.050,.012,.050),.002,3); p.lathe('camw',[(.0022,.0003),(0,.0003)],20,Matrix.Translation((-.017,-.0062,.017))@Matrix.Rotation(pi/2,4,'X'),sharp=True)
    for i in range(6):
        for s in(-1,1): p.rbox('gold',(-.020+.008*i,.001,s*.029),(.0035,.0018,.011),.0005,2); p.rbox('gold',(s*.029,.001,-.020+.008*i),(.011,.0018,.0035),.0005,2)
    return p.make('chip')
def cctv():
    p=P_(); p.rbox('camw',(0,0,0),(.045,.075,.040),.010,5); q=Matrix.Rotation(pi/2,4,'X'); p.lathe('blk',[(0,.040),(.0165,.040),(.0165,.030)],40,q); p.lathe('lens',[(0,.046),(.005,.0455),(.009,.0435),(.012,.040)],40,q); p.lathe('camw',[(.0185,.030),(.0185,.043),(.0165,.043),(.0165,.030)],40,q); p.rbox('camw',(0,.012,.030),(.012,.03,.022),.004,3); p.lathe('xred',[(0,.0415),(.0022,.0410)],16,Matrix.Translation((.0,-.0,.0))@Matrix.Translation((.0145,0,.0135))@q); return p.make('cctv')
def pcb():
    p=P_().rbox('pcb',(0,0,0),(.074,.0032,.050),.002,2); r=random.Random(3)
    for x,z,w,h,m in((-.018,.004,.020,.020,'blk'),(.016,.012,.012,.008,'blk'),(.020,-.010,.016,.012,'camw'),(.0,-.016,.010,.006,'gold')): p.rbox(m,(x,-.004,z),(w,.006,h),.0008,2)
    for i in range(16): p.rbox('gold',(-.032+.0043*i,-.0018,-.0225),(.0022,.0012,.005),.0002,1)
    for i in range(16): p.rbox(('gold','camw','blk')[i%3],(r.uniform(-.033,.033),-.0026,r.uniform(-.013,.021)),(.0032,.003,.0018),.0003,1)
    for x in(-.030,.031): p.lathe('camw',[(0,.014),(.0038,.014),(.0042,.013),(.0042,0)],24,Matrix.Translation((x,0,.017))@Matrix.Rotation(pi/2,4,'X'))
    return p.make('pcb')
PR=[ob(f()) for f in(chip,cctv,pcb)]; XR=[]
for o in PR:
    p=P_(); [p.rbox('xred',(0,0,0),(.105,.010,.0125),.004,3,Matrix.Rotation(s*pi/4,3,'Y')) for s in(-1,1)]; XR.append(ob(p.make('x')))
p=P_(); L_=.16; p.tube('pyel',[(0,0,.020),(0,0,L_)],.0036,6); p.lathe('wood',[(.0011,.0052),(.0036,.0200)],24); p.lathe('lead',[(0,0),(.0007,.0004),(.0011,.0052)],24); PEN=ob(p.make('pencil')); [setattr(f,'use_smooth',False) for f in PEN.data.polygons if len(f.vertices)==4 and MT['pyel']==PEN.data.materials[f.material_index]]
p=P_(); a=np.linspace(0,2*pi,65); p.tube('ring',[(.0046*math.cos(k),.0046*math.sin(k),0) for k in a],.00042,10,False); RG=ob(p.make('ring')); RG.rotation_mode='QUATERNION'; RG.rotation_quaternion=spn(HI).to_track_quat('Z','Y'); RG.location=HOLE+spn(HI)*.0007
SPL=Dots('fuel',.0021,150,3); rs=np.random.default_rng(9).uniform(0,1,(150,4))
def base(cut,neck=False,lv=None,t=0.,tilt=0.):
    hide([C.e],not cut); hide([W.e],cut); hide([FR]); hide(PR+XR+[PEN,RG]); hide([K.o,K.bub.o],not neck); SPL.set(np.full((150,3),-99.))
    if cut: K.bub.o.hide_render=not neck; K.level(lv if neck else None,t,tilt)
    C.fd.b.hide_render=C.ad.b.hide_render=not cut; K.bub.b.hide_render=not neck
def clipflow(z):
    """no loose fuel balls below the surface"""
    v=C.fd.o.data.vertices; n=C.fd.n; P=np.empty(n*3,np.float32); v.foreach_get('co',P); P=P.reshape(n,3); P[P[:,2]<(z if z is not None else -.30)+.002]=(0,0,-99); C.fd.set(P)
cam_=lambda c,r,az,el,lens,t=0,fs=None,a=1.,roll=0.: view(orbit(c,r,az,el)+hand(t,.18*a*r),c,lens,fs,r,roll)
MID=V3((.035,0,-.045)); TI=TIP-TD*.012; HO=V3(HOLE); DM=V3((DX,0,-.020)); XF=.62
RL=-.62
def a2(t,x,u):
    base(False); W.set(0,0,0); W.e.rotation_euler=(0,0,0); c=V3((.040,0,-.062)); cam_(c,1.02-.05*u,-.30+.10*u,.08,50,t,roll=RL); bpy.context.view_layer.update(); Q=cam.rotation_quaternion.to_matrix(); rt,up,fw=Q.col[0],Q.col[1],-Q.col[2]; Bq=Matrix((rt,fw,up)).transposed()
    for i,(o,q,t0,pos) in enumerate(zip(PR,XR,(3.25,4.62,5.62),((-.085,.185),(.100,-.085),(.010,-.232)))):
        s=max(0,min(1.2,bump(t,t0,11,8))); k=max(0,t-6.18-.04*i); dz=-3.2*k*k; P=c-fw*.16+rt*pos[0]*.84+up*(pos[1]*.84+dz); o.rotation_mode=q.rotation_mode='QUATERNION'; o.location=P; o.rotation_quaternion=(Bq@Euler((.25,.12*math.sin(t*1.7+i),.45*math.sin(t*1.3+i)+(.5 if i==1 else .15)+k*2)).to_matrix()).to_quaternion(); o.scale=(s*.95,)*3; hide([o],s<=.01); s2=max(0,min(1.25,bump(t,t0+.42,16,10))); q.location=P-fw*.06; q.rotation_quaternion=Bq.to_quaternion(); q.scale=(s2*.80,)*3; hide([q],s2<=.01)
ANIM['a2']=a2
def a5(t,x,u):
    base(False); W.set(0,0,0); k=smooth(min(1,x/.95)); c=V3((.040,0,-.062)).lerp(HO,k); cam_(c,.97+(.105-.97)*k,-.20-.40*k,.08-.62*k,55,t,None if k<.8 else 6,.4,RL*(1-k)); s=max(0,min(1.3,bump(t,7.35,12,7))); hide([RG],s<=.01); RG.scale=(s,)*3
ANIM['a5']=a5
def a6(t,x,u): base(False); W.set(0,0,0); hide([RG],False); RG.scale=(1+.08*math.sin(t*7),)*3; cam_(HO.lerp(TI,.6),.150-.02*u,-.95+.75*smooth(u),-.30-.12*u,55,t,5.6,.5)
ANIM['a6']=a6
def a7(t,x,u):
    base(False); W.set(0,0,0); cam_(HO+V3((-.004,0,-.003)),.092-.010*u,-.20-.12*u,-.50,58,t,6,.4); k=smooth((t-12.35)/.75); q=spn(HI); side=q.cross(TD).normalized(); PEN.rotation_mode='QUATERNION'; d=(q*.62-TD*.95-side*.35).normalized(); PEN.rotation_quaternion=d.to_track_quat('Z','Y'); PEN.location=HOLE+q*.0010-TD*.0036+d*(.11*(1-k)); hide([PEN],t<12.3); PEN.location+=q*.0004*math.sin(t*3)
ANIM['a7']=a7
LV0=TIP.z-.085
def b1(t,x,u): X=t*XF; base(True,True,LV0+.006*u,t); C.set(1,0,0,X,X*1.15); clipflow(LV0+.006*u); cam_(TIP+V3((-.012,0,-.016)),.36-.06*smooth(u),.10+.12*u,.10,50,t)
ANIM['b1']=b1
def c1(t,x,u):
    X=t*XF; base(True); C.set(1,0,0,X,X*1.15); hide([FR],False); k=smooth((x-.35)/.75); FR.location=(0,-.30*k*k-.02*k,.0+.05*k); FR.rotation_euler=(.9*k,0,.25*k); hide([FR],k>.97); cam_(V3((.020,0,-.045)),.95-.10*u,.10+.12*u,.18,55,t,roll=RL)
ANIM['c1']=c1
def c2(t,x,u): X=t*XF; base(True); C.set(1,0,0,X,X*1.15); k=smooth(u*1.15); c=V3((-.050,0,-.014)).lerp(V3((.040,0,.002)),k); cam_(c,.420-.250*k,.16+.14*k,.16,55,t,roll=RL*(1-k))
ANIM['c2']=c2
def c3(t,x,u): X=t*XF; base(True); C.set(1,0,0,X,X*1.15); cam_(V3((DX,0,-.004)),.150-.030*u,.22+.14*u,.14,55,t,None,.5)
ANIM['c3']=c3
def c4(t,x,u): X=t*XF; base(True,True,LV0,t); C.set(1,0,0,X*.7,X*1.0); clipflow(LV0); cam_(HO+V3((.0,0,-.006)),.170-.055*smooth(u),.06+.18*u,.02,55,t,None,.4)
ANIM['c4']=c4
def c5(t,x,u):
    X=t*XF; base(True); C.set(1,0,0,X*.7,X*1.0); k=smooth(u*1.12); i=HI+(18-HI)*k; j=int(max(0,min(198,i))); p=V3(SPc[j])+(V3(SPc[j+1])-V3(SPc[j]))*(i-j if 0<=i-j<=1 else 0); c=p.lerp(DM+V3((0,0,.008)),smooth((k-.86)/.14)); cam_(c,.150,.14,.12,55,t,None,.5)
ANIM['c5']=c5
def lvl(t): z=HOLE.z; return LV0+(z+.0045-LV0)*smooth((t-30.4)/2.35)+.0012*math.sin(t*8)*min(1,max(0,(t-30.4)))
def d1(t,x,u): X=t*XF; L=lvl(t); base(True,True,L,t,.05*math.sin(t*6.3)); q=smooth((t-32.72)/.12); C.set(1,0,0,X,X*1.1,1,1,1-q); clipflow(L); cam_(TIP+V3((-.002,0,-.022)),.33-.12*smooth(u),.08+.10*u,.06,50,t)
ANIM['d1']=d1
def d2(t,x,u): X=t*XF; L=HOLE.z+.0045+.004*u+.0008*math.sin(t*8); base(True,True,L,t,.03*math.sin(t*6.3)); C.set(1,.12*u,0,X,0,1,1,0); clipflow(L); cam_(HO,.125-.02*u,.16,.05,55,t,None,.4)
ANIM['d2']=d2
def d3(t,x,u):
    X=t*XF; s=.10+.16*smooth((t-35.1)/1.5)+.74*max(0,min(1.08,bump(t,37.18,13,9))); base(True); C.set(1,s,0,X,0,1,1,0); k=smooth(u*1.3); sh=.0010*math.sin(t*46)*smooth((t-35.3)/1.2)*(t<37.18); cam_(DM+V3((sh,0,.002)),.250-.105*k,.12+.18*k,.10,55,t,None,.5)
ANIM['d3']=d3
CK=41.47
def dr(t): return max(0,min(1.06,bump(t,CK,30,16)))
def d4(t,x,u): X=t*XF; base(True); C.set(1,1,min(.18,.18*smooth((t-40.25)/.35)),X,0,1,1,0); cam_(V3((DX,0,-.040)),.150-.018*u,.24+.10*u,.05,55,t,None,.4)
ANIM['d4']=d4
def d5(t,x,u): X=min(t,CK+.05)*XF; d=dr(t); base(True); C.set(1-min(1,d),1,max(.18,d),X,0,1 if t<CK+.16 else 0,1,0); j=.003*math.exp(-14*max(0,t-CK))*(t>CK); cam_(V3((.000,0,-.045+j)),.66-.04*u,.12,.12,55,t,roll=RL*.7)
ANIM['d5']=d5
def d6(t,x,u): L=HOLE.z+.0075; base(True,True,L,t,.02*math.sin(t*5)*math.exp(-x)); C.set(0,1-.4*smooth(u),1,0,0,0,1,0); clipflow(9); k=smooth(u); cam_(HO.lerp(V3((.085,0,-.070)),k),.20+.95*k,.12+.16*k,.10,50,t)
ANIM['d6']=d6
def e1(t,x,u):
    H=48.62; X=min(t,H+.12)*XF; q=smooth((t-H)/.08); s=t-(H-.34); L=TIP.z-.040+.0012*math.sin(t*9)+(.020*math.sin(max(0,s)*9)*math.exp(-2.6*max(0,s)) if s>0 else 0); base(True,True,L,t,(.10*math.sin(t*7)+(.30*math.sin(s*11)*math.exp(-3*s) if s>0 else 0))); C.set(1-q,q,q,X,X*1.2,1 if t<H+.2 else 0,1,1-q); clipflow(L)
    if s>0:
        d=rs; vx=(d[:,0]-.55)*.22; vz=.30+.42*d[:,1]; tt=s-.10*d[:,3]; x_=TIP.x+.004+(d[:,2]-.5)*.03+vx*tt; y=.002+d[:,3]*.020; z=L-.004+vz*tt-2.6*tt*tt; P=np.stack([np.clip(x_,TIP.x-.03,TIP.x+.030),y,z],1); hd=(d[:,0]<.10)&(tt>.20); a_=2*pi*d[:,1]; P[hd]=np.stack([HOLE.x+.0032*np.cos(a_)*d[:,2],.0014+.002*d[:,3],HOLE.z-.0012-.003*d[:,2]*0+.0022*np.sin(a_)*d[:,2]-.02*max(0,s-1.2)],1)[hd]; P[(tt<0)|((z<L-.006)&~hd)]=(0,0,-99); SPL.set(P)
    cam_(HO+V3((.002,0,-.014)),.245-.05*smooth(u),.10+.10*u,.06,52,t,None,.5)
ANIM['e1']=e1
def f2(t,x,u):
    base(True); C.set(1,0,0,t*XF,t*XF*1.15); hide([FR],False); k=smooth((t-55.95)/.6); FR.location=(0,-.32*k*k-.012*k,.05*k); FR.rotation_euler=(.9*k,0,.25*k); hide([FR],k>.97); C.fd.b.hide_render=C.ad.b.hide_render=k<=0; hide([W.e],k>0); 
    if k<=0: hide([C.e,FR]); W.set(1,0,0)
    cam_(V3((.030,0,-.055)),1.02-.14*u,-.30+.42*smooth(u),.12,50,t,roll=RL)
ANIM['f2']=f2
