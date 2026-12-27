"""the escape trunk, cut open: room for one or two, a hatch to the sea on top"""
env('studio_small_03_1k',.42,1.0,(.012,.105,.22),(.002,.012,.040)); EXPO=.05; area((1.4,-3.4,2.8),(0,.2,1.1),1.1,62,(1,.95,.88)); area((-2.0,-3.0,1.2),(0,.2,1.1),1.1,34,(.55,.75,1)); area((0,.2,5.2),(0,.2,2.4),2.2,70,(.30,.62,1.)); LP=point((0,.35,2.12),5,(1,.90,.74),.08)
sm('twal',(.40,.47,.49),.42,nor='plastic_n',ns=2,nst=.2,grime=.12,gs=1.); sm('thul',(.05,.058,.066),.6,nor='plastic_n',ns=1,nst=.3); sm('tcut',(.95,.42,.03),.45); sm('tflo',(.16,.17,.18),.6,grime=.2,gs=1); sm('tpip',(.50,.53,.55),.35,.5); sm('tred',(.62,.02,.012),.35,coat=.3); sm('tgrn',(.06,.30,.10),.4); em('tlmp',(1,.93,.80),6.); sm('watr',(.02,.26,.50),.04,alpha=.40,coat=1.,emit=(.01,.18,.45,.12))
s=Sol(['twal','thul','tcut']); s.add(P_().rbox('steel',(0,1.5,2.46),(7,3.2,.14),0,1),1); s.add(cyl_(0,0,-.02,2.44,.86,72),0); s.sub(cyl_(0,0,.03,2.389,.78,72),0); s.sub(cyl_(0,0,2.2,2.8,.36,56),0); s.cut((0,-2,1.),(9,4,9),2); s.done(None,.5)
p=P_(); p.rbox('tflo',(0,1.2,-.08),(7,2.4,.12),0,1); p.rbox('tcut',(0,-.002,-.08),(7,.004,.12),0,1)
for sx in(-1,1):
    p.rbox('twal',(sx*2.2,1.9,1.2),(2.6,.06,2.4),0,1)
    for i in range(3): p.tube('tpip',[(sx*.9,1.80,1.55+.24*i),(sx*3.4,1.80,1.55+.24*i)],.035+.012*(i%2),14)
    p.rbox('tpip',(sx*1.9,1.72,.75),(.8,.22,1.0),.03,3); [p.lathe('tlmp' if j%3==0 else 'tgrn',[(0,0),(.022,0),(.022,.012),(0,.014)],14,Matrix.Translation((sx*1.9-.26+.13*j,1.605,1.05))@Matrix.Rotation(pi/2,4,'X')) for j in range(5)]
p.tube('tpip',[(-.62,.42,.05),(-.62,.42,2.36)],.035,16); p.tube('tpip',resample([(.60,.45,.05),(.60,.45,1.30),(.52,.34,1.45)],[1]*3,16)[0],.05,18); p.lathe('tpip',[(0,.0),(.075,0),(.075,.14),(.05,.16),(.05,.0)],24,Matrix.Translation((.55,.38,1.42))@Matrix.Rotation(.9,4,'X')@Matrix.Rotation(-.6,4,'Y')); p.lathe('tlmp',[(0,.0),(.07,-.01),(.06,-.045),(0,-.06)],24,Matrix.Translation((.42,.42,2.385))); [p.tube('tpip',[(-.40,.66,.32+.30*i),(.0,.745,.32+.30*i)],.016,10) for i in range(7)]; ob(p.make('trunk'))
VW=empty((.60,.36,1.05)); p=P_(); p.tube('tred',[(.095*math.cos(a),0,.095*math.sin(a)) for a in np.linspace(0,2*pi,36)],.013,10,False); [p.tube('tred',[(0,0,0),(.09*math.cos(a),0,.09*math.sin(a))],.009,8) for a in(0,2.09,4.19)]; p.tube('spst',[(0,0,0),(0,.1,0)],.016,12); ob(p.make('wheel'),par=VW)
HT=empty((.44,.0,2.56)); p=P_(); p.lathe('thul',[(0,-.05),(.355,-.05),(.36,-.03),(.43,-.028),(.43,.02),(.36,.055),(0,.075)],64,Matrix.Translation((-.44,0,0))); p.lathe('spst',[(.355,-.049),(.355,-.058),(.30,-.064),(0,-.064)],64,Matrix.Translation((-.44,0,0))); p.rbox('spst',(-.02,0,-.0),(.12,.18,.06),.012,2); p.tube('tred',[(-.44+.14*math.cos(a),.14*math.sin(a),-.125) for a in np.linspace(0,2*pi,40)],.013,10,False); [p.tube('tred',[(-.44,0,-.125),(-.44+.14*math.cos(a),.14*math.sin(a),-.125)],.009,8) for a in(.5,2.6,4.7)]; p.tube('spst',[(-.44,0,-.125),(-.44,0,-.05)],.022,14); ob(p.make('hatch'),par=HT)
x=Sol(['watr']*3); x.add(cyl_(0,0,0,1,.779,64)); x.cut((0,-2+.0015,.5),(4,4,4),0); WT=x.done(None,.6); WT.location=(0,0,.03); JT=Streaks('spray',420,.0045); jq=np.random.default_rng(2).normal(0,1,(420,4)); BB=Dots('bub',.011,170,2); bq=np.random.default_rng(5).uniform(0,1,(170,4)); SN=Dots('bub',.006,240,1); nq=np.random.default_rng(9).uniform(0,1,(240,4))
DN=[arrow_(.62,.075) for _ in range(5)]; UP=[arrow_(.44,.062,'ablu') for _ in range(4)] if sm('ablu',(.1,.6,1.),.3,emit=(.10,.75,1,2.2)) else []
M=Pax('dad'); SU=Suit(M); G9=(0,.33,.03); CRT=ob(P_().rbox('tpip',(0,.36,.18),(.62,.42,.30),.02,3).rbox('tred',(0,.147,.18),(.30,.01,.05),.004,1).make('crate'))
def snow(t): q=nq; SN.set(np.stack([-2.4+4.8*q[:,0]+.10*np.sin(t+q[:,3]*9),.0+1.6*q[:,1],2.62+1.9*((q[:,2]-.03*t*(.5+q[:,3]))%1)],1))
def water(h): hide([WT],h<=.01); WT.scale=(1,1,max(.01,h))
def jet(t,k,h=0.):
    if k<=0: JT.off(); return
    q=jq; f=(np.arange(420)*.618+t*2.6)%1; T=.62*f; v=np.stack([-1.5+.14*q[:,0],-.75+.14*q[:,1],-1.15+.14*q[:,2]],1)*1.0; P=np.array([.50,.30,1.42])+v*T[:,None]+np.array([0,0,-3.2])*(T**2)[:,None]; ok=(P[:,2]>.04+h)&(np.arange(420)<420*k)&(P[:,1]>.01)&(np.hypot(P[:,0],P[:,1])<.77); JT.o.hide_render=False; JT.set(P,v+np.array([0,0,-6.4])*T[:,None],.035,ok)
