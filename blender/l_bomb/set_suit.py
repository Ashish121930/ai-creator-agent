"""the suit in the studio"""
env('studio_small_03_1k',.7,1.0,*BG); EXPO=.0; studio(1.15,(0,0,1.05)); os.environ['TMB']='30'; NEED={j[0] for j in JOBS}
B=BSuit('pil'); FLR=ob(P_().lathe('blk',[(0,-.03),(1.1,-.03),(1.15,-.02),(1.15,0),(0,0)],80).make('ped')); M2=Pax('teen') if 'c2' in NEED else None; XF1=mix_fade(MT['bgrn']); XF2=mix_fade(MT['bgrd']); XF1.default_value=XF2.default_value=1.; HLT=[]
def me(t,rz=0.,L=(.52,-.12,.92),R=(-.52,-.12,.92),x=0.,**k): c,s=math.cos(rz),math.sin(rz); W=lambda v:None if v is None else np.array([x+c*v[0]-s*v[1],s*v[0]+c*v[1],v[2]]); act(B.P.a,t,(x,0,.0),rz,L=W(L),R=W(R),feet=((.19,-.03),(-.19,.03)),seed=2,**k); B.show(True,k_helm[0]); B.set()
k_helm=[True]
def cln(): 
    k_helm[0]=True; hide(EXTRA); M2 and hide(M2.a.objs); XF1.default_value=XF2.default_value=1.; hide([FLR],False)
EXTRA=[]
def add(o): EXTRA.append(o); return o
W80=add(text3('80 lb','gold',.30,.02,None,(.95,-.2,1.25),(pi/2,0,0))); RG=[add(ob(P_().tube('gold',[(.13*math.cos(a),0,.13*math.sin(a)) for a in L_(0,2*pi,50)],.012,10,False).make('ring'))) for _ in range(2)]
def a2(t,x,u): cln(); me(t,-.7+1.0*smooth(u)); put(W80,(.92,-.3,1.35),bump(t,3.35,10,7)); q=smooth(u); cu((.35-.1*q,-4.3+.3*q,1.25),(.28,0,.98),36,t)
ANIM['a2']=a2
def rings(t,t0):
    for i,o in enumerate(RG): h=B.hands[i]+np.array([0,-.02,-.08]); put(o,h+[0,-.12,0],max(0,min(1.1,bump(t,t0+.12*i,11,8)))); 
def a3(t,x,u): cln(); w=.05*math.sin(t*2); me(t,0.,L=(.33,-.42,1.12+w),R=(-.33,-.42,1.12-w),lk=(0,.25)); rings(t,6.0); q=smooth(u); cu((.5-.4*q,-2.35+.3*q,1.30),(0,-.25,1.12),36,t)
ANIM['a3']=a3
def c2(t,x,u): cln(); me(t,-.15,x=.62); hide(M2.a.objs,False); act(M2.a,t,(-.72,0,0),.12,seed=4,lk=(0,0),feet=((.12,0),(-.12,.03))); q=smooth(u); cu((.3-.3*q,-4.6+.2*q,1.2),(0,0,.95),36,t)
ANIM['c2']=c2
# the four layers that slide out of the chest
LYR=[]; LN9=[]
def chestp(w,h,d,mt,cur=.10,rad=.05): 
    n=16; V=[];F=[]
    for y in(0,d):
        for i in range(n+1):
            for j in range(n+1): a=(i/n-.5)*2; b=(j/n-.5)*2; r=1-.0*a; wx=w/2*(1-.16*max(0,b)**2.2-.05*max(0,-b)**2); V.append((a*wx,y+cur*(a*a)*(1 if True else 0),b*h/2))
    m=n+1; q=lambda f,i,j:f*m*m+i*m+j; F=[(q(0,i,j),q(0,i+1,j),q(0,i+1,j+1),q(0,i,j+1)) for i in range(n) for j in range(n)]+[(q(1,i,j),q(1,i,j+1),q(1,i+1,j+1),q(1,i+1,j)) for i in range(n) for j in range(n)]+[(q(0,i,0),q(1,i,0),q(1,i+1,0),q(0,i+1,0)) for i in range(n)]+[(q(0,i,n),q(0,i+1,n),q(1,i+1,n),q(1,i,n)) for i in range(n)]+[(q(0,0,j),q(0,0,j+1),q(1,0,j+1),q(1,0,j)) for j in range(n)]+[(q(0,n,j),q(1,n,j),q(1,n,j+1),q(0,n,j+1)) for j in range(n)]; p=P_(); p.add(V,F,mt); o=ob(p.make('lyr')); o.data.set_sharp_from_angle(angle=.7); b=o.modifiers.new('b','BEVEL'); b.width=.006; b.segments=3; b.limit_method='ANGLE'; b.angle_limit=.9; return o
