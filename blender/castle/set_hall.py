# great hall: the fire is raked under, Tom by the hearth
W,L0,L1,HW=4.6,-7.5,13.,5.2; AP=9.6
def shell():
    global W,L0,L1,HW,AP
    # ---- shell
    def wall(sx):
        wy=[-4.2,-.2,3.8,7.8,11.4]; ww,z0,z1=.62,2.7,4.5; x=sx*(W+.45); y=L0
        for c in wy: box('ash',(x,(y+c-ww/2)/2,HW/2),(.9,c-ww/2-y,HW),STN); box('ash',(x,c,z0/2),(.9,ww,z0),STN); box('ash',(x,c,(z1+HW)/2),(.9,ww,HW-z1),STN); y=c+ww/2
        box('ash',(x,(y+L1)/2,HW/2),(.9,L1-y,HW),STN)
        for c in wy: box('wood',(sx*(W-.16),c+ww/2+.16,3.6),(.05,.62,1.75),(.13,.08,.045),rz=sx*.95); [box('iron',(sx*(W-.17),c+ww/2+.16,z),(.06,.60,.05),IR,rz=sx*.95) for z in(3.05,4.15)]
    for s in(-1,1): wall(s)
    box('ash',(0,L1+.4,5),(11,.9,10),STN); box('ash',(0,L0-.4,5),(11,.9,10),STN); box('flag',(0,2.7,-.06),(10.4,21,.12),(.20,.185,.165))
    box('beam',(0,L1-.12,1.55),(2.1,.12,3.1),(.10,.06,.035)); [box('iron',(0,L1-.20,z),(2.0,.03,.09),IR) for z in(.6,1.6,2.6)]
    sl=math.atan2(AP-HW,W+.3); ln=math.hypot(AP-HW,W+.3)
    for s in(-1,1):
        q=Matrix.Rotation(s*sl,3,'Y')
        for i in range(52):
            y=L0+.2+i*.4
            if s==1 and .1<y<1.3: c=Vector((s*(W+.3)*.60,y,HW+(AP-HW)*.40+.1)); box('beam',c,(ln*.76,.39,.05),jit(BM,.2),rot=q)   # smoke opening at the ridge
            else: box('beam',(s*(W+.3)/2,y,(HW+AP)/2+.1),(ln,.39,.05),jit(BM,.2),rot=q)
    for y in(-5.8,-2.2,1.8,5.8,9.8):
        c=(.13,.08,.046)
        for s in(-1,1):
            q=Matrix.Rotation(s*sl,3,'Y'); box('beam',(s*(W+.1)/2,y,(HW+AP)/2-.13),(ln,.26,.34),c,rot=q); box('beam',(s*(W-.12),y,4.25),(.24,.26,2.3),c); box('ash',(s*(W-.14),y,3.0),(.34,.4,.26),STN)
            P=[Vector((s*(W-.2-(1.9)*(1-math.cos(a))),y,3.6+2.35*math.sin(a))) for a in np.linspace(0,pi/2,9)]
            for a,b in zip(P[:-1],P[1:]): d=b-a; box('beam',(a+b)/2,(.20,.2,d.length+.05),c,rot=d.to_track_quat('Z','Y').to_matrix())
        box('beam',(0,y,5.95),(2*W-1.7,.28,.34),c); box('beam',(0,y,7.6),(.24,.24,3.2),c)
    for z,x in((HW+1.5,W-1.6),(HW+3.,W-3.2)):
        for s in(-1,1): box('beam',(s*(x+.05),2.7,z),(.2,20.6,.22),(.12,.074,.042))
    for x in(-2.9,2.9): # high table pushed aside, benches stacked at the wall
        pass
    box('wood',(3.7,6.6,.78),(.9,3.4,.07),(.16,.10,.055)); [box('wood',(3.7+a,6.6+b,.38),(.09,.09,.76),(.13,.08,.045)) for a in(-.33,.33) for b in(-1.5,1.5)]

shell()
flush(); hearth(); flush()
def onfloor(r):
    while 1:
        x,y=r.uniform(-W,W),L0+(L1-L0)*r.random()**1.25
        if math.hypot(x,y)>1.12: return (x,y,.004+abs(r.normal(0,.012)))