def bubbles(t,h,k):
    q=bq; z=(q[:,2]+t*(.35+.3*q[:,3]))%1; r=.70*np.sqrt(q[:,0]); a=q[:,1]*pi; P=np.stack([r*np.cos(a),.02+r*np.sin(a),.04+z*max(0,h)],1); P[int(170*k):]=(0,0,-99); BB.set(P)
def arrows(t,dn,up):
    for i,a in enumerate(DN): s=max(0,min(1.12,dn if not callable(dn) else dn(i))); hide([a],s<.02); a.scale=(s,)*3; a.rotation_euler=(pi,0,0); a.location=((i-2)*.19,-.02+0*i,3.30+.035*math.sin(t*6+i))
    for i,a in enumerate(UP): s=max(0,min(1.12,up if not callable(up) else up(i))); hide([a],s<.02); a.scale=(s,)*3; a.location=((i-1.5)*.17,-.16,1.90+.02*math.sin(t*6+i))
def base(t,suit=False,h=0.,j=0.,hatch=0.,dn=0.,up=0.,bk=.5): SU.show(suit); water(h); jet(t,j,h); bubbles(t,h,bk if h>.02 else 0); HT.rotation_euler=(0,hatch,0); snow(t); arrows(t,dn,up); VW.rotation_euler=(0,0,0)
def stand_(t,L=None,R=None,up=0.,**k): hide([CRT],up<=0); act(M.a,t,(0,.33,.03+up),0.,L=L,R=R,feet=((.12,-.03),(-.12,.03)),seed=2,**k); SU.set()
def a3(t,x,u): base(t); k=smooth(x/.6); s=smooth((t-4.9)/.3); j=.010*math.sin(t*37)*s; stand_(t,L=np.array([.12,.10,1.80+.50*k+j]),R=np.array([-.12,.10,1.80+.50*k+j]),up=.305,lk=(0,-.55*k),lean=-.04,crouch=.02+.05*s,lp=(.8,-.4,-.2),rp=(-.8,-.4,-.2),mor={'worry':.6,'squint':.5*s},fist=.0); q=smooth(u); view(V3((-.55+.25*q,-4.7+.5*q,1.05))+hand(t,2),V3((0,.1,1.42)),36)
ANIM['a3']=a3
def a4(t,x,u): base(t); s=1.; j=.012*math.sin(t*39); stand_(t,L=np.array([.12,.10,2.315+j]),R=np.array([-.12,.10,2.315+j]),up=.305,lk=(0,-.55),lean=-.04,crouch=.07,lp=(.8,-.4,-.2),rp=(-.8,-.4,-.2),mor={'worry':.6,'squint':.9,'open':.2}); q=smooth(u); view(V3((.75-.2*q,-2.6+.2*q,1.55))+hand(t,2),V3((0,.15,2.02)),32)
ANIM['a4']=a4
def a5(t,x,u): base(t,dn=lambda i:bump(t,7.95+.09*i,11,8)); stand_(t,L=None,R=None,up=.305,lk=(0,-.45),lean=-.02,mor={'worry':.9}); q=smooth(u); view(V3((1.2-1.0*q,-5.9+.6*q,3.0-.2*q))+hand(t,3),V3((0,.1,2.42)),35)
ANIM['a5']=a5
def b1(t,x,u): base(t); k=smooth((t-13.2)/.8); stand_(t,lk=(.45*k,-.35*(1-k)+.05),lean=-.01,mor={'worry':1.,'open':.10}); q=smooth(u); view(V3((.35-.15*q,-2.75+.35*q,1.62))+hand(t,2),V3((0,.30,1.40)),38)
ANIM['b1']=b1
def b2(t,x,u): base(t,True); k=smooth((t-15.3)/1.0); z=.95+.58*k; w=1-smooth((t-16.5)/.5); L=np.array([.30,.06,.98])*(1-w)+np.array([.03,.03,z])*w; R=np.array([-.33,.10,.95])*(1-w)+np.array([-.12,.06,1.0])*w; stand_(t,L=L,R=R,lk=(0,.12*w),mor={'worry':.4}); q=smooth(u); view(orbit((0,.33,1.18),3.9-.5*q,-.45+.45*q,.05)+hand(t,2),V3((0,.33,1.10)),34)
ANIM['b2']=b2
def b3(t,x,u): base(t,True); stand_(t,L=None,R=None,lk=(.25*math.sin(t*2.2),-.10),mor={'worry':.6}); q=smooth(u); view(V3((-1.6+1.1*q,-6.9+.6*q,1.7))+hand(t,3),V3((0,.2,1.35)),35)
ANIM['b3']=b3
def b4(t,x,u): o=smooth((t-20.35)/.4); base(t,True,.02+.10*max(0,t-20.6),o); VW.rotation_euler=(0,-3.4*smooth((t-19.95)/.7),0); stand_(t,L=np.array([.52,.20,1.07]),R=None,lk=(.40,.10),mor={'worry':.6}); q=smooth(u); view(V3((-.35+.15*q,-3.4+.4*q,1.45))+hand(t,2),V3((.12,.25,1.10)),36)
ANIM['b4']=b4
def b5(t,x,u): h=.10+1.42*smooth((t-21.3)/3.6)**.9; base(t,True,h,1.); k=smooth((t-22.3)/1.2); stand_(t,L=np.array([.40,.06,.98+.42*k]),R=np.array([-.40,.06,.98+.42*k]),lk=(.1*math.sin(t*1.7),.10),mor={'worry':.8}); q=smooth(u); view(V3((.35-.35*q,-3.95+.5*q,1.42))+hand(t,2),V3((0,.2,1.14)),36)
ANIM['b5']=b5
def b6(t,x,u): h=1.52+.80*smooth((t-25.3)/1.2); base(t,True,h,0,dn=1.,up=lambda i:bump(t,26.25+.09*i,11,8),bk=.7); stand_(t,L=np.array([.36,.02,1.50]),R=np.array([-.36,.02,1.50]),lk=(0,-.40),mor={'worry':.3}); q=smooth(u); view(V3((-.9+.9*q,-5.7+.5*q,2.5))+hand(t,3),V3((0,.1,2.28)),35)
ANIM['b6']=b6
def b7(t,x,u): o=smooth((t-29.05)/.95); base(t,True,2.345,0,1.95*o,dn=1-smooth((t-28.55)/.35),up=1-smooth((t-28.55)/.35),bk=1.); stand_(t,L=np.array([.16,.10,2.05]),R=np.array([-.16,.10,2.05]),lk=(0,-.55),lp=(.8,-.4,-.2),rp=(-.8,-.4,-.2)); q=smooth(u); view(V3((-1.1+.5*q,-4.6+.2*q,2.75))+hand(t,3),V3((.05,.1,2.35)),34)
ANIM['b7']=b7
def b8(t,x,u): z=.5*7.5*x*x; base(t,True,2.345,0,1.95,bk=1.); rise(M,t,(0,.33-.33*smooth(x/.35),.03+z),0,1.,lk=(0,-.4)); SU.set(); q=smooth(u); view(V3((-.9,-6.2,2.5+.9*q))+hand(t,4),V3((0,.1,2.2+1.1*q)),32)
ANIM['b8']=b8
def e1(t,x,u): h=.75+.42*x/2.4; base(t,True,h,1.); stand_(t,L=np.array([.40,.06,1.25]),R=np.array([-.40,.06,1.25]),lk=(.12*math.sin(t*2),.06),mor={'worry':.8}); q=smooth(u); view(V3((-.45+.2*q,-2.9+.3*q,1.60))+hand(t,2),V3((0,.25,1.28)),36)
ANIM['e1']=e1
