area((-.6,2.6,1.5),(0,0,.1),1.4,95,(1,.96,.9)); env('studio_small_03_1k',.75,1.0,(.030,.110,.34),(.006,.018,.075))
area((1.6,-2.4,2.2),(0,0,.1),1.2,95,(1,.95,.88)); area((-2.2,-1.,.6),(0,0,.1),1.2,60,(.5,.72,1)); area((.5,2.2,1.2),(0,0,.1),1.2,75,(1,.75,.5)); area((0,-1.6,-.6),(0,0,.1),1.2,28,(.7,.85,1))
p=P_(); X0,X1=-6.,26.
p.rbox('spine',((X0+X1)/2,0,-.42),(X1-X0,.34,.34),.03,3)
for i in range(int((X1-X0)/1.2)):
    x=X0+.6+i*1.2; p.rbox('rail',(x,0,-.135),(.10,.50,.05),.010,2)
p.rbox('frame',((X0+X1)/2,-.11,-.082),(X1-X0,.14,.012),.002,1); [p.rbox('frame',((X0+X1)/2,-.11+s*.070,-.055),(X1-X0,.010,.065),.002,1) for s in(-1,1)]; p.rbox('frame',((X0+X1)/2,.11,-.085),(X1-X0,.18,.055),.004,2); ob(p.make('track')); RS={}
for s in(-1,1):
    p=P_(); p.tube('rail',[(X0,s*.62,.075),(X1,s*.62,.075)],.070,28); p.rbox('worn',((X0+X1)/2,s*.62,.1445),(X1-X0,.045,.004),.001,1)
    for i in range(int((X1-X0)/1.2)): x=X0+.6+i*1.2; p.tube('rail',[(x,s*.62,.05),(x,s*.16,-.30)],.035,14); p.rbox('rail',(x,s*.42,-.135),(.10,.36,.05),.010,2)
    RS[s]=ob(p.make('rail'))
ob(rack_mesh(-20,86))
LM=link_mesh(); LN=[ob(LM) for _ in range(46)]
LGT=[o for o in S.objects if o.type=='LIGHT']; LG0=[o.location.copy() for o in LGT]
CA=empty(); ob(chassis(()),par=CA); WS={s:ob(chassis((s,),False),par=CA) for s in(-1,1)}; PW=bev(ob(pawl_mesh(),(0,.11,.30),par=CA)); DG=ob(dog_mesh(),(.30,-.11,.115),par=CA); ob(P_().rbox('frame',(.30,-.11,.24),(.07,.03,.26),.008,2).make('hang'),par=CA)
p=P_(); p.cushion('shellr',(.25,0,.74),(2.25,1.10,.56),.20,None,.05,20); ob(p.make('body'),par=CA)
RG=P_(); a=np.linspace(0,2*pi,49); HLT=[ob(P_().rbox('hot',(0,0,0),(.012,.062,TH+.012),.003,2).make('h')) for _ in range(14)]
SPK=Streaks('sprk',120,.0016); sq=np.random.default_rng(3).uniform(0,1,(120,4)); BL=[ob(LM) for _ in range(9)]
def cam_(c,r,az,el,lens,t=0,fs=None,a=1.,roll=0.):
    n=1 if math.cos(az)<0 else -1; [hide([RS[s],WS[s]],s==n) for s in(-1,1)]; view(orbit(c,r,az,el)+hand(t,.12*a*r),c,lens,fs,r,roll)
RO=.44     # the hill's slope, by rolling the camera
def chain(t,off,run=True,gap=None):
    x0=CA.location.x; 
    for i,o in enumerate(LN):
        k=math.floor((x0-2.2-off)/(2*CP))+i; x=off+k*2*CP; o.location=(x,-.11,-.030); o.rotation_euler=(0,0,0); hide([o],gap is not None and not(gap(x)))
def base(x,t,chain_off=None,pz=None,gap=None,body=True):
    [setattr(o,'location',q+V3((x,0,0))) for o,q in zip(LGT,LG0)]; CA.location=(x,0,0); z=tipz(x) if pz is None else pz; PW.rotation_euler=(0,-pawl_ang(z),0); chain(t,x if chain_off is None else chain_off,gap=gap); hide(HLT+BL); SPK.off(); DG.rotation_euler=(0,0,0)
