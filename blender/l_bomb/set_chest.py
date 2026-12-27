"""through the chest of the suit, cut open: outside is left (-x), the man is right"""
env('studio_small_03_1k',.75,1.0,*BG); EXPO=-.1; area((.4,-2.2,1.8),(0,0,0),.9,48,(1,.95,.88)); area((-1.8,-1.5,.6),(0,0,0),.9,30,(.5,.72,1)); area((.6,1.8,1.4),(0,0,0),.8,28,(1,.8,.6)); os.environ['TMB']='40'
sm('sfab',(.085,.12,.055),.8,nor='weave_n',ns=16,nst=.7); sm('skev',(.92,.62,.10),.6,nor='weave_n',ns=26,nst=.9); sm('spla',(.72,.74,.76),.28,coat=.5); sm('sfoa',(.09,.33,.75),.85,nor='leather_n',ns=12,nst=.5); sm('slin',(.66,.68,.66),.9,nor='weave_n',ns=30,nst=.5); sm('sski',(.72,.42,.30),.55); sm('sbon',(.85,.80,.68),.5); sm('slun',(.86,.30,.28),.45,nor='leather_n',ns=8,nst=.4,coat=.3); sm('smus',(.55,.10,.08),.5); em('wav',(.55,.90,1.),1.9); sm('wavs',(.4,.8,1.),.05,alpha=.35,emit=(.2,.7,1,.7)); LB=[q for q in MT['slun'].node_tree.nodes if q.type=='BSDF_PRINCIPLED'][0]; LB.inputs['Emission Color'].default_value=(1,.06,.02,1); KP=mix_fade(MT['spla']); KF=mix_fade(MT['sfoa']); 
H9=1.05; CV=lambda z,x=0.:-.10*(z/.5)**2*-1*1.0
def slab_(mt,x0,x1,par=None,D=.62,n=36):
    p=P_(); V=[];F=[]
    for y in(0,D):
        for i in range(n+1): z=-H9/2+H9*i/n; V+=[(x0+CV(z),y,z),(x1+CV(z),y,z)]
    m=2*(n+1); q=lambda f,i,k:f*m+2*i+k; p.add(V,[(q(0,i,0),q(0,i,1),q(0,i+1,1),q(0,i+1,0)) for i in range(n)],mt,False); p.add(V,[(q(0,i,1),q(1,i,1),q(1,i+1,1),q(0,i+1,1)) for i in range(n)]+[(q(1,i,0),q(0,i,0),q(0,i+1,0),q(1,i+1,0)) for i in range(n)],mt,True); p.add(V,[(q(0,n,0),q(0,n,1),q(1,n,1),q(1,n,0)),(q(0,0,0),q(1,0,0),q(1,0,1),q(0,0,1))],mt,False); o=ob(p.make('sl'),par=par); b=o.modifiers.new('b','BEVEL'); b.width=.004; b.segments=2; b.limit_method='ANGLE'; b.angle_limit=.9; return o
LX=dict(sfab=(-.330,-.308),skev=(-.300,-.262),spla=(-.252,-.200),sfoa=(-.192,-.070),slin=(-.062,-.044)); OB={k:slab_(k,*v) for k,v in LX.items()}
MAN=empty(); slab_('sski',-.034,-.022,MAN); slab_('smus',-.022,.016,MAN); p=P_(); [p.lathe('sbon',[(0,-.02),(.034,-.015),(.036,0),(.034,.3),(0,.3)],22,Matrix.Translation((.048+CV(z),0,z))@Matrix.Rotation(-pi/2,4,'X')@Matrix.Diagonal((.75,1,1,1))) for z in(-.40,-.24,-.08,.08,.24,.40)]; ob(p.make('ribs'),par=MAN); s=Sol(['slun']*3); s.add(P_().lathe('steel',[(math.sin(q),-math.cos(q)) for q in L_(0,pi,36)],48,Matrix.Translation((.335,0,0))@Matrix.Diagonal((.235,.30,.46,1)))); s.cut((0,-2,0),(6,4,6),2); LU=s.done(MAN,.5); AV=Dots('wav',.0065,260,1); vq=np.random.default_rng(4).uniform(-1,1,(260,4))
LBL={k:text3(n,mt,.052,.003,None,(0,0,0),(pi/2,0,0)) for k,(n,mt) in dict(spla=('HARD PLATE','wtx'),sfoa=('SOFT FOAM','wtx'),man=('HIM','gold'),arm=('ARMOR ONLY','wtx'),pad=('PADDING ONLY','wtx')).items()}
def wsheet(n=30): 
    o=ob(bpy.data.meshes.new('wv')); return o
