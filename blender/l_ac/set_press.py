"""a printing plant, Brooklyn, 1902"""
WD9=JOBS[0][0]; 
if WD9 in('a10','e1','e2'): env('empty_warehouse_01_1k',.45,1.0,(.30,.24,.18),(.12,.10,.08))
else: env('studio_small_03_1k',.75,1.0,*BG)
EXPO=-.05; os.environ['TMB']='24'; sm('prs',(.035,.085,.075),.4,.2,coat=.4); sm('brs9',(.80,.55,.20),.3,.9); sm('rolr',(.045,.045,.05),.45,coat=.3); sm('rolb',(.62,.05,.03),.3,coat=.6); sm('rolu',(.03,.12,.50),.3,coat=.6); sm('rolk',(.02,.02,.022),.3,coat=.6); sm('rfl',(.24,.13,.065),.6,nor='brushed_n',ns=1.,nst=.4); sm('ired',(.78,.05,.03),.7); sm('iblu',(.02,.16,.60),.7); sm('iyel',(.92,.62,.05),.7); em('pwin',(.95,.96,1.),2.2); studio(1.1 if WD9[0]=='e' else 1.,(0,0,.9),1.)
RM=empty(); p=P_(); p.rbox('rfl',(0,0,-.05),(14,10,.1),0,1); p.rbox('brk1',(0,3.4,2.),(14,.2,4.2),0,1); [p.rbox('pwin',(x,3.28,2.3),(1.5,.04,1.9),0,1) for x in(-4.6,-1.6,1.4,4.4)]; [p.rbox('iron',(x+d,3.24,2.3),(.05,.05,1.95),0,1) for x in(-4.6,-1.6,1.4,4.4) for d in(-.75,-.25,.25,.75)]; [p.rbox('iron',(x,3.24,2.3+d),(1.5,.05,.05),0,1) for x in(-4.6,-1.6,1.4,4.4) for d in(-.95,-.32,.32,.95)]; [p.tube('iron',[(x,2.6,0),(x,2.6,4.)],.09,14) for x in(-5.4,5.4)]; ob(p.make('rm'),par=RM)
PS=empty(par=RM); p=P_(); [p.rbox('prs',(0,s*.78,.95),(2.6,.12,1.5),.06,3) for s in(-1,1)]; [p.rbox('prs',(x,s*.78,.16),(.36,.26,.34),.03,2) for x in(-1.1,1.1) for s in(-1,1)]; [p.lathe('brs9',[(0,.0),(.16,.0),(.16,.03),(.05,.05),(0,.05)],28,Matrix.Translation((x,-.84,z))@Matrix.Rotation(pi/2,4,'X')) for x,z in((-.8,1.),(0,1.),(.8,1.),(-.8,1.5),(0,1.5),(.8,1.5))]; p.rbox('wodm',(-2.15,0,.80),(1.35,1.4,.06),.01,1); p.rbox('wodm',(2.15,0,.72),(1.35,1.4,.06),.01,1); [p.tube('iron',[(sx*(2.15)+a,b,0),(sx*2.15+a,b,.76)],.03,8) for sx in(-1,1) for a in(-.55,.55) for b in(-.6,.6)]; ob(p.make('prs'),par=PS)
RL=[]
for x,z,rr_,mt in((-.8,1.0,.27,'rolr'),(0,1.0,.27,'rolr'),(.8,1.0,.27,'rolr'),(-.8,1.52,.22,'rolk'),(0,1.52,.22,'rolb'),(.8,1.52,.22,'rolu')): q=P_(); q.lathe(mt,[(0,-.70),(rr_,-.70),(rr_,.70),(0,.70)],44,Matrix.Rotation(pi/2,4,'X'),sharp=True); [q.rbox('spst',(rr_*.7*math.cos(a),-.705,rr_*.7*math.sin(a)),(.05,.02,.05),.01,1) for a in(0,2.1,4.2)]; RL.append((ob(q.make('rl'),(x,0,z),par=PS),(-1 if z<1.2 else 1)/rr_))
def plate(dx=0,mk=True,mt=None,k=0):
    """the picture: a sailboat, one ink at a time, on a sheet 1.0 x .75, lying in x y"""
    q=P_(); z=.0022+.0006*k
    F=lambda V,m:q.add([(a,b,z) for a,b in V],[tuple(range(len(V)))],m,False)
    if k==2: F([(-.02,-.08),(-.02,.28),(-.24,-.08)],'ired'); F([(-.26,-.12),(.26,-.12),(.17,-.21),(-.17,-.21)],'ired')
    if k==1: F([(-.44,-.32)]+[(-.44+.88*j/40,-.20+.018*math.sin(j*.95)) for j in range(41)]+[(.44,-.32)],'iblu'); F([(.02,-.08),(.02,.22),(.20,-.08)],'iblu')
    if k==0: F([(.30+.075*math.cos(a),.22+.075*math.sin(a)) for a in L_(0,2*pi,30)[:-1]],'iyel')
    if k==3:
        ln=lambda P,w=.0045:q.tube('ink',[(a,b,z) for a,b in P],w,6); ln([(-.02,-.08),(-.02,.28),(-.24,-.08),(-.02,-.08)]); ln([(.02,-.08),(.02,.22),(.20,-.08),(.02,-.08)]); ln([(-.26,-.12),(.26,-.12),(.17,-.21),(-.17,-.21),(-.26,-.12)]); ln([(0,-.12),(0,.31)],.006); ln([(.30+.075*math.cos(a),.22+.075*math.sin(a)) for a in L_(0,2*pi,30)]); ln([(-.44+.88*j/40,-.20+.018*math.sin(j*.95)) for j in range(41)]); ln([(-.47,-.35),(.47,-.35),(.47,.35),(-.47,.35),(-.47,-.35)])
    return ob(q.make('pl'))