def HK(x): return V3((x-PL*.95,.11,.085))
def a3(t,x,u): X=float(XT(t)); base(X,t); cam_(V3((X+.12,-.11,.02)),1.55-.15*smooth(u),.12+.28*u,.30,50,t,None,1.,RO)
ANIM['a3']=a3
def a4(t,x,u): X=float(XT(t)); base(X,t); cam_(HK(X)+V3((.05,0,.02)),1.05-.22*smooth(u),pi-.30+.25*u,.16,50,t,None,1.,-RO)
ANIM['a4']=a4
def b1(t,x,u): X=float(XT(t)); base(X,t); cam_(V3((X+.12,-.11,.05)),1.15-.15*u,-.20+.25*u,.14,50,t,None,1.,RO)
ANIM['b1']=b1
def b2(t,x,u): X=float(XT(t)); base(X,t); k=smooth(u); [hide([RS[s],WS[s]],False) for s in(-1,1)]; CA.location=(X-6,0,0); c=V3((X+.4+1.1*k,.11,.03)); view(c+V3((-1.35+.25*k,-.62+.1*k,.52))+hand(t,.5),c+V3((.35,0,-.02)),40,None,None,RO*.45)
ANIM['b2']=b2
def b3(t,x,u): X=float(XT(t)); base(X,t); k=smooth(u); cam_(V3((X-.10,.10,.17)),2.0-.95*k,pi-.55+.40*k,.06+.10*k,48,t,None,1.,-RO)
ANIM['b3']=b3
def b4(t,x,u): X=float(XT(t)); base(X,t); k=smooth(u); cam_(HK(X)+V3((.06,0,.01)),.86-.08*k,pi-.05-.20*k,.10,52,t,None,.8,-RO)
ANIM['b4']=b4
def b5(t,x,u): X=float(XT(t)); base(X,t); cam_(HK(X)+V3((.03,0,-.01)),.62-.08*u,pi+.18-.10*u,.14,55,t,None,.6,-RO)
ANIM['b5']=b5
XS=float(XT(24.45))+.55*PT; TS=25.72    # the chain breaks
def roll(t):
    """after the break: slides back onto the last tooth, small bounce"""
    y=t-TS
    if y<=0: return min(float(XT(24.45))+(t-24.45)*.30,XS+.0)
    e=XS-math.floor(XS/PT)*PT; T1=math.sqrt(2*e/2.6); return XS-1.3*y*y if y<T1 else XS-e+.022*math.exp(-9*(y-T1))*abs(math.sin(16*(y-T1)))
HIT=TS+math.sqrt(2*(XS-math.floor(XS/PT)*PT)/2.6)
def slow(t): return t if t<27 else 27+(t-27)
def c1(t,x,u):
    y=t-TS; X=XS if y<0 else XS-.10*(1-math.exp(-1.2*y)); base(X,t); bx=XS+.62
    if y>0:
        for i,o in enumerate(LN): hide([o],o.location.x>bx-.06 and o.location.x<bx+3 or False)
        for i,o in enumerate(BL): w=i*.24; k=min(1,y*2.2); hide([o],False); o.location=(bx+.10+w+.35*y*y,-.11-.06*math.sin(y*9+i)*k,-.03+(.42*math.sin(min(pi,y*5+.2))*math.exp(-i*.45))*k); o.rotation_euler=(.6*math.sin(y*11+i)*k,-1.1*math.exp(-i*.5)*math.sin(min(pi,y*5+.3)),.4*k*math.sin(y*7+i))
        q=sq; a_=q[:,0]*2*pi; v=np.stack([np.cos(a_)*(.4+1.4*q[:,1])+.8,np.sin(a_)*(.3+q[:,2])*.9-.3,.5+1.6*q[:,3]],1); P=np.array([bx,-.11,-.01])+v*y+np.array([0,0,-4.9])*y*y; SPK.o.hide_render=y>.55; SPK.set(P,v+[0,0,-9.8*y],.022)
    j=.006*math.sin(t*80)*smooth((t-24.9)/.8)*(y<0); cam_(V3((bx-.05,-.11,.04+j)),1.12-.10*u,.10+.12*u,.26,48,t,None,1.,RO)