WVS=[wsheet() for _ in range(5)]; XX=cross(.16); CK=check(.17); SK=Streaks('spk',160,.0016); rq=np.random.default_rng(5).normal(0,1,(160,4))
def front(i,x,a,th=.010,mt='wav'):
    """a curved pressure front standing at x, strength a"""
    o=WVS[i]; hide([o],a<.03)
    if a<.03: return
    p=P_(); n=26; V=[(x+CV(z)*.9,y,z) for y in(-.012,.40) for z in L_(-.46,.46,n)]; p.add(V,[(k,k+1,n+k+1,n+k) for k in range(n-1)],'wavs',True); p.tube(mt,[(x+CV(z)*.9,-.014,z) for z in L_(-.46,.46,n)],[th*a*(.35+.65*math.cos(z/.46*1.35)) for z in L_(-.46,.46,n)],8); old=o.data; o.data=p.make('wv'); bpy.data.meshes.remove(old)
def base(t,parts=('sfab','skev','spla','sfoa','slin'),hurt=0.,push=0.,man=True):
    [hide([o],k not in parts) for k,o in OB.items()]; [setattr(o,'location',(0,0,0)) for o in OB.values()]; hide([MAN],not man); MAN.location=(push,0,0); LB.inputs['Emission Strength'].default_value=hurt; [hide([l]) for l in LBL.values()]; hide(WVS+[XX,CK]+FRG); SK.off(); a=vq; P=np.stack([.335+push+.19*a[:,0]*np.sqrt(np.maximum(0,1-a[:,2]**2)),.0-.006+0*a[:,1],.40*a[:,2]],1)+.003*np.sin(t*5+a[:,:3]*30); AV.set(P if man else P*0-9)
def lbl(k,c,t,t0): s=max(0,min(1.1,bump(t,t0,10,7))); hide([LBL[k]],s<.02); LBL[k].location=c; LBL[k].scale=(max(.01,s),)*3
sm('frg9',(.24,.25,.27),.3,.9); FRG=[]; _g=np.random.default_rng(9)
for i in range(9): v=_g.uniform(-1,1,(6,3))*.022; p=P_(); p.add([tuple(a) for a in v],[(0,1,2),(0,2,3),(0,3,4),(0,4,1),(5,2,1),(5,3,2),(5,4,3),(5,1,4)],'frg9',False); FRG.append(ob(p.make('fr')))
def cyc(t,t0,per): return (t-t0)%per if t>t0 else -1
def d7(t,x,u):
    second=t>100.95; arm=not second; y=cyc(t,96.3 if arm else 101.1,1.75 if arm else 1.9); hu=0; pr=('spla',) if arm else('sfoa',); 
    if y>=0: hu=math.exp(-1.2*max(0,y-.55))*(y>.55)*(1.6 if arm else 2.6)
    base(t,pr,hu,(.018 if arm else .034)*math.exp(-3*max(0,y-.5))*(y>.5) if y>=0 else 0)
    if 0<=y<1.2: xf=-.75+1.55*y*(1 if arm else 1.05); st=1. if arm else(1. if xf<-.19 else 1.0+.9*min(1,(xf+.19)/.12)); front(0,xf,st if xf<.55 else 0,.012); xf>-.2 and arm and front(1,-.26-.5*(y-.33),.35*(1-y))
    lbl('arm' if arm else 'pad',(-.20,-.05,.60),t,96.0 if arm else 101.0); q=smooth(u); cu((-.35+.35*q,-2.35+.15*q,.12),(.0,0,.04),34.5,t,1.)
ANIM['d7']=d7
def d8(t,x,u): base(t,('spla','sfoa')); k=smooth((t-105.9)/.6); OB['spla'].location=(-.10*(1-k),0,0); lbl('spla',(-.36,-.05,.60),t,106.2); lbl('sfoa',(-.02,-.05,.66),t,106.8); y=cyc(t,103.7,2.4); 0<=y<.5 and front(0,-.95+1.2*y,1.,.012); q=smooth(u); cu((.3-.3*q,-2.4+.2*q,.12),(-.02,0,.05),34.5,t,1.)
ANIM['d8']=d8
def e3(t,x,u):
    base(t,('spla','sfoa'),0,0,t>125.0); 
    for k,t0,dx in(('spla',122.15,-.5),('sfoa',123.45,-.35)): s=smooth((t-t0)/.45); hide([OB[k]],s<.02); OB[k].location=(dx*(1-s),0,0)
    hide([OB['sfab']],False); OB['sfab'].location=(-.55*smooth((t-121.0)/.9),0,0); hide([OB['sfab']],t>122.1); k=smooth((t-125.0)/.45); MAN.location=(.5*(1-k),0,0); AV.o.hide_render=t<125.5; lbl('spla',(-.36,-.05,.60),t,122.3); lbl('sfoa',(-.03,-.05,.66),t,123.6); lbl('man',(.34,-.05,.60),t,125.2); q=smooth(u); cu((-.6+.6*q,-2.5+.15*q,.2-.05*q),(.02,0,.05),34.5,t,1.)
