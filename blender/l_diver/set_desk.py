"""bridge computers, the researchers' table, and home"""
HM=SET=='home'
env('empty_warehouse_01_1k' if not HM else 'st_fagans_interior_1k',.35 if not HM else .5,1.0,(.05,.06,.08),(.03,.035,.045)); EXPO=.1; sm('flr',(.10,.09,.085),.5,grime=.2,gs=.5); sm('wal',(.16,.19,.23) if not HM else(.50,.42,.33),.85); sm('tabl',(.36,.21,.10),.45,coat=.3); sm('papr',(.80,.80,.77),.8); sm('ink',(.02,.03,.06),.6); sm('monb',(.03,.032,.036),.4); em('scr',(.05,.35,.75),1.6); em('scr2',(.05,.75,.45),1.5); em('serr',(1,.05,.03),2.4); em('swt',(1,1,1),2.2); em('lampw',(1,.84,.6),8.); sm('curn',(.62,.52,.40),.9); em('nite',(.03,.07,.18),1.); sm('sofa',(.10,.20,.24),.9,nor='weave_n',ns=9,nst=.4); p=P_()
p.rbox('flr',(0,0,-.05),(12,10,.1),0,1); p.rbox('wal',(0,2.6,1.6),(12,.1,3.4),0,1); FC_=None
MODE=JOBS[0][0]
if HM:
    p.rbox('nite',(.9,2.54,1.65),(1.5,.02,1.5),0,1); [p.rbox('papr',(.9+dx,2.52,1.65),(.06,.06,1.6),.01,1) for dx in(-.78,0,.78)]; [p.rbox('papr',(.9,2.52,1.65+dz),(1.6,.06,.06),.01,1) for dz in(-.78,0,.78)]; [p.cushion('curn',(.9+s*1.05,2.44,1.45),(.42,.12,2.2),.05,None,.03,12) for s in(-1,1)]; p.cushion('sofa',(-.2,1.4,.34),(2.0,.85,.30),.10,None,.02,12); p.cushion('sofa',(-.2,1.80,.74),(2.0,.24,.70),.10,None,.03,12); [p.cushion('sofa',(-.2+s*1.05,1.42,.46),(.24,.85,.50),.09,None,.01,10) for s in(-1,1)]; p.tube('monb',[(-1.7,1.9,0),(-1.7,1.9,1.35)],.02,10); p.lathe('lampw',[(.10,.0),(.17,-.0),(.13,.26),(.09,.26)],30,Matrix.Translation((-1.7,1.9,1.32))); ob(p.make('room')); point((-1.7,1.7,1.45),46,(1,.76,.46),.12); area((-1.2,-2.4,2.2),(0,1.3,.9),1.2,60,(1,.88,.72)); area((2.2,-.5,1.8),(0,1.3,.9),1.,22,(.5,.7,1)); M=Pax('ais'); PH=ob(P_().rbox('monb',(0,0,0),(.075,.012,.15),.006,2).make('ph'))
    def k3(t,x,u): h=np.array([.13,.98,1.18]); M.sit(t,(-.1,1.30,.075),.10,L=None,R=np.array([-.27,.98,1.18]),lk=(-.15,.0),seed=3,mor={'smile':.7,'worry':.2},rp=(-1,.1,-.5),lean=-.12); hd=M.P if False else M.a.Pw[M.a.I['Head']]; PH.location=np.array(M.a.Pw[M.a.I['RightHand']])+np.array([.03,.02,.07]); PH.rotation_euler=(.2,.25,1.2); q=smooth(u); view(V3((.75-.2*q,-1.55+.2*q,1.25))+hand(t,2),V3((-.05,1.42,.98)),34)
    ANIM['k3']=k3
