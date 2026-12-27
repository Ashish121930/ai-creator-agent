"""workshop and police yard"""
env('empty_warehouse_01_1k',.55,1.0,(.10,.115,.145),(.05,.055,.07)); EXPO=.1; area((-1.6,-2.8,2.9),(0,0,1.1),1.3,105,(1,.93,.84)); area((2.2,-2.0,1.8),(0,0,1.1),1.2,50,(.55,.75,1)); area((.6,2.4,2.7),(0,0,1.2),1.1,70,(1,.82,.6))
sm('flr',(.13,.125,.12),.55,grime=.35,gs=.5); sm('wal',(.15,.17,.20),.85,grime=.25,gs=.4); sm('bnch',(.30,.17,.085),.55,grime=.3,gs=.8); sm('cpn',(.010,.016,.048),.8); p=P_(); p.rbox('flr',(0,0,-.05),(16,12,.1),0,1); p.rbox('wal',(0,3.4,2.),(16,.1,4.2),0,1); [p.rbox('bnch',(x,3.1,1.),(1.6,.5,.07),.01,2) for x in(-3.2,3.4)]; [p.rbox('bnch',(x+d,3.1,.5),(.08,.4,1.),.01,1) for x in(-3.2,3.4) for d in(-.7,.7)]; [p.rbox('swht',(-3.6+.45*i,3.32,1.9),(.32,.02,.42),.002,1) for i in range(3)]; [p.tube('kev',[(3.0+.35*i,2.95,1.13),(3.0+.35*i,3.3,1.13)],.085,24) for i in range(3)]; ob(p.make('room'))
M=Pax('pil'); VS=Vest(M,'vcar',.028); VX=mix_fade([p[0] for n,p in M.a.parts.items() if 'suit' in n][0].data.materials[0]) ; VX.default_value=1.
CP=[Pax('afm',(.012,.020,.060),'cp1'),Pax('ais',(.012,.020,.060),'cp1'),Pax('old',(.012,.020,.060),'cp1')]; CA=[cap_(P) for P in CP]; CV=[Vest(P,'vcar',.026) for P in CP]; FLS=area((0,-1.4,1.3),(0,.4,1.45),.3,0,(1,.80,.5))
def bdg(P):
    e=empty(); p=P_(); p.lathe('bras',[(0,.006),(.014,.005),(.021,.002),(.022,0),(0,0)],8,Matrix.Rotation(pi/2,4,'X')); ob(p.make('bd'),par=e); return e
BD=[bdg(P) for P in CP]
def cops(t,n=3,lk=None,X=(-.62,0,.62),y=.6,mor={},vest=False,arms=None):
    for i,(P,(H,put),V,b) in enumerate(zip(CP,CA,CV,BD)):
        v=i<n; hide(P.a.objs+[H,V.o,b],not v)
        if not v: continue
        loc=(X[i],y+.12*(i%2),0); act(P.a,t+i*1.7,loc,0.,L=None if not arms else np.array(loc)+[-.10,-.24,1.16],R=None if not arms else np.array(loc)+[.10,-.27,1.10],lk=(0,0) if lk is None else lk(i),seed=3+i,mor=mor,lp=(1,.1,-.4),rp=(-1,.1,-.4)); put(); hide([V.o],not vest); vest and V.fit(); a=P.a; R=a.R[a.I['Spine1']].astype(float); c=np.array(a.Pw[a.I['Spine1']])+R@np.array([.085*a.k,-.135*a.k-(.03 if vest else 0),.065]); b.matrix_world=Matrix.Translation(Vector(c))@Matrix(R.tolist()).to_4x4()
def noM(): hide(M.a.objs+[VS.o])
def b4(t,x,u): cops(t,0); hide(M.a.objs+[VS.o],False); k=smooth((t-18.35)/.6); VX.default_value=1-.86*k; act(M.a,t,(0,.2,0),0.,lk=(.12*math.sin(t),.05+.12*k),seed=2,mor={'smile':.3}); VS.o.modifiers['s'].thickness=.012; VS.o.modifiers['s'].offset=1; VS.fit(); hide([VS.o],k<.12); q=smooth(u); view(V3((.55-.45*q,-2.5+.45*q,1.42))+hand(t,2),V3((0,.2,1.24)),36)
ANIM['b4']=b4
def e1(t,x,u): noM(); FLS.data.energy=0; cops(t,3,lambda i:(.35*math.sin((t-39.3)*7)*math.exp(-1.0*(t-39.1))*(i!=1)+.0,.05),mor={'worry':.25,'squint':.35},arms=True); q=smooth(u); view(V3((-.7+.5*q,-3.5+.35*q,1.52))+hand(t,3),V3((0,.6,1.28)),33)
ANIM['e1']=e1
def e2(t,x,u): cops(t,0); hide(M.a.objs+[VS.o],False); VX.default_value=1; VS.o.modifiers['s'].thickness=.028; VS.o.modifiers['s'].offset=1; k=smooth(x/.9); z=.40*(1-k); g=smooth((x-.9)/.4); act(M.a,t,(0,.2,0),0.,L=np.array([.21-.02*g,.02,1.30+z*.9-.12*g]),R=np.array([-.21+.02*g,.02,1.30+z*.9-.12*g]),lk=(0,.22*k),seed=2,lp=(1,.2,-.2),rp=(-1,.2,-.2),mor={'squint':.3}); VS.fit(); VS.o.location=(0,-.05*(1-k),z); q=smooth(u); view(V3((-.45+.3*q,-2.6+.4*q,1.45))+hand(t,2),V3((0,.2,1.30)),35)
ANIM['e2']=e2
def e3(t,x,u): noM(); k=smooth((t-44.2)/.5); FLS.data.energy=0; cops(t,3,lambda i:(-.15*(i-1),.04),mor={'worry':k,'open':.45*k},arms=False); q=smooth(u); view(V3((.45-.35*q,-3.0+.75*q,1.55))+hand(t,3),V3((0,.6,1.42)),34)
ANIM['e3']=e3
def f1(t,x,u): noM(); FLS.data.energy=0; cops(t,3,lambda i:(.0,0),mor={'smile':.55},vest=True); q=smooth(u); view(V3((-.9+.9*q,-3.8+.3*q,1.30))+hand(t,3),V3((0,.6,1.18)),33)
ANIM['f1']=f1