sm('kev9',(.92,.62,.10),.6,nor='weave_n',ns=20,nst=.9); sm('platw',(.66,.68,.70),.28,coat=.5); sm('foam9',(.10,.34,.72),.85,nor='leather_n',ns=9,nst=.4); sm('line9',(.62,.64,.62),.9)
if NEED&{'c3','m1'}:
    for i,(mt,d,nm) in enumerate((('bgrn',.02,'FABRIC'),('kev9',.035,'FIBER'),('platw',.03,'HARD PLATE'),('foam9',.06,'FOAM'))): LYR.append(add(chestp(.44,.52,d,mt))); LN9.append(add(text3(nm,'wtx',.085,.004,None,(0,0,0),(pi/2,0,0))))
def layers(t,t0,sp=.36):
    for i,(o,l) in enumerate(zip(LYR,LN9)): k=max(0,min(1.05,bump(t,t0+.16*(3-i),7,6))); hide([o],k<.02); o.location=(0-.0,-.25-.09-sp*(3.3-i)*k,1.20); o.rotation_euler=(0,0,0); s=max(0,min(1.1,bump(t,t0+.75+.16*(3-i),10,7))); hide([l],s<.02); l.location=(0,o.location[1],1.53+.13*(i%2)); l.scale=(max(.01,s),)*3; l.rotation_euler=(pi/2,0,.95)
def c3(t,x,u): cln(); me(t,0.,lk=(0,0)); layers(t,57.2); q=smooth(u); view(orbit((0,-.55*smooth((t-57)/1.5),1.18),3.7-.2*q,.05+.90*smooth((t-56.6)/2.2)+.08*u,.10)+hand(t,2),V3((0,-.62*smooth((t-57)/1.5),1.17)),37)
ANIM['c3']=c3
# old suit: thick plates only
sm('oldl',(.22,.13,.07),.8,nor='leather_n',ns=5,nst=.6); OLD=[]; SK=Streaks('spk',220,.004); rq=np.random.default_rng(4).normal(0,1,(220,4)); FR=[add(ob(P_().add([(.0,-.03,0),(.03,.01,.01),(-.01,.02,.03),(-.03,0,-.01),(0,.0,.045)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(0,3,2,1)],'spst',False).make('fr'))) for _ in range(22)]; fq=np.random.default_rng(6).uniform(-1,1,(22,5))
if 'd6' in NEED:
    p=P_(); [p.cushion('oldl',(0,-.29,1.34-.23*i),(.50,.07,.21),.03,None,.02,8) for i in range(4)]; [p.lathe('bras' if 'bras' in MT else 'spst',[(0,.012),(.014,.008),(.016,0)],12,Matrix.Translation((sx*.20,-.33,1.34-.23*i))@Matrix.Rotation(pi/2,4,'X')) for i in range(4) for sx in(-1,1)]; OLD.append(add(ob(p.make('old'))))
def d6(t,x,u):
    cln(); me(t,0.); hide(OLD,False); XF1.default_value=1.; on=t>93.7
    for i,o in enumerate(FR):
        t0=93.75+.06*(i%14)+.02*i; y=t-t0; c=np.array([.20*fq[i,0],-.34,1.02+.36*fq[i,1]]); d=np.array([.9*fq[i,2],-2.6,.5+.8*fq[i,3]]); hide([o],y<-.45 or y>1.1); o.location=c+(np.array([.3*fq[i,2],-5.5,.2*fq[i,3]])*(-y) if y<0 else d*y+np.array([0,0,-3.*y*y])); o.rotation_euler=(9*t+i,7*t,i)
    a=np.arange(220)%22; y=t-(93.75+.06*(a%14)+.02*a); C=np.stack([.20*fq[a,0],0*a-.35,1.02+.36*fq[a,1]],1); D=np.stack([rq[:,0],-np.abs(rq[:,1])-.3,rq[:,2]],1)*1.2; ok=(y>0)&(y<.35); SK.o.hide_render=not on; SK.set(C+D*np.maximum(0,y)[:,None],D,.03,ok); q=smooth(u); cu((-.7+.5*q,-3.3+.5*q,1.3),(0,0,1.12),36,t)