def sheet(par=None,k9=(0,1,2,3)): e=empty(par=par); ob(P_().rbox('papr',(0,0,0),(1.0,.75,.003),0,1).make('sh'),par=e); L=[plate(k=k) for k in k9]; [setattr(o,'parent',e) for o in L]; return e,L
STK=empty((-2.2,0,.83),par=RM); q=P_(); rr=random.Random(2); [q.rbox('papr',(rr.uniform(-.008,.008),rr.uniform(-.008,.008),.004+.0085*k),(1.0,.75,.007),0,1,Matrix.Rotation(rr.uniform(-.008,.008),3,'Z')) for k in range(56)]; ob(q.make('stack'),par=STK); q=P_(); [q.rbox('papr',(2.15,0,.76+.0085*k),(1.0,.75,.007),0,1,Matrix.Rotation(rr.uniform(-.01,.01),3,'Z')) for k in range(20)]; ob(q.make('st2'),par=RM); SHS=[sheet(RM) for _ in range(3)]; M=Man('man1',1,True) if NEED&{'a10','e1','e2'} else None
TBL=empty(); SW,SL=sheet(TBL); WD=Dots('dwat',.014,170,2); wq=np.random.default_rng(5).uniform(-1,1,(170,4)); GA=[arrow_(.34,.028,'ahot') for _ in range(4)]; FIN=[sheet(TBL) for _ in range(1)]; HUM=text3('HUMID AIR','dwat',.13,.006,None,(0,0,0),(pi/2,0,0)); XX=cross(.34); TX=[text3(s,mt,.11,.005,None,(0,0,0),(pi/2,0,0)) for s,mt in(('RED','ired'),('BLUE','iblu'))]
def base(t,room=True,run=1.):
    hide([RM],not room); hide([TBL],room); hide(GA+[HUM,XX]+TX); WD.set(np.full((170,3),-99.)); hide([FIN[0][0]]); 
    if room:
        for o,k in RL: o.rotation_euler=(0,k*t*.62*run,0)
        for i,(e,L) in enumerate(SHS): f=(t*.21*run+i/3)%1; X=-2.1+4.3*f; e.location=(X,0,1.275 if -1.2<X<1.2 else (1.275-.45*smooth((-1.2-X)/.7) if X<0 else 1.275-.34*smooth((X-1.2)/.7))); e.scale=(1,1,1); [hide([o],X<g) for o,g in zip(L,(.35,.9,.15,-.75))]
    if M: M.show(room); room and M.act(t,(-2.35,1.12,0),.12,L=np.array([-2.05,.42,1.32+.04*math.sin(t*3)]),R=np.array([-2.55,.42,1.32+.04*math.sin(t*3+1)]),lean=.16,lk=(0,.25),seed=3)
def a10(t,x,u): base(t); q=smooth(u); cu((-3.9+.5*q,-2.6+.3*q,1.95),(-2.0,.05,1.12),33,t)
ANIM['a10']=a10
def e1(t,x,u): base(t); q=smooth(u); cu((-3.2+2.6*q,-5.4+.4*q,2.1),(-.3+.2*q,.2,1.15),30,t,3)
ANIM['e1']=e1
def e2(t,x,u): base(t); q=smooth(u); cu((-1.5+1.6*q,-1.9,2.75),(-.1+.5*q,0,1.25),33,t,2)
ANIM['e2']=e2
def flat(e): e.rotation_euler=(pi/2-.0,0,0); e.scale=(1.9,)*3
def e3(t,x,u):
    base(t,False); hide([SW],False); hide(SL); k=smooth((t-196.1)/.9); w=smooth((t-194.6)/.7); flat(SW); SW.scale=(1.9*(1+.13*k),1.9*(1+.13*k),1.9); SW.location=(0,0,0); a=wq; f=((a[:,3]*.5+.5)+t*.55)%1; WD.set(np.where((np.abs(a[:,2])<w)[:,None],np.stack([a[:,0]*1.5,-1.3*(1-f)-.02,a[:,1]*.95],1),-99)); put(HUM,(-.85,-.5,.98),pp(t,194.9))
    for o,(d,v) in zip(GA,(((1.02,0,0),(1,0,0)),((-1.02,0,0),(-1,0,0)),((0,0,.78),(0,0,1)),((0,0,-.78),(0,0,-1)))): s=pp(t,196.1); hide([o],s<.03); s>=.03 and aimz(o,V3(d)*(1+.13*k)+V3((0,-.05,0)),V3(d)*2,s)
    q=smooth(u); cu((.5-.5*q,-4.6+.2*q,.2),(0,0,.05),37,t)
ANIM['e3']=e3
def e4(t,x,u):
    base(t,False); hide([SW],False); flat(SW); hide(SL,False); r=1-smooth((t-197.75)/.35); b=1-smooth((t-199.55)/.35); hide([SL[2]],t<197.75); hide([SL[1]],t<199.55); SL[2].location=(.075,.035,.5*r); SL[1].location=(-.070,-.030,.5*b); hide([SL[0]]); put(TX[0],(-.62,-.08,.92),pp(t,197.95)); put(TX[1],(.62,-.08,.92),pp(t,199.75)); put(XX,(0,-.35,0),pp(t,201.35)); XX.scale=(max(.01,pp(t,201.35))*1.9,)*3; q=smooth(u); cu((-.4+.4*q,-4.3+.3*q,.15),(0,0,.05),37,t)
ANIM['e4']=e4