ANIM['c1']=c1
def sl(t): return 25.72+(t-27.15)*.42      # slow motion
def c2(t,x,u):
    y=max(0,sl(t)-TS); X=roll(TS+y); f=X-math.floor(XS/PT)*PT; base(X,t,XS,TB+TH*max(0,f/PT),gap=lambda q:q<XS+.5); h=(TS+y)-HIT; j=.010*math.exp(-9*h)*math.sin(70*h) if h>0 else 0; cam_(HK(X)+V3((.04,0,.0+j)),.74-.14*smooth(u),pi+.10-.12*u,.12,52,t,None,.6,-RO)
    if h>0: q=sq; a_=q[:,0]*2*pi; v=np.stack([.2+np.cos(a_)*(.2+.8*q[:,1]),-.5+np.sin(a_)*(.2+q[:,2])*.8+1.*(q[:,2]>.5),.3+1.2*q[:,3]],1); P=np.array([math.floor(XS/PT)*PT,.11,.075])+v*h+np.array([0,0,-4.9])*h*h; SPK.o.hide_render=h>.35; SPK.set(P,v+[0,0,-9.8*h],.016)
ANIM['c2']=c2
def c3(t,x,u): X=math.floor(XS/PT)*PT; base(X,t,XS,TB,gap=lambda q:q<XS+.5); k=smooth(u); j=.004*math.exp(-3*x)*math.sin(40*x); cam_(V3((X+.10,.0,.22+j)),1.2+1.5*k,pi-.05-.45*k,.12+.10*k,48,t,None,1.,-RO)
ANIM['c3']=c3
def c4(t,x,u):
    X=float(XT(t-24)); base(X,t); n=int(math.floor(X/PT+1e-6))
    for i,o in enumerate(HLT): j=n-i; hide([o],False); o.location=(j*PT-.002,.11,TB+TH/2); f=X/PT-n; o.scale=(1,1,1) if i else (1,1,max(.05,min(1,f*7)))
    k=smooth(u); cam_(V3((X-.62-.25*k,.11,.06)),1.55+.35*k,pi+.38-.30*k,.22,48,t,None,1.,-RO)
ANIM['c4']=c4
sm('mag',(.10,.55,.16),.35,coat=.4)
def quiet(t,rb=1e9):
    v=.42; X=v*(t-30) if t<rb else v*(rb-30)-.9*(t-rb)**2; return X
FL=TB+TH+.055
def d1(t,x,u): X=quiet(t); base(X,t,None,FL+.004*math.sin(t*6)); k=smooth(u); cam_(V3((X-.10,.05,.18)),1.75-.35*k,pi-.42+.25*k,.14,48,t,None,1.,-RO)
ANIM['d1']=d1
def d2(t,x,u): X=quiet(t); base(X,t,None,FL+.004*math.sin(t*6)); cam_(HK(X)+V3((.05,0,.035)),.72-.08*u,pi+.12-.10*u,.10,52,t,None,.6,-RO)
ANIM['d2']=d2
RB=41.15
def d3(t,x,u):
    v=.42*max(0,1-(t-40.6)/.5) if t<41.1 else 0; X=quiet(40.6)+(.42*(min(t,41.1)-40.6)-.42*(min(t,41.1)-40.6)**2); y=max(0,t-RB); xb=X-.05*min(1.45,y)**2; tooth=math.floor((X-.02)/PT)*PT; D=42.62; z=FL
    if t>D: z=max(TB+TH*((xb/PT)%1),FL-2.6*(t-D)**2*3); 
    y2=max(0,t-D-.10); xb=max(tooth,xb-.5*y2*y2*2.); z=max(TB+TH*max(0,(xb-tooth)/PT),z if t<D+.12 else 0); base(xb,t,X,z); cam_(HK(xb)+V3((.05,0,.02)),.66-.05*u,pi+.05,.12,52,t,None,.6,-RO)
ANIM['d3']=d3
def e2(t,x,u): X=quiet(t-4); base(X,t,None,FL+.05*smooth((t-46.35)/.4)+.03); cam_(HK(X)+V3((.08,0,.05)),.80-.05*u,pi-.10+.15*u,.10,52,t,None,.6,-RO*.35)
ANIM['e2']=e2
def f1(t,x,u): s=t-52.55; X=float(XT(8.2))+PT*(.45+.55*smooth(s/1.75)+(.9*max(0,s-1.9))); base(X,t); 
def f1(t,x,u): s=t-52.55; X=PT*(20+.35+.65*(s/1.75) if s<1.75 else 21+.50*(s-1.75)); base(X,t); cam_(HK(X)+V3((.03,0,-.01)),.60-.06*smooth(u),pi+.16-.12*u,.14,55,t,None,.6,-RO)
ANIM['f1']=f1