ANIM['d6']=d6
def g3(t,x,u): cln(); SK.off(); k=smooth((t-190.6)/.8); me(t,pi*(1-.80*k)+.5*0); XF1.default_value=.62; spine=smooth((t-189.6)/.5)*(1-k); glow(t,('SPINE',spine),('HEAD',smooth((t-191.2)/.5))); q=smooth(u); cu((.4-.3*q,-3.6-.0*q,1.35+.12*k),(0,0,1.15+.18*k),36,t)
em('glwy',(1,.70,.08),1.5); em('glwg',(.10,1,.35),1.3); em('glwr',(1,.16,.04),1.7); SPN=add(ob(bpy.data.meshes.new('spn'))); HDG=add(ob(P_().lathe('glwy',[(.165*math.sin(q),-.19*math.cos(q)) for q in L_(1.0,pi,24)],36).make('hdg'))); GF=mix_fade(MT['glwy'])
def glow(t,sp,hd):
    k=sp[1]; hide([SPN],k<.02); hide([HDG],hd[1]<.02); GF.default_value=.55+.25*math.sin(t*6)
    if k>.02: p=P_(); [ball_(p,'glwy',tuple(B.S1-B.fw*.262+B.up*z),.055*k,14,(1.3,.6,.85)) for z in(-.24,-.14,-.04,.06,.16)]; old=SPN.data; SPN.data=p.make('spn'); bpy.data.meshes.remove(old)
    if hd[1]>.02: HDG.matrix_world=B.H.matrix_world@Matrix.Translation((0,.012,.012))@Matrix.Scale(1.06*hd[1],4)
ANIM['g3']=g3
ORG=[]
if NEED&{'h4','i1','j6'}:
    p=P_(); [ball_(p,'glwg',(s*.075,0,0),.062,18,(1,.9,1.7)) for s in(-1,1)]; ORG.append(add(ob(p.make('lun')))); ORG.append(add(ob(P_().tube('glwg',[(.17*math.cos(a),.0,.17*math.sin(a)) for a in L_(0,2*pi,50)],.014,10,False).make('hr')))); ORG.append(add(ob(P_().tube('glwg',[(.27*math.cos(a),.0,.29*math.sin(a)) for a in L_(0,2*pi,50)],.014,10,False).make('cr'))))
CK9=[add(check(.16)) for _ in range(3)]
def h4(t,x,u):
    cln(); SK.off(); me(t,-.1+.2*u); k=smooth((t-213.6)/.5); XF1.default_value=XF2.default_value=1-.72*k; hide([ORG[0]],t<215.6); ORG[0].location=B.S1+B.fw*.03+np.array([0,0,.03]); 
    for o,c,t0,j in((ORG[1],B.hd+[0,-.25,.0],214.4,0),(ORG[2],B.S1+[0,-.34,0],215.1,1)): s=max(0,min(1.1,bump(t,t0,11,8))); hide([o],s<.02); o.location=c; o.scale=(max(.01,s*(1.2 if j==0 else 1)),)*3
    for j,(c,t0) in enumerate(((B.hd+[.30,-.25,.05],214.4),(B.S1+[.38,-.34,.05],215.1),(B.S1+[.38,-.34,-.18],215.8))): put(CK9[j],c,max(0,min(1.1,bump(t,t0+.1,11,8))))
    q=smooth(u); cu((.3-.3*q,-3.3+.4*q,1.35),(0,0,1.22),36,t)
ANIM['h4']=h4
HWV=[add(ob(P_().tube('glwr',resample([(0,0,0),(.03,0,.06),(-.03,0,.13),(.02,0,.20),(0,0,.27)],[1]*5,30)[0],[.003+.008*math.sin(pi*k/29) for k in range(30)],10).make('hw'))) for _ in range(14)]; TH=[]
def i1(t,x,u):
    cln(); SK.off(); me(t,.0,lk=(.1*math.sin(t),.1+.1*math.sin(t*2)),mor={'open':.3+.15*math.sin(t*5),'squint':.4}); k=smooth((t-219.2)/.6); XF1.default_value=XF2.default_value=1-.62*k
    for i,o in enumerate(HWV): f=((i*.618+t*.55)%1); g=math.sin(pi*f)*k; hide([o],g<.03); o.location=(.17*math.sin(i*2.4),-.10+.14*math.cos(i*1.7),.45+1.0*((i*.37)%1)+.10*f); o.scale=(g*.9+.01,)*3
    q=smooth(u); cu((-.6+.4*q,-3.5+.6*q,1.32),(0,0,1.12),36,t)
ANIM['i1']=i1
if 'i2' in NEED:
    MC=Pax('mec'); a_=MC.a; COOL=add(ob(bpy.data.meshes.new('cool'))); CW=add(Dots('airb' if 'airb' in MT else 'bub',.0085,360,2).o); cw_=np.random.default_rng(3).uniform(0,1,(360,2)); sm('undw',(.20,.22,.25),.85,nor='weave_n',ns=14,nst=.5); [ (p[0].data.materials.clear(),p[0].data.materials.append(MT['undw'])) for n,p in a_.parts.items() if 'suit' in n]; sm('tubb',(.05,.35,.95),.2,alpha=.75,coat=1.,emit=(.03,.3,1,.45)); EXTRA+=a_.objs; TBP=[]
