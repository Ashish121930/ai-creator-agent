"""the living chamber: a steel tube on the deck, cut open"""
env('studio_small_03_1k',.25,1.0,(.022,.040,.070),(.008,.013,.024)); EXPO=.1
sm('twal',(.46,.50,.49),.40,nor='plastic_n',ns=2,nst=.15,grime=.10,gs=1.); sm('tcut',(.95,.42,.03),.45); sm('tshl',(.62,.64,.62),.35,coat=.3,grime=.12,gs=.6); sm('tflo',(.13,.14,.15),.6,grime=.2,gs=1); sm('tpip',(.50,.53,.55),.35,.5); sm('matt',(.055,.105,.22),.85,nor='weave_n',ns=9,nst=.4); sm('pilw',(.62,.62,.60),.9); sm('blnk',(.42,.10,.06),.95,nor='weave_n',ns=7,nst=.6); sm('tabl',(.42,.27,.13),.45,coat=.3); em('tlmp',(1,.90,.74),7.); sm('holdw',(.055,.065,.075),.8,grime=.35,gs=.3); sm('holdf',(.05,.052,.055),.6,grime=.35,gs=.4); sm('wyel',(.90,.55,.02),.35,coat=.4); sm('sgn',(.92,.60,.02),.5); sm('glsp',(.55,.80,1.),.03,alpha=.18,coat=1.); em('warm',(1,.82,.55),1.6); sm('tray',(.55,.56,.58),.3,.8); sm('foodr',(.55,.16,.05),.6); sm('foodg',(.10,.30,.05),.6); sm('foodw',(.75,.70,.58),.7); sm('curt',(.30,.42,.40),.9); em('heat',(1,.22,.04),2.6)
Rr,Rt,HL=1.25,.075,3.3; FZ=-.76; RX=Matrix.Rotation(pi/2,4,'Y')
def cap_l(r,h): return [(0,-h-r*.55)]+[(r*math.sin(a),-h-r*.55*math.cos(a)) for a in L_(.12,pi/2,14)]+[(r*math.sin(a),h-r*.55*math.cos(a)) for a in L_(pi/2,pi-.12,14)]+[(0,h+r*.55)]
s=Sol(['tshl','twal','tcut']); s.add(P_().lathe('steel',cap_l(Rr+Rt,HL),88,RX)); s.sub(P_().lathe('steel',cap_l(Rr,HL),88,RX)); s.sub(P_().lathe('steel',[(0,-5.2),(.40,-5.2),(.40,-3.),(0,-3.)],56,RX)); s.sub(P_().lathe('steel',[(0,0),(.20,0),(.20,2.),(0,2.)],40,Matrix.Translation((1.15,.6,.18))@Matrix.Rotation(-pi/2,4,'X'))); SHELL_FULL=None; s.cut((0,-3,0),(12,6,6),2); s.done(None,.5)
p=P_(); p.rbox('tflo',(0,.62,FZ-.03),(7.2,1.24,.05),0,1); p.rbox('tcut',(0,.001,FZ-.03),(7.2,.004,.05),0,1); [p.rbox('blk',(-3.4+.2*i,.62,FZ-.003),(.02,1.2,.004),0,1) for i in range(35)]
[p.lathe('tcut' if False else 'tshl',[(Rr+Rt,-.05),(Rr+Rt+.07,-.05),(Rr+Rt+.07,.05),(Rr+Rt,.05)],72,Matrix.Translation((x,0,0))@RX) for x in()]
[p.rbox('holdf',(x,.7,-1.62),(.34,1.8,.75),.03,2) for x in(-2.4,2.4)]
for i,(y,z) in enumerate(((.99,.72),(1.06,.60),(1.10,.48))): p.tube('tpip',[(-3.1,y,z),(3.1,y,z)],.022+.006*(i%2),12)
for x in(-2.2,0.,2.0): p.lathe('tlmp',[(0,-.02),(.10,-.015),(.10,0)],28,Matrix.Translation((x,.45,1.135))); p.lathe('tpip',[(.10,-.02),(.13,-.02),(.13,.03)],28,Matrix.Translation((x,.45,1.13)))
# bunks
for z in(-.33,.80):
    for x0 in(-2.25,):
        p.rbox('tpip',(x0,.68,z-.06),(2.0,.78,.04),.01,1); p.cushion('matt',(x0,.68,z+.02),(1.94,.74,.13),.05,None,.01,10); p.cushion('pilw',(x0-.76,.68,z+.12),(.34,.50,.12),.05,None,.03,8); p.cushion('blnk',(x0+.42,.68,z+.09),(1.02,.76,.07),.03,None,.012,12); p.tube('tpip',[(x0-.98,.29,z+.02),(x0-.98,.29,z+.18),(x0-.35,.29,z+.18)],.013,8)