elif MODE=='g4':
    SCR=[]
    for i,x in enumerate((-1.45,-.48,.49,1.46)): p.rbox('monb',(x,1.55,1.32),(.90,.05,.56),.02,2); p.rbox('monb',(x,1.62,1.0),(.10,.08,.3),.01,1); SCR.append((ob(P_().rbox('scr' if i%2 else 'scr2',(x,1.522,1.32),(.84,.004,.50),0,1).make('s')),ob(P_().rbox('serr',(x,1.520,1.32),(.84,.004,.50),0,1).make('e')),text3('ERROR','swt',.15,.002,None,(x,1.515,1.32),(pi/2,0,0)),ob(P_().tube('swt',[(x-.36+.018*k,1.516,1.32+.12*math.sin(k*.35+i)*math.cos(k*.12)) for k in range(41)],.004,6).make('w'))))
    p.rbox('monb',(0,1.35,.86),(4.2,.85,.08),.02,2); p.rbox('monb',(0,1.5,.42),(4.2,.5,.84),.02,1); [p.rbox('spst',(-1.6+.1*k,1.05+.09*j,.91),(.07,.06,.02),.004,1) for k in range(33) for j in range(3)]; ob(p.make('room')); area((0,-1.6,2.5),(0,1.2,1),1.4,30,(.6,.75,1)); RL=area((0,.9,1.5),(0,-.5,1.2),1.6,0,(1,.08,.04)); M=Pax('mec')
    def g4(t,x,u):
        n=0
        for i,(s,e,tx,w) in enumerate(SCR): o=t>171.85+.18*i; b=(t*3.5+i*.2)%1<.62; hide([s,w],o); hide([e],not o or not b); hide([tx],not o); w.location=(0,0,0); n+=o
        RL.data.energy=14*n*(.6+.4*math.sin(t*22)); k=smooth((t-172.)/.4); act(M.a,t,(-.25,.25,0),pi-.1,L=np.array([-.62,.98,1.02]) if k<.5 else np.array([-.60,.55,1.35]),R=np.array([.05,.98,1.02]) if k<.5 else np.array([.12,.55,1.35]),lean=.12-.2*k,seed=3,lk=(.2*math.sin(t*6)*k,.0)); q=smooth(u); view(V3((1.5-.5*q,-1.9+.3*q,1.75))+hand(t,3+6*k),V3((-.1,1.3,1.18)),30)
    ANIM['g4']=g4
else:
    p.rbox('tabl',(0,.5,.74),(2.3,1.05,.05),.012,2); [p.rbox('tabl',(sx*1.05,.5+sy*.42,.36),(.07,.07,.72),.01,1) for sx in(-1,1) for sy in(-1,1)]; r=random.Random(3)
    for i in range(16): x,y=r.uniform(-.95,.95),r.uniform(.12,.88); a=r.uniform(-.5,.5); R_=Matrix.Rotation(a,3,'Z'); p.rbox('papr',(x,y,.767+.0012*i),(.21,.297,.001),0,1,R_); [p.rbox('ink',tuple(V3((x,y,.7682+.0012*i))+R_@V3((-.02*(k%3),.11-.025*k,0))),(.15-.04*(k%3),.006,.0004),0,1,R_) for k in range(9)]
    p.lathe('hyel',[(0,0),(.07,0),(.07,.34),(.045,.40),(.02,.42),(0,.42)],30,Matrix.Translation((.62,.62,.785))); p.rbox('monb',(-.55,.68,.90),(.42,.02,.27),.008,2,Matrix.Rotation(-.25,3,'X')); p.rbox('scr',(-.55,.667,.902),(.39,.004,.24),0,1,Matrix.Rotation(-.25,3,'X')); p.rbox('monb',(-.55,.53,.775),(.42,.28,.018),.006,1); p.rbox('papr',(0,2.53,1.85),(3.0,.03,1.15),.01,1)
    pts=[(-1.2+2.3*k/40,2.51,1.45+.75*(1-math.exp(-k/14))) for k in range(41)]; p.tube('ink',pts,.012,8); p.tube('ink',[(-1.25,2.51,2.3),(-1.25,2.51,1.4),(1.25,2.51,1.4)],.012,8); p.tube('sred',[(-1.2+2.3*k/40,2.505,1.45+.28*k/40) for k in range(41)],.012,8); ob(p.make('room')); area((-1.5,-2.2,2.5),(0,.7,1),1.3,75,(1,.92,.82)); area((1.9,-1.4,1.8),(0,.7,1),1.1,32,(.55,.75,1)); area((.3,2.2,2.7),(0,.6,1),1.,40,(1,.85,.65)); A9=Pax('old'); B9=Pax('aff')
    def two(t,nod=0.):
        s=math.sin(t*2.1); act(A9.a,t,(-.55,1.18,0),.18,L=np.array([-.25,.78,.83]),R=np.array([-.62+.03*s,.72+.03*math.cos(t*4),.83]),lean=.30,lk=(-.1,.18),seed=3); act(B9.a,t+1,(.42,1.22,0),-.22,L=np.array([.66,.80,.84]),R=np.array([.22,.80,.84]),lean=.22,lk=(.35*math.sin(t*.8),.10+nod*.08*math.sin(t*5)),seed=5,mor={'open':.2*abs(math.sin(t*6))*(math.sin(t*.9)>0),'smile':.3})
    def j2(t,x,u): two(t); q=smooth(u); view(V3((-1.2+.9*q,-2.3+.25*q,1.72))+hand(t,2),V3((-.02,.95,1.05)),32)
    ANIM['j2']=j2
    def j8(t,x,u): two(t,1.); q=smooth(u); view(V3((1.1-.6*q,-1.9+.1*q,1.62))+hand(t,2),V3((.02,1.0,1.10)),33)
    ANIM['j8']=j8