def i2(t,x,u):
    cln(); SK.off(); B.show(False); hide(a_.objs,False); hide(EXTRA[:-len(a_.objs)]); act(a_,t,(0,0,0),-.35+.6*smooth(u),L=None,R=None,seed=2,lk=(0,0),feet=((.14,0),(-.14,.02))); from mathutils.bvhtree import BVHTree; J=lambda b:np.array(a_.Pw[a_.I[b]],float); bpy.context.view_layer.update(); sp=[p[0] for n,p in a_.parts.items() if 'suit' in n][0]; T=BVHTree.FromObject(sp,bpy.context.evaluated_depsgraph_get()); H,S1,N=J('Hips'),J('Spine1'),J('Neck'); R=a_.R[a_.I['Spine1']].astype(float); p=P_(); paths=[]
    for i in range(9):
        z=(H+(N-H)*(.10+.085*i)); P=[]
        for a in L_(-1.25,1.25,22) if i%2==0 else L_(1.25,-1.25,22):
            d=R@np.array([math.sin(a),-math.cos(a),0]); h=T.ray_cast(V3(z+d*.6),V3(-d)); 
            if h[0]: P.append(np.array(h[0])+d*.008)
        if len(P)>4: paths.append(np.array(P))
    full=np.concatenate(paths); p.tube('tubb',full,.0085,8)
    for sd in('Left','Right'):
        for a_0,a_1,n_ in((sd+'UpLeg',sd+'Leg',6),(sd+'Arm',sd+'ForeArm',4)):
            A0,A1=J(a_0),J(a_1); ax=(A1-A0)/np.linalg.norm(A1-A0); e1=np.cross(ax,[0,1.,0]); e1/=np.linalg.norm(e1); e2=np.cross(ax,e1); P=[]
            for g in L_(0,1,n_*16): an=g*n_*2*pi; d=e1*math.cos(an)+e2*math.sin(an); c=A0+(A1-A0)*(.12+.78*g); h=T.ray_cast(V3(c+d*.17),V3(-d)); h[0] and P.append(np.array(h[0])+d*.007)
            len(P)>4 and p.tube('tubb',np.array(P),.0075,8)
    hide([COOL,CW],False); old=COOL.data; COOL.data=p.make('cool'); bpy.data.meshes.remove(old); k=((cw_[:,0]+t*.10)%1)*(len(full)-1); i=k.astype(int); f=(k-i)[:,None]; P=full[i]*(1-f)+full[np.minimum(len(full)-1,i+1)]*f+(np.array([0,-.004,0])); CW.data.vertices.foreach_set('co',P.astype(np.float32).ravel()); CW.data.update(); q=smooth(u); cu((.4-.4*q,-3.1+.5*q,1.30),(0,0,1.10),36,t)
ANIM['i2']=i2
def j1(t,x,u): cln(); SK.off(); k=smooth((t-235.2)/.7); me(t,0.,L=(.40,-.35,1.05+.12*k),R=(-.40,-.35,1.05+.12*k),lk=(0,.25)); rings(t,235.9); q=smooth(u); cu((-.6+.6*q,-4.1+1.5*q,1.25),(0,-.1,1.05+.08*q),36,t)
ANIM['j1']=j1
def j6(t,x,u):
    cln(); SK.off(); me(t,.12*math.sin(t*.5),L=(.42,-.32,1.10),R=(-.42,-.32,1.10),lk=(0,.1)); s=max(0,min(1.1,bump(t,261.3,11,8)))*(1-smooth((t-263.0)/.3)); hide([ORG[2]],s<.02); ORG[2].location=B.S1+[0,-.34,0]; ORG[2].scale=(max(.01,s),)*3; rings(t,263.3); q=smooth(u); cu((.9-.9*q,-3.9+.7*q,1.3),(0,-.05,1.05),36,t)
ANIM['j6']=j6
def k1(t,x,u): cln(); SK.off(); me(t,-.5+.5*smooth(u)); q=smooth(u); cu((-.2+.2*q,-3.1-1.0*q,1.25),(0,0,1.02),36,t)
ANIM['k1']=k1
def m1(t,x,u): cln(); SK.off(); me(t,0.); layers(t,333.0); q=smooth(u); view(orbit((0,-.45,1.15),3.9,.85-.25*q,.10)+hand(t,2),V3((0,-.55,1.13)),37)
ANIM['m1']=m1