straw(150000,1,onfloor)
SP=[(-2.55,2.7,1.45,'cas1'),(-2.7,1.55,1.62,'cas0'),(-2.6,3.9,1.5,'cas2'),(-2.8,5.2,1.7,'cas3'),(-.75,3.15,.12,'cas3'),(.45,3.3,-.08,'cas1'),(1.65,3.05,-.15,'cas4'),(-2.6,6.5,1.5,'cas0'),(-.7,5.7,.05,'cas2'),(.55,5.9,.1,'cas4'),(1.8,5.6,-.1,'cas3'),(2.75,1.7,-1.5,'cas0'),(2.7,.45,-1.62,'cas4'),(-2.7,7.9,1.6,'cas1'),(-.6,8.2,0,'cas3'),(.8,8.4,.1,'cas2'),(2.,8.1,0,'cas0'),(2.75,-1.0,-1.5,'cas1')]
PAL=[]
for i,(x,y,z,w) in enumerate(SP): pr_=set(bpy.data.objects); pallet(x,y+(.55 if abs(x)<1.7 and y<4.5 else 0),z,w,(i*5+2)%6,100+i); PAL.append(list(set(bpy.data.objects)-pr_))
# ---- the fire, its embers, the ash
F=Fire(sc=1.32,e=58)
AN=150; ax_=np.linspace(-.92,.92,AN); AX,AY=np.meshgrid(ax_,ax_); ag=np.random.default_rng(3)
import cv2
nz_=sum(cv2.resize(ag.normal(size=(k,k)).astype(np.float32),(AN,AN),interpolation=cv2.INTER_CUBIC)*g for k,g in((7,.055),(16,.034),(40,.017),(90,.007)))
RR=np.hypot(AX,AY); MOUND=np.clip(.36*np.exp(-(RR/.50)**2.4)+nz_*np.clip(1.25-RR/.7,0,1),0,1); DEL=(AX*.55+AY*.20+.62)/1.3+cv2.GaussianBlur(ag.normal(size=(AN,AN)).astype(np.float32),(0,0),9)*1.0
f_=np.array([(j*AN+i,j*AN+i+1,(j+1)*AN+i+1,(j+1)*AN+i) for j in range(AN-1) for i in range(AN-1)]); M['ash']=M['ash']; am=pbr('ashes',rough=1.,noise=.75,nscale=17,bump=.012,bscale=55,spec=.05)
ASH=bmesh('ashheap',np.stack([AX,AY,0*AX-.1],-1).reshape(-1,3),np.full(len(f_),4),f_.ravel(),np.zeros((len(f_)*4,2)),am,0); ca=ASH.data.color_attributes.new('tint','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.tile(np.array([.125,.115,.108,1],np.float32),AN*AN))
def ash(u):
    """u 0..1: how far the ash has been drawn over the fire"""
    k=np.clip((u*1.55-DEL)/.33,0,1); k=k*k*(3-2*k); z=-.06+(MOUND+.075)*k; z=np.where(RR>.80,-.06,z); ASH.data.vertices.foreach_set('co',np.stack([AX,AY,z],-1).astype(np.float32).ravel()); ASH.data.update()
# sparks
SPN=70; sg_=np.random.default_rng(8); SPK=[(sg_.uniform(-.4,.4),sg_.uniform(-.4,.4),sg_.uniform(0,2.2),sg_.uniform(.8,2.0),sg_.uniform(0,6)) for _ in range(SPN)]
sm_=bpy.data.meshes.new('spk'); ic_=np.array([(0,0,1),(.94,0,-.33),(-.47,.82,-.33),(-.47,-.82,-.33)]); sm_.from_pydata(np.zeros((SPN*4,3)).tolist(),[],[tuple(4*i+q for q in f) for i in range(SPN) for f in((0,1,2),(0,2,3),(0,3,1),(1,3,2))]); se_,_=emis('spark',(1,.33,.06),60); sm_.materials.append(se_); so_=bpy.data.objects.new('spk',sm_); S.collection.objects.link(so_); so_.visible_diffuse=False; so_.visible_volume_scatter=False
def sparks(t,amp=1.):
    V=[]
    for x,y,p,l,ph in SPK:
        a=((t+p)%2.2)/l; s=.0032*(1-a)*amp if a<1 else 0; h=.25+a*l*1.05; V.append(np.array([x*(1-.3*a)+.10*math.sin(a*7+ph)*a,y*(1-.3*a)+.10*math.cos(a*6+ph)*a,h])+ic_*max(s,0)*np.array([1,1,2.6]))
    sm_.vertices.foreach_set('co',np.concatenate(V).astype(np.float32).ravel()); sm_.update()
# ---- Tom
TX,TY,TR=-1.42,.10,1.02; SEAT=.30; fw=np.array([math.sin(TR),-math.cos(TR),0])
def tompose(a,t,yaw=-.05,pit=-.02,le=.10,sh=1.,gz=(0,.08),blink=None):
    k=a.k; G=a.rest(); br=math.sin(2*pi*t/2.7); q=shiver(t,sh); root=np.array([.0012*q,0,SEAT+.085*k]); G['Hips']=Rx(-.05); G['LHipJoint']=G['RHipJoint']=G['Hips']; G['LowerBack']=Rx(le*.7); G['Spine']=Rx(le*1.3+.006*br)@Rz(.006*q); G['Spine1']=Rx(le*1.9-.012*br)@Rz(.012*q)
    for b in a.bones:
        if b.startswith(('LeftSh','RightSh','Neck','Head')): G[b]=G['Spine1'].copy()
    G['LeftShoulder']=G['Spine1']@Ry(-.05-.012*br+.02*q); G['RightShoulder']=G['Spine1']@Ry(.05+.012*br+.02*q)
    for sd,l,s in(('Left','LL',1),('Right','RL',-1)): a.ik(G,root,l,np.array([s*.085*k,(-.40+.03*s)*k,a.h(sd+'Foot')[2]-a.floor]),(s*.12,-1,.9)); G[sd+'Foot']=Rz(s*.18); G[sd+'ToeBase']=G[sd+'Foot']
    P=a.fk(G,root); kn=(P[a.I['LeftLeg']]+P[a.I['RightLeg']])/2; rub=.018*math.sin(t*4.2)*max(0,math.sin(t*.9+.8))
    for sd,l,s in(('Left','LA',1),('Right','RA',-1)): a.ik(G,root,l,kn+np.array([s*.055*k,-.055*k+.02*s+s*rub,.055*k]),(s*.9,.35,-.5)); a.hand(G,l[0],rv((0,0,1),-s*.75)@G[sd+'ForeArm'])
    look(G,yaw+.004*q,pit+.006*q,.04); a.zfloor=0; a.apply(G,root,(TX,TY,0),TR,{'blink':max(.10,blinkf(t,21)) if blink is None else blink,'worry':.12},gz)
TOMC='cloak_tom.npz'
if A.sim or not os.path.exists(TOMC): _a=Actor('boy',1); tompose(_a,0,sh=0); simcloak(_a,TOMC,fw); [bpy.data.objects.remove(o) for o in _a.objs]
TOM=Person('boy',2,'short02',(.17,.115,.065),TOMC); ball('sack',(TX-fw[0]*.03,TY-fw[1]*.03,.15),.30,(.25,.20,.13),s=(1,1,.56),u=36,v=20); flush()
BRE=Breath()
# ---- the two men with rakes
def mkrake(): cyl('wood',(0,0,0),(0,0,2.15),.017,(.17,.11,.06),seg=10); box('wood',(0,0,.0),(.34,.028,.10),(.10,.065,.038)); box('wood',(0,.0,.055),(.20,.030,.03),(.10,.065,.038)); [box('iron',(x,0,.03),(.02,.040,.05),IR) for x in(-.03,.03)]
def rakepose(a,t,x,y,rz,tip,seed=0,lk=(0,.32),lean=.20,gr=None):
    k=a.k; G=a.rest(); ph=seed*2.1; Q=Rz(rz); T=Q.T@(np.asarray(tip,float)-np.array([x,y,0])); reach=np.clip((-T[1]-1.45)*.5,-.12,.16); root=a.h('Hips').copy(); root[2]+=-a.floor-.045*k; root[1]+=-.05-reach*.5; tw=.10*math.sin(t*2.3+ph); G['Hips']=Rx(lean*.35)@Rz(tw*.3); G['LHipJoint']=G['RHipJoint']=G['Hips']; G['LowerBack']=Rx(lean*.7+reach*.3)@Rz(tw*.5); G['Spine']=Rx(lean+reach*.6)@Rz(tw*.8); G['Spine1']=Rx(lean*1.35+reach)@Rz(tw)
    for b in a.bones:
        if b.startswith(('LeftSh','RightSh','Neck','Head')): G[b]=G['Spine1'].copy()
    for sd,l,s,dy in(('Left','LL',1,-.20),('Right','RL',-1,.16)): a.ik(G,root,l,np.array([s*.12*k,(a.h(sd+'Foot')[1]+dy*k),a.h(sd+'Foot')[2]-a.floor]),(s*.3,-1,0)); G[sd+'Foot']=Rz(s*.25); G[sd+'ToeBase']=G[sd+'Foot']
    P=a.fk(G,root); c=(P[a.I['LeftArm']]+P[a.I['RightArm']])/2+np.array([.03*np.sign(T[0]),-.29*k,-.27*k]); d=(T-c); d/=np.linalg.norm(d)
    lo=.05; hi=-.24; lf=T[0]>0
    for sd,s,u in(('Left',1,lo if lf else hi),('Right',-1,hi if lf else lo)):
        if gr: gr.hold(G,root,sd,c+d*u*k,d,(s*.9,.45,-.6)); a.gerr=max(getattr(a,'gerr',0),gr.err)
        else: l=sd[0]+'A'; a.ik(G,root,l,c+d*u*k+np.array([s*.02,0,.015]),(s*.9,.35,-.5)); a.hand(G,l[0],G[sd+'ForeArm'])
    look(G,*lk); a.zfloor=0; a.apply(G,root,(x,y,0),rz,{'blink':blinkf(t,seed+3)},(0,.05)); return Q@(-d)
MENP=[('father','short04',.72,1.95,.18,'cloak_m0.npz',(.085,.095,.085),(.10,.075,.05),4),('cop','short04',-.62,2.0,-.12,'cloak_m1.npz',(.13,.07,.05),(.08,.085,.09),9)]
AK=[0.]
def tipat(i,t): 
    c=t*1.9+i*2.4; s=.5-.5*math.cos(c); x,y=.30-.62*i+.10*math.sin(c*.5),.62-.62*s; k=min(1,AK[0]*1.6); zh=.40-.06*s; zl=.36*math.exp(-(math.hypot(x,y-.03)/.52)**2.4)+.055; return np.array([x,y,zh*(1-k)+max(zl,.30*(1-k))*k+(.10-.05*k)*max(0,-math.sin(c))])
MEN=[]
USEM=any(j[0] in('s1a','s1b','s2','a1','f1') for j in JOBS) or A.sim
if USEM:
    for i,(nm,cap,x,y,rz,cp,cc,tc,sd) in enumerate(MENP):
        if A.sim or not os.path.exists(cp): _a=Actor(nm,1); tunicize(_a); _a.sk=None; rakepose(_a,0,x,y,rz,tipat(i,0),sd,gr=Grip(_a,nm)); simcloak(_a,cp,(math.sin(rz),-math.cos(rz),0),rad=.52,R0=.084,lift=-.004,slope=.8); [bpy.data.objects.remove(o) for o in _a.objs]
        MEN.append((Person(nm,1,cap,cc,cp,tunic=tc,nh=26000),x,y,rz,sd,group(mkrake)))
GR=[Grip(m[0].a,q[0]) for m,q in zip(MEN,MENP)]
def men(t,on=True):
    for p,*_,rk in MEN:
        for o in p.a.objs+[h.o for h in p.things]+[p.ck.o]: o.hide_render=(not on) or bool(o.get('hid'))
        show(rk,on)
    if not on: return
    for i,(p,x,y,rz,sd,rk) in enumerate(MEN):
        tip=tipat(i,t); d=rakepose(p.a,t,x,y,rz,tip,sd,gr=GR[i]); p.sync(); dv=Vector(d); xv=dv.cross(Vector((0,0,1))).normalized(); yv=dv.cross(xv); rk.matrix_world=Matrix.Translation(Vector(tip))@Matrix((xv,yv,dv)).transposed().to_4x4()
# ---- light and air
for y in(-.2,3.8,7.8,11.4):
    o=light('SPOT',(-W-5.2,y-1.2,8.1),(-W-.4,y,3.62),23000 if y<7 else 9000,(.36,.58,1),.18,'moon'); o.data.spot_size=.36; o.data.spot_blend=.4
light('AREA',(1.6,.7,9.3),(0,.7,0),420,(.45,.63,1),.9); FILL=light('AREA',(0,-5.8,3.6),(0,3,1),70,(.35,.52,1),3.); sky((.02,.032,.06),(.01,.016,.035),.6)
ee.inputs[1].default_value=9
HZ=haze((0,2.7,5),(2*W+.8,20.4,11)); EMB=light('POINT',(0,0,.52),(0,0,0),0,(1,.30,.07),.25,'emb')
def air(t): HZ.default_value=(-.05*t,-.03*t,-.16*t)
def tom(t,br=True,**k): tompose(TOM.a,t,**k); TOM.sync(); BRE.update(t,TOM.a,ph=1.2,amp=1 if br else 0)
def s1a(t,f):
    air(t); F.frame(f); ash(0); sparks(t); men(t); tom(t); u=ease(t/3.4*.9+.05); view(mix3((.62,-3.35,1.02),(.42,-2.75,1.00),u),(.0,1.6,1.02),25,2.8,3.3,t,.006)
def s1b(t,f):
    air(t+3.2); F.frame(f); ash(.0+.10*ease(t/2.9)); sparks(t+3); men(t+3.25); tom(t+3.25); u=t/2.95; view(mix3((-1.75,-1.05,.62),(-1.45,-1.30,.70),u),(.12,1.2,1.12),30,2.4,2.9,t,.008)
def s2(t,f):
    air(t+6.2); u=t/2.7; F.frame(150+t*24*1.0,max(.0,1-ease((t-1.0)/1.6))); a=min(1,(t+.02)/2.55)**1.1; ash(.12+.88*a); AK[0]=.12+.88*a; sparks(t+6,1.5*(1-u*.6)); men(t+6.2); tom(t+6.2); ee.inputs[1].default_value=9*(1-.80*ease(t/2.4)); EMB.data.energy=26*(1-.75*ease((t-.6)/1.9)); view(mix3((.78,-1.72,.78),(.60,-1.42,.72),u),(-.02,.12,.32),34,2.2,1.75,t,.005)
def embers(t,e=7.): ash(1.); F.o.hide_render=True; [setattr(l.data,'energy',0) for l in F.l]; ee.inputs[1].default_value=4; EMB.data.energy=e*(1+.10*math.sin(t*5.1)+.07*math.sin(t*8.7+1)); sparks(t,0)
def s3(t,f):
    men(t,False); FILL.data.energy=150; air(t+9); embers(t,34*(1-.55*ease(t/3.8))); yaw=key(t,(0,-.05),(1.5,-.05),(2.6,.10),(4.6,.13)); pit=key(t,(0,.10),(1.5,.10),(2.7,-.20),(4.6,-.24)); tom(t,yaw=yaw,pit=pit,gz=(0,key(t,(0,.12),(1.4,.12),(2.2,-.10)))); h=Vector(TOM.a.Pw[TOM.a.I['Head']])*0+Vector((TX,TY,0))+Vector((fw[0]*.11,fw[1]*.11,.815)); c=h+Vector((fw[0]*.80+.10,fw[1]*.80-.66,.05)); v_=t/4.6; view(c.lerp(h,.10*v_),h+Vector((.05,.12,-.03)),46,5.,(h-c).length*(1-.10*v_)-.02,t,.003)
def s4(t,f):
    men(t,False); air(t+13); embers(t,22); tom(t+4.6,yaw=.10,pit=key(t,(0,-.10),(1.6,.16)),le=key(t,(0,.10),(2.2,.20))); u=ease((t-.15)/4.6); FILL.data.energy=330; view(mix3((-.55,-1.25,1.55),(.15,-2.0,5.7),u),mix3((-1.25,.35,.62),(-.45,1.75,.0),u),mix3((34,0,0),(22,0,0),u)[0],4.,None,t,.004)
for q in('s1a','s1b','s2','s3','s4'): ANIM[q]=globals()[q]