ANIM['e3']=e3
def e4(t,x,u):
    AV.o.hide_render=False; per=5.7; y=(t-126.5)%per if t<137.6 else 9; y=y if t>126.5 else -1
    xf=-.95+.30*y; hit=2.35; base(t,('spla','sfoa'),0,.010*smooth((y-6.0)/.5))
    if y>=0:
        if y<hit: front(0,xf,1.,.015)
        else:
            z=y-hit; front(1,-.26-.42*z,max(0,.85*(1-z/2.2)),.013); d=-.19+.085*z; a=.55*math.exp(-1.15*z); z<2.9 and front(2,min(.10,d),a,.013); OB['spla'].location=(.012*math.exp(-2*z)*math.sin(min(1,z*6)*pi/2),0,0); sq=.020*math.exp(-.8*z)*min(1,z*3); OB['sfoa'].scale=(1-sq*1.4,1,1); OB['sfoa'].location=(-.0*sq,0,0); MAN.location=(.012*math.exp(-1.*max(0,z-1.4))*(z>1.4)*min(1,(z-1.4)*3),0,0)
    if y<hit: OB['sfoa'].scale=(1,1,1)
    lbl('spla',(-.36,-.05,.60),t,126.); lbl('sfoa',(-.03,-.05,.66),t,126.); q=smooth(u); cu((.0-.10*q,-2.35+.35*q,.12),(-.05+.03*q,0,.03),34.5,t,1.)
ANIM['e4']=e4
FZ9=[(-.34,.0),(.05,.0),(.30,.0),(-.12,0),(.18,0),(-.27,0),(.40,0),(-.42,0),(-.02,0)]
def frag(t,deep):
    for i,o in enumerate(FRG): z=FZ9[i][0]; xe=(LX['skev'][0]+.012 if i%3 else LX['spla'][0]+.016) if deep else LX['skev'][0]-.0; y=t-(156.3+.20*i); hide([o],y<-.5); xx=xe+CV(z)+(-3.2*max(0,-y) if y<0 else 0); o.location=(xx,-.006,z); o.rotation_euler=(i*1.3+(9*y if y<0 else 0),i*2.1,i)
def f4(t,x,u):
    AV.o.hide_render=True; base(t,('sfab','skev','spla','sfoa','slin'),0,0,False); frag(t,True); a=np.arange(160)%9; y=t-(156.3+.20*a); C=np.stack([-.335+CV(np.array([FZ9[i][0] for i in a])),0*a-.01,np.array([FZ9[i][0] for i in a])],1); D=np.stack([-np.abs(rq[:,0]),rq[:,1]*.3-.2,rq[:,2]],1)*.5; SK.o.hide_render=False; SK.set(C+D*np.maximum(0,y)[:,None],D,.02,(y>0)&(y<.3)); q=smooth(u); cu((-.75+.35*q,-1.75+.30*q,.12),(-.24+.03*q,0,.02),40,t,1.)
ANIM['f4']=f4
def f5(t,x,u):
    AV.o.hide_render=False; base(t); frag(400,True); k=smooth((t-163.3)/1.4); [setattr(OB[n],'location',(-.42*k*w,0,0)) for n,w in(('sfab',1.35),('skev',1.15),('spla',.95),('sfoa',.6))]; [setattr(o,'location',(o.location[0]-.42*k*(1.15 if i%3 else .95),o.location[1],o.location[2])) for i,o in enumerate(FRG)]; s=max(0,min(1.1,bump(t,167.0,10,7))); put(CK,(-.05,-.12,.0),s); CK.scale=(max(.01,s)*1.0,)*3; q=smooth(u); cu((-.5+.5*q,-2.2+.2*q,.14),(-.18+.14*q,0,.02),40,t,1.)
ANIM['f5']=f5
