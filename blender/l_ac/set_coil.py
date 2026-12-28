"""warm wet air goes in, cool dry air comes out"""
env('studio_small_03_1k',.7,1.0,*BG); EXPO=-.1; studio(1.1); os.environ['TMB']='30'; sm('duct',(.62,.78,.88),.05,alpha=.13,coat=1.); sm('cop',(.78,.34,.16),.25,.9); sm('fros',(.55,.85,1.),.35,emit=(.10,.45,1,.55)); sm('pan',(.55,.57,.60),.3,.8); sm('watr',(.05,.35,.95),.05,alpha=.7,coat=1.,emit=(.02,.25,1,.4)); p=P_()
for z in(-.62,.62): p.rbox('duct',(0,0,z),(3.5,1.0,.02),0,1)
p.rbox('duct',(0,.5,0),(3.5,.02,1.24),0,1); [p.rbox('pan',(x,0,z),(.05,1.04,.05),.01,1) for x in(-1.75,1.75) for z in(-.62,.62)]; [p.rbox('pan',(x,y,0),(.05,.05,1.28),.01,1) for x in(-1.75,1.75) for y in(-.5,.5)]; [p.rbox('pan',(0,y,z),(3.5,.035,.035),.01,1) for y in(-.5,.5) for z in(-.62,.62)]; ob(p.make('duct')); P=[]
for j in range(4):
    x=-.36+.24*j; n=6
    for i in range(n): z=(-.5+.2*i)*(1 if j%2==0 else -1); s=1 if i%2==0 else -1; P+=[(x,-s*.40,z),(x,s*.40,z)]
A_=[]; 
for a,b in zip(P[:-1],P[1:]): A_+=[tuple(np.array(a)*(1-f)+np.array(b)*f) for f in L_(0,1,9)[:-1]]
q=P_(); q.tube('fros',A_+[P[-1]],.040,12); q.tube('cop',[P[0],(P[0][0],-.62,P[0][2]),(P[0][0],-.62,-1.0)],.040,12); q.tube('cop',[P[-1],(P[-1][0],-.62,P[-1][2]),(P[-1][0],-.62,-1.0)],.040,12); ob(q.make('coil')); q=P_(); q.rbox('pan',(0,-.0,-.84),(1.1,.9,.02),0,1); [q.rbox('pan',(sx*.55,0,-.79),(.02,.9,.12),0,1) for sx in(-1,1)]; [q.rbox('pan',(0,sy*.45,-.79),(1.1,.02,.12),0,1) for sy in(-1,1)]; ob(q.make('pan')); WT=ob(P_().rbox('watr',(0,0,0),(1.06,.86,.02),0,1).make('w')); N=900; HD=Dots('dhot',.024,N,2); CD=Dots('dcol',.024,N,2); WDT=Dots('dwat',.017,N,2); aq=np.random.default_rng(4).uniform(0,1,(N,5)); DR=Dots('dwat',.026,70,2); dq=np.random.default_rng(5).uniform(0,1,(70,4)); AR=[arrow_(.55,.05,m) for m in('ahot','ahot','acol','acol')]; TW,TC=text3('WARM, HUMID','ahot',.17,.008,None,(-1.75,-.55,.92),(pi/2,0,0)),text3('COOL, DRY','dcol',.17,.008,None,(1.75,-.55,.92),(pi/2,0,0)); G=text3('COLD COILS','wtx',.15,.008,None,(0,-.55,.92),(pi/2,0,0)); PAP=[ob(P_().rbox('papr',(0,0,.012*k),(1.0,.75,.008),0,1).make('p')) for k in range(9)]; CK=ob(P_().rbox('okgr',(-.30*.4,0,-.12*.4),(.52*.4,.024,.068),.008,2,Matrix.Rotation(pi/4,3,'Y')).rbox('okgr',(.17*.4,0,.10*.4),(1.05*.4,.024,.068),.008,2,Matrix.Rotation(-pi/4,3,'Y')).make('ck'))
def air(t,on,drip,paper=0.):
    a=aq; X=-2.7+5.4*((a[:,0]+t*.17)%1); jit=.05*np.sin(t*2+a[:,3]*30); Y=-.42+.84*a[:,1]+jit; Z=-.52+1.04*a[:,2]+jit*.7; v=(a[:,4]<on)&((X<2.7*on*2-2.7) if on<1 else True); P=np.stack([X,Y,Z],1); h=X<-.05+.15*np.sin(a[:,3]*20); HD.set(np.where((v&h)[:,None],P,-99)); CD.set(np.where((v&~h)[:,None],P,-99)); WDT.set(np.where((v&h&(a[:,3]<.55))[:,None],P+[.035,-.02,.02],-99)); d=dq; f=(d[:,0]+t*(.8+.3*d[:,1]))%1; st=-.36+.24*(d[:,2]*4).astype(int); DR.set(np.where((d[:,3]<drip)[:,None],np.stack([st,-.38+.76*d[:,1],-.52-.28*f*f-.0],1),-99)); WT.scale=(1,1,1+3*drip); WT.location=(0,0,-.825+.03*drip); WT.hide_render=drip<.05
    for i,o in enumerate(AR): s=min(1,on*1.2); hide([o],s<.05); b=.1*math.sin(t*4+i); x0=(-2.75 if i<2 else 1.95)+b; s>=.05 and aimz(o,(x0,-.1,(-.25,.25)[i%2]),(x0+1,-.1,(-.25,.25)[i%2]),s)
    hide(PAP+[CK]); hide([TW,TC,G])
def e6(t,x,u): k=smooth((t-210.2)/1.2); air(t,k,0); put(G,G.location,pp(t,211.35)); q=smooth(u); view(orbit((0,0,0),6.0-.5*q,-.55+.4*q,.18)+hand(t,2),V3((0,0,.05)),36)
ANIM['e6']=e6
def e7(t,x,u): air(t,1.,smooth((t-212.6)/.6)); q=smooth(u); view(orbit((.0,0,-.35),4.2-.9*q,-.25+.2*q,.10)+hand(t,1.5),V3((0,0,-.36)),38)
ANIM['e7']=e7
def e8(t,x,u):
    air(t,1.,.8); s=pp(t,217.6)*(1-0); 
    for i,o in enumerate(PAP): put(o,(3.05,0,-.45),s); 
    CK.location=(3.05,-.5,.05); w=pp(t,218.1); hide([CK],w<.03); CK.scale=(max(.01,w),)*3; put(TW,(-1.85,-.55,.92),pp(t,216.6)); put(TC,(1.85,-.55,.92),pp(t,219.3)); q=smooth(u); cu((-.5+1.0*q,-6.6,.8),(.35+.35*q,0,.05),34,t)
ANIM['e8']=e8