[p.tube('tpip',[(x,.28,FZ),(x,.28,.98)],.02,10) for x in(-3.25,-1.24)]
# table, bench
p.rbox('tabl',(.12,.72,-.02),(.95,.66,.04),.02,2); p.tube('tpip',[(.12,.80,FZ),(.12,.80,-.04)],.035,14); [p.cushion('matt',(.12+q*.78,.72,-.30),(.42,.70,.12),.04,None,.01,8) for q in(-1,1)]; [p.rbox('tpip',(.12+q*.78,.78,-.56),(.36,.5,.40),.02,1) for q in(-1,1)]; [p.lathe('pilw',[(0,0),(.034,0),(.038,.085),(.034,.085),(.030,.01),(0,.01)],20,Matrix.Translation((x,y,0))) for x,y in((-.12,.52),(.38,.80))]; [p.rbox('sred' if k%2 else 'pilw',(.12+.02*k,.60+.03*k,.004+.0015*k),(.063,.09,.0012),.0005,1,Matrix.Rotation(.6*k,3,'Z')) for k in range(5)]
# partition with a round doorway, shower beyond
q=[(.62+.36*math.cos(a),.04+.56*math.sin(a)) for a in L_(0,2*pi,48,endpoint=False)]; o_=[(max(0,min(1.24,.62+.98*math.cos(a))),1.24*math.sin(a)*1.) for a in L_(0,2*pi,48,endpoint=False)]
V=[(x,y,z) for x in(1.92,1.98) for y,z in o_]+[(x,y,z) for x in(1.92,1.98) for y,z in q]; n=48; p.add(V,[(k,(k+1)%n,2*n+(k+1)%n,2*n+k) for k in range(n)]+[(n+k,3*n+k,3*n+(k+1)%n,n+(k+1)%n) for k in range(n)]+[(2*n+k,2*n+(k+1)%n,3*n+(k+1)%n,3*n+k) for k in range(n)],'twal',False); p.tube('wyel',[(1.95,y,z) for y,z in q+q[:1]],.030,10,False)
p.tube('spst',[(2.75,.98,-.4),(2.75,.98,.86),(2.75,.62,.90)],.02,12); p.lathe('spst',[(0,.03),(.03,.02),(.085,-.01),(.085,-.02),(0,-.02)],26,Matrix.Translation((2.75,.60,.88))); p.rbox('pilw',(2.75,.62,FZ+.02),(.9,.9,.05),.02,2); [p.cushion('pilw',(3.35,.60,-.42+.0*i),(.42,.40,.40),.10,None,.02,8) for i in(0,)]; p.lathe('pilw',[(.16,0),(.20,.02),(.20,.05),(.15,.05)],28,Matrix.Translation((3.30,.60,-.22)))
# small airlock through the back wall
p.lathe('wyel',[(.20,0),(.26,0),(.26,.05),(.20,.05)],40,Matrix.Translation((1.15,1.12,.18))@Matrix.Rotation(-pi/2,4,'X')); ob(p.make('inside')); LKD=empty((1.38,1.08,.18)); p=P_(); p.lathe('tshl',[(0,-.03),(.22,-.03),(.235,-.01),(.235,.02),(0,.03)],40,Matrix.Translation((-.23,0,0))@Matrix.Rotation(-pi/2,4,'X')); p.tube('wyel',[(-.33,-.05,0),(-.13,-.05,0)],.014,10); ob(p.make('lkd'),par=LKD)
TR=empty(); p=P_(); p.rbox('tray',(0,0,0),(.30,.24,.012),.006,2); p.lathe('pilw',[(0,.008),(.07,.008),(.09,.022),(.088,.024),(0,.014)],30,Matrix.Translation((-.05,0,0))); p.cushion('foodr',(-.07,.01,.030),(.07,.055,.03),.012,None,.01,6); p.cushion('foodw',(-.02,.03,.028),(.05,.045,.03),.015,None,.01,6); p.cushion('foodg',(-.03,-.035,.026),(.06,.035,.02),.01,None,.01,6); p.lathe('sred',[(0,.006),(.024,.006),(.026,.09),(0,.09)],20,Matrix.Translation((.10,.05,0))); ob(p.make('tray'),par=TR)
# the end door, seen from the passage outside
DX=-HL-Rr*.55-.02; DR=empty((DX,.42,0)); p=P_(); p.lathe('tshl',[(0,-.10),(.20,-.095),(.40,-.05),(.46,-.03),(.46,.03),(0,.03)],64,Matrix.Translation((0,-.42,0))@RX); p.lathe('tcut' if False else 'wyel',[(.465,-.025),(.49,-.025),(.49,.02),(.465,.02)],64,Matrix.Translation((0,-.42,0))@RX); ob(p.make('door'),par=DR); WH9=empty((-.17,-.42,0),par=DR); p=P_(); p.tube('sred',[(0,.21*math.cos(a),.21*math.sin(a)) for a in L_(0,2*pi,48)],.020,12,False); [p.tube('sred',[(0,0,0),(0,.21*math.cos(a),.21*math.sin(a))],.014,10) for a in L_(0,2*pi,6)[:5]]; p.lathe('spst',[(0,-.04),(.045,-.04),(.05,0),(.04,.10),(0,.10)],24,RX); ob(p.make('wheel'),par=WH9)
FD=[]; p=P_(); p.lathe('tshl',[(.46,.0),(.56,-.02),(.62,.05),(.62,.12)],64,Matrix.Translation((DX+.04,0,0))@RX)
for y in(-.86,.86): p.lathe('wyel',[(.13,-.03),(.18,-.03),(.18,.04),(.13,.04)],40,Matrix.Translation((DX+.21,y*.0+y,.50*0+.30))@RX); p.lathe('warm',[(0,.01),(.13,.01)],30,Matrix.Translation((DX+.21,y,.30))@RX)
FR=[(Rr+Rt)*1.0]; fc=P_(); fc.lathe('tshl',[(.55,DX+.13)]+[((Rr+Rt)*math.sin(a),-HL-(Rr+Rt)*.55*math.cos(a)) for a in L_(.52,pi/2,12)]+[(Rr+Rt,-2.)],88,RX); ENDC=[ob(fc.make('endcap')),ob(p.make('endfit'))]; p=P_(); p.rbox('sgn',(DX-.02,0,.80),(.02,.86,.22),.01,1); SG=[ob(p.make('sign')),text3('DO NOT OPEN','blk',.105,.001,None,(DX-.034,0,.80),(pi/2,0,-pi/2))]; ENDC+=SG
p=P_(); p.rbox('holdf',(0,0,-2.03),(26,16,.1),0,1); p.rbox('holdw',(0,5.,1.5),(26,.1,8),0,1); p.rbox('holdw',(9,0,1.5),(.1,16,8),0,1); p.rbox('holdw',(0,0,4.2),(26,16,.1),0,1); [p.tube('tpip',[(-12,4.6,2.0+.4*i),(9,4.6,2.0+.4*i)],.10,16) for i in range(3)]; [p.rbox('holdw',(x,4.7,1.),(.35,.5,6.5),.03,1) for x in range(-10,9,3)]; [p.lathe('hyel' if i%2 else 'spst',[(0,-1.),(.2,-.98),(.24,-.9),(.24,.6),(.12,.85),(.05,.9),(0,.95)],24,Matrix.Translation((4.9+.55*(i%4),3.4+.55*(i//4),-1.0))) for i in range(8)]; [p.lathe('hyel' if i%2 else 'spst',[(0,-1.),(.2,-.98),(.24,-.9),(.24,.6),(.12,.85),(.05,.9),(0,.95)],24,Matrix.Translation((-8.2-.55*(i%3),2.6+.55*(i//3),-1.0))) for i in range(6)]
for x in(-7,-1,5): p.lathe('tlmp',[(0,-.02),(.22,-.01),(.22,0)],20,Matrix.Translation((x,1.6,4.12)))
ob(p.make('hold')); area((-.5,-4.,2.6),(0,.5,0),2.4,130,(1,.94,.86)); area((-4.5,-4,.5),(-1,.5,0),2.,45,(.6,.78,1)); area((4.5,-3,1.5),(1,.5,0),2.,40,(1,.85,.68)); [point((x,.40,.98),9,(1,.88,.70),.07) for x in(-2.2,0.,2.0)]; area((-7.5,-1.8,2.2),(DX,0,0),1.2,60,(1,.92,.82)); area((-6.8,2.4,.8),(DX,0,0),1.,30,(.5,.72,1)); area((0,2.6,4.),(0,1.2,0),4.,120,(.55,.75,1))
NM=['pil','teen','afm','asm','mec','old','dad','man1']; PP={}
def P9(k):
    if k not in PP: PP[k]=Pax(NM[k]) if k!=7 else Pax('dad',(.30,.31,.33),'gry')
    return PP[k]
need=set().union(*[dict(a1=[0],a2=[0],b1=[0],b2=[0],b3=[0,1],d2=[0,1,2,3],d3=[1],d4=[0,2],d5=[3],d6=[0,1,2,3,4,5],d7=[2],d8=[0,2,3],d10=[0,2,3],e2=[0,1],e3=[0,3],k2=[0],k4=[0],k6=[0],l1=[0,1,2]).get(j[0],[]) for j in JOBS]); [P9(k) for k in need]; BK9=ob(P_().rbox('sred',(-.09,0,0),(.17,.012,.23),.004,1,Matrix.Rotation(.45,3,'Z')).rbox('pilw',(.0,0,0),(.0,.0,.0),0,1).rbox('sred',(.075,0,0),(.17,.012,.23),.004,1,Matrix.Rotation(-.45,3,'Z')).make('book')); GD=Dots('bub',.011,900,2); gq=np.random.default_rng(3).uniform(0,1,(900,4)); HAND=None
def base(t,ppl=(),door=0.,end=False,lock=0.,tray=None,gas=0.,book=False):
    for k,P in PP.items(): hide(P.a.objs,k not in ppl)
    DR.rotation_euler=(0,0,-1.5*door); WH9.rotation_euler=(0,0,0); hide(ENDC,not end); LKD.rotation_euler=(0,0,1.9*lock); hide([TR],tray is None); hide([BK9],not book)
    if tray is not None: TR.location=tray
    q=gq; r=1.12*np.sqrt(q[:,2]); a=pi*q[:,1]; P=np.stack([-3.2+6.4*((q[:,0]+.012*t*(q[:,3]-.5))%1)+.03*np.sin(t*2+q[:,3]*9),.02+r*np.sin(a),np.maximum(FZ+.05,r*np.cos(a))+.02*np.sin(t*2.6+q[:,0]*30)],1); P[int(900*gas):]=(0,0,-99); GD.set(P)
sit=lambda k,t,x,y,z,rz,**a:PP[k].sit(t,(x,y,z-.468),rz,seat=.468,**a)
def cu(a,b,lens,t,amp=2.,fs=None): view(V3(a)+hand(t,amp),V3(b),lens,fs)
BED=-.24; TBL=-.24
def onbed(k,t,x=-1.75,**a): sit(k,t,x,.42,BED,0.,**a)
def a1(t,x,u): base(t,(0,),0,True); onbed(0,t); w=.35*smooth((t-1.35)/.35)-.10*smooth((t-1.75)/.3); WH9.rotation_euler=(w,0,0); q=smooth(u); cu((DX-2.5+.55*q,-.75+.35*q,.28),(DX,0,.10),33,t)
ANIM['a1']=a1
def a2(t,x,u): base(t,(0,)); onbed(0,t,lk=(-.5+.0*x,.05),mor={'worry':.5}); q=smooth(u); cu((-1.25-.15*q,-2.35+.25*q,.42),(-1.72,.4,.14),36,t)
ANIM['a2']=a2
def b1(t,x,u): base(t,(0,),book=True); s=smooth((t-16.6)/.4); onbed(0,t,L=np.array([-1.58,-.02,.10]),R=np.array([-1.90,-.02,.10]),lk=(0,.32-.42*s),mor={'smile':.25*s}); BK9.location=(-1.74,-.05,.16); BK9.rotation_euler=(-.55,0,0); q=smooth(u); cu((-2.6+.5*q,-2.1+.1*q,.36),(-1.72,.35,.12),38,t)
ANIM['b1']=b1
def b2(t,x,u): base(t,(0,)); onbed(0,t,lk=(.25*math.sin(t*.8),.05)); q=smooth(u); cu((-.6+.6*q,-3.6-2.2*q,.55+.35*q),(-1.2+1.2*q,.4,.05),33,t)
ANIM['b2']=b2
def b3(t,x,u): base(t,(0,1),gas=smooth((t-22.9)/1.1)); onbed(0,t,lk=(.2*math.sin(t),-.05)); sit(1,t,.90,.50,TBL,.5,lk=(-.2,.1)); q=smooth(u); cu((.4-.4*q,-6.2+.5*q,.75),(0,.4,.02),33,t)
ANIM['b3']=b3
def crew(t,ks):
    if 0 in ks: onbed(0,t,-1.85,lk=(.2*math.sin(t*.7),.0),mor={'smile':.3})
    if 1 in ks: onbed(1,t+3,-2.75,lk=(.5+.1*math.sin(t),0),mor={'smile':.3})
    if 2 in ks: sit(2,t,.90,.46,TBL,-.95,lk=(.0,.15),L=np.array([.52,.40,.05]),R=np.array([.55,.62,.05]),mor={'smile':.4})
    if 3 in ks: sit(3,t+1,-.66,.46,TBL,.95,lk=(0,.10),L=np.array([-.30,.62,.05]),R=np.array([-.28,.42,.05]),mor={'smile':.5})
    if 4 in ks: act(PP[4].a,t,(1.50,.52,FZ),-.4,lk=(-.5,.05),seed=5)
    if 5 in ks: act(PP[5].a,t+2,(2.65,.45,FZ),-.3,lk=(-.3,.05),seed=6)
def d2(t,x,u): base(t,(0,1,2,3)); crew(t,(0,1,2,3)); q=smooth(u); cu((-1.6+1.6*q,-6.8+.5*q,1.0-.2*q),(-.2+.2*q,.4,.0),33,t)
ANIM['d2']=d2
def d3(t,x,u): base(t,(1,)); onbed(1,t,-2.6,lk=(.3,.1)); cu((-1.7-.15*u,-2.4,.45),(-2.2,.6,.08),33,t)
ANIM['d3']=d3
def d4(t,x,u): base(t,(0,2)); sit(2,t,.90,.46,TBL,-.95,lk=(0,.2),L=np.array([.40,.45,.05]),R=np.array([.50,.66,.05])); sit(0,t+1,-.66,.46,TBL,.95,lk=(0,.15),L=np.array([-.25,.62,.05]),R=np.array([-.20,.42,.05])); cu((.35-.15*u,-2.1,.52),(.12,.6,.10),34,t)
ANIM['d4']=d4
SHW=Streaks('bub',160,.0022); hq=np.random.default_rng(5).uniform(-1,1,(160,3))
def shower(t,on):
    if not on: SHW.off(); return
    f=((np.arange(160)*.618)+t*2.2)%1; P=np.stack([2.75+hq[:,0]*(.05+.13*f),.60+hq[:,1]*(.05+.13*f),.86-1.55*f],1); SHW.o.hide_render=False; SHW.set(P,np.stack([hq[:,0]*.2,hq[:,1]*.2,-3+0*f],1),.025)
def d5(t,x,u): base(t,()); shower(t,True); cu((2.35+.2*u,-1.75,.42),(2.78,.6,.18),30,t)
ANIM['d5']=d5
def d6(t,x,u): base(t,(0,1,2,3,4,5)); crew(t,(0,1,2,3,4,5)); q=smooth(u); cu((1.4-1.6*q,-6.6,1.0),(.2-.2*q,.4,-.02),33,t)
ANIM['d6']=d6
def d7(t,x,u): k=smooth((t-95.55)/.4); s=smooth((t-95.9)/.9); y=1.45-.62*s; base(t,(2,),lock=k,tray=(1.15,y,.02+.0)); act(PP[2].a,t,(1.15,.18,FZ),pi,L=np.array([1.00,y-.16,.0]) if s>.05 else np.array([1.02,.62,.0]),R=np.array([1.30,y-.16,.0]) if s>.05 else np.array([1.28,.62,.0]),lean=.06,lk=(0,.30),seed=3,lp=(.8,.5,-.6),rp=(-.8,.5,-.6)); q=smooth(u); cu((1.95-.15*q,-1.35+.1*q,.62),(1.16,.75,.08),30,t)
ANIM['d7']=d7
def talk(t,f=7.): return .18+.22*abs(math.sin(t*f))*(.6+.4*math.sin(t*2.3))
def d8(t,x,u): base(t,(0,2,3)); crew(t,()); onbed(0,t,-1.75,lk=(.55,-.02),mor={'smile':.8}); sit(2,t,.90,.46,TBL,-.75,lk=(.1,.0),L=np.array([.55,.30,.12+.06*math.sin(t*6)]),R=np.array([.60,.62,.05]),mor={'open':talk(t),'smile':.4}); sit(3,t+1,-.66,.46,TBL,.95,lk=(.05,-.02),mor={'smile':.9,'open':.25*abs(math.sin(t*5))*(t>99.5)}); q=smooth(u); cu((-.5+.55*q,-2.75+.35*q,.52),(.12,.45,.16),32,t)
ANIM['d8']=d8
def d10(t,x,u): base(t,(0,2,3)); h=.02*math.sin(t*17); onbed(0,t,-1.75,lk=(.5,0)); sit(2,t,.90,.46,TBL,-.75,lk=(.1,-.15+h),lean=-.16+h,mor={'open':.5+.2*math.sin(t*15),'smile':1.}); sit(3,t+1,-.66,.46,TBL,.75,lk=(.05,-.12-h),lean=-.10-h,mor={'smile':1.,'open':.45+.25*math.sin(t*13)}); q=smooth(u); cu((.6-.4*q,-2.35+.2*q,.50),(.12,.45,.16),33,t)
ANIM['d10']=d10
HTR=ob(P_().rbox('dblk',(-1.0,1.05,-.30),(.60,.10,.42),.02,2).rbox('heat',(-1.0,.995,-.30),(.50,.012,.05),.004,1).rbox('heat',(-1.0,.995,-.20),(.50,.012,.05),.004,1).rbox('heat',(-1.0,.995,-.40),(.50,.012,.05),.004,1).make('heater')); LH=point((-1.0,.8,-.3),0,(1,.35,.08),.15); TX=text3('88°F','heat',.15,.003,None,(-1.16,1.02,.42),(pi/2,0,0))
def e2(t,x,u): base(t,(0,1)); LH.data.energy=16; onbed(0,t,-1.75,lk=(.15*math.sin(t),.05),mor={'smile':.2}); sit(1,t,-.66,.46,TBL,.5,lk=(-.2,.05)); q=smooth(u); cu((-.6-.25*q,-2.7+.4*q,.45),(-1.10,.6,.04),34,t)
ANIM['e2']=e2
def e3(t,x,u): base(t,(0,3)); s=min(1,x/2.6); w=t*1.9; act(PP[0].a,t,(-.9+2.05*s,.32,FZ),pi/2,lean=.05,feet=((.10,.27*math.sin(w*pi)*(s<1)),(-.10,-.27*math.sin(w*pi)*(s<1))),lift=(.07*max(0,-math.cos(w*pi)),.07*max(0,math.cos(w*pi))),seed=2); act(PP[3].a,t,(2.75,.45,FZ),-pi/2+.2,lk=(0,0),seed=4); q=smooth(u); cu((.4+.6*q,-4.0+.3*q,.6),(.7+.5*q,.4,.02),34,t)
ANIM['e3']=e3
def k2(t,x,u): base(t,(0,)); onbed(0,t,lk=(-.1,-.05),mor={'smile':.7}); cu((-1.45,-1.75+.1*u,.36),(-1.74,.4,.20),36,t)
ANIM['k2']=k2
def k4(t,x,u): base(t,(0,),0,True); onbed(0,t); q=smooth(u); w=.25*math.sin(x*3.2)*math.exp(-x*.8); WH9.rotation_euler=(w,0,0); cu((DX-2.9+.8*q,.85-.6*q,.30),(DX,0,.10),33,t)
ANIM['k4']=k4
def k6(t,x,u): base(t,(0,),gas=.75*(1-.82*smooth(x/7.5))); onbed(0,t,lk=(.35*math.sin(t*.5),.10),mor={'worry':.15}); q=smooth(u); cu((-1.2+.7*q,-2.6-3.4*q,.42+.4*q),(-1.7+1.5*q,.4,.14-.12*q),34,t)
ANIM['k6']=k6
def l1(t,x,u): base(t,(0,1,2)); crew(t,(1,2)); onbed(0,t,-1.75); q=smooth(u); cu((.0,-6.9-.6*q,1.1),(0,.4,.0),34,t)
ANIM['l1']=l1
for k_,f_ in list(ANIM.items()): ANIM[k_]=(lambda f_,k_:(lambda t,x,u:(shower(t,False) if k_!='d5' else None,setattr(LH.data,'energy',0),hide([TX],k_!='e2'),f_(t,x,u))))(f_,k_)
