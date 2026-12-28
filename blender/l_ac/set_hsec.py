"""two tall rooms cut open: window, door, transom, fan; then the air conditioner"""
env('studio_small_03_1k',.45,1.0,*BG); EXPO=-.12; os.environ['TMB']='30'; C=JOBS[0][0]
sm('wlA',(.30,.40,.40),.85,nor='carpet_n',ns=.6,nst=.15); sm('wlB',(.62,.50,.34),.85,nor='carpet_n',ns=.6,nst=.15); sm('flo9',(.27,.13,.055),.45,nor='brushed_n',ns=2.,nst=.35,coat=.25); sm('sofg',(.10,.20,.15),.9,nor='weave_n',ns=8,nst=.4); sm('rug9',(.34,.07,.05),.95,nor='carpet_n',ns=4,nst=.6); em('lmpw',(1,.80,.50),5.); em('ngt',(.02,.05,.16),1.); em('dayc',(.45,.72,1.),1.35); sm('pnt',(.84,.82,.74),.35,coat=.5); sm('acm',(.62,.60,.54),.35,.3,coat=.3); sm('acd',(.10,.10,.10),.5); em('dmix',(1,.75,.30),1.8)
HC=3.75; X0,X1=-4.1,4.1; D=3.6; p=P_()
p.rbox('flo9',(0,D/2,-.09),(8.5,D+.2,.18),.01,1); [p.rbox('wodd',(0,-.005,-.09),(8.5,.02,.16),0,1)]
p.rbox('wlA',(-2.05,D+.06,HC/2),(4.1,.12,HC),0,1); p.rbox('wlB',(2.05,D+.06,HC/2),(4.1,.12,HC),0,1); p.rbox('limes',(0,D/2,HC+.10),(8.5,D+.24,.20),.01,1); [p.rbox('whtp',(sx*2.05,D-.03,HC-.10),(4.0,.10,.16),.03,2) for sx in(-1,1)]; [p.rbox('whtp',(sx*2.05,D-.02,.11),(4.0,.05,.22),.01,1) for sx in(-1,1)]
YW,WW,Z0,Z1=1.7,1.25,.75,3.0   # outside windows sit in the side walls
for sx,m in((-1,'wlA'),(1,'wlB')):
    x=sx*4.14
    for a,b,c,d in((-.0,YW-WW/2,0,HC),(YW+WW/2,D,0,HC),(YW-WW/2,YW+WW/2,0,Z0),(YW-WW/2,YW+WW/2,Z1,HC)): p.rbox(m,(x-sx*.03,(a+b)/2,(c+d)/2),(.10,b-a,d-c),0,1); p.rbox('brk1',(x+sx*.12,(a+b)/2,(c+d)/2),(.20,b-a,d-c),0,1)
    [p.rbox('whtp',(x-sx*.02,YW+s*WW/2,(Z0+Z1)/2),(.26,.09,Z1-Z0+.1),.01,1) for s in(-1,1)]; p.rbox('whtp',(x-sx*.02,YW,Z1),(.26,WW+.14,.10),.01,1); p.rbox('whtp',(x-sx*.05,YW,Z0),(.36,WW+.2,.07),.01,1)
YD,DW,DH,T0,T1=1.55,1.0,2.15,2.27,2.95   # inside wall, door and transom
for a,b,c,d in((0,YD-DW/2,0,HC),(YD+DW/2,D,0,HC),(YD-DW/2,YD+DW/2,T1,HC)): p.rbox('wlA',(-.035,(a+b)/2,(c+d)/2),(.07,b-a,d-c),0,1); p.rbox('wlB',(.035,(a+b)/2,(c+d)/2),(.07,b-a,d-c),0,1)
[p.rbox('whtp',(0,YD+s*(DW/2+.02),T1/2),(.22,.11,T1),.01,1) for s in(-1,1)]; p.rbox('whtp',(0,YD,T1+.04),(.22,DW+.2,.12),.01,1); p.rbox('whtp',(0,YD,(DH+T0)/2+.01),(.18,DW,.11),.01,1)
p.cushion('sofg',(-2.35,2.9,.36),(1.9,.85,.30),.09,None,.02,12); p.cushion('sofg',(-2.35,3.28,.76),(1.9,.24,.72),.09,None,.03,12); [p.cushion('sofg',(-2.35+s*1.02,2.92,.48),(.22,.85,.48),.08,None,.01,10) for s in(-1,1)]; [p.rbox('wodd',(-2.35+a,2.9+b,.09),(.07,.07,.18),.01,1) for a in(-.9,.9) for b in(-.35,.35)]; p.rbox('rug9',(-2.2,1.6,.008),(2.6,1.7,.016),.005,1); p.rbox('rug9',(2.2,1.7,.008),(2.4,1.8,.016),.005,1)
p.rbox('wodm',(2.3,2.55,.32),(1.75,1.95,.16),.02,2); p.cushion('mats',(2.3,2.55,.52),(1.7,1.9,.26),.07,None,.02,10); p.cushion('blu9',(2.3,2.25,.64),(1.76,1.35,.12),.04,None,.03,10); [p.cushion('lin9',(2.3+s*.42,3.2,.72),(.66,.40,.16),.06,None,.04,10) for s in(-1,1)]; p.rbox('wodd',(2.3,3.5,.72),(1.85,.08,1.25),.03,2); [p.rbox('wodd',(2.3+a,2.55+b,.13),(.08,.08,.26),.01,1) for a in(-.8,.8) for b in(-.9,.9)]
p.rbox('wodd',(-3.65,3.15,.62),(.46,.46,.04),.01,1); p.tube('wodd',[(-3.65,3.15,0),(-3.65,3.15,.62)],.03,8); p.tube('spst',[(-3.65,3.15,.64),(-3.65,3.15,.98)],.018,8); p.lathe('lmpw',[(.09,.0),(.17,0),(.12,.24),(.08,.24)],26,Matrix.Translation((-3.65,3.15,.95))); [p.rbox('wodd',(2.0+a,D-.03,2.35),(.62,.04,.75),.01,1) for a in(-.0,)]; p.rbox('papr',(2.0,D-.055,2.35),(.52,.01,.65),0,1); [p.cushion('leaf',(1.92+.09*k,D-.063,2.25+.06*(k%3)),(.14,.004,.2),.002) for k in range(4)]; ob(p.make('rooms'))
DO=empty((0,YD-DW/2,0)); q=P_(); q.rbox('wodd',(0,DW/2,DH/2),(.05,DW-.02,DH-.02),.01,1); [q.rbox('wodd',(sx*.03,DW/2+a,DH/2+b),(.02,.32,.78),.012,2) for sx in(-1,1) for a in(-.22,.22) for b in(-.48,.48)]; [ball_(q,'spst',(sx*.065,DW-.09,1.02),.032,10) for sx in(-1,1)]; ob(q.make('door'),par=DO)
TR=empty((0,YD,(T0+T1)/2)); q=P_(); hT=T1-T0-.04; q.rbox('glc',(0,0,0),(.012,DW-.12,hT-.10),0,1); [q.rbox('wodd',(0,s*(DW/2-.05),0),(.045,.08,hT),.008,1) for s in(-1,1)]; [q.rbox('wodd',(0,0,s*(hT/2-.03)),(.045,DW-.04,.07),.008,1) for s in(-1,1)]; q.rbox('wodd',(0,0,0),(.03,.04,hT),.005,1); TRm=ob(q.make('tr'),par=TR); q=P_(); q.rbox('pnt',(0,0,0),(.030,DW-.03,hT+.0),.008,1); [q.tube('pnt',[(-.032,-.4+.09*k,-hT/2+.03),(-.034,-.4+.09*k,-hT/2-.04-.05*((k*7)%4)),(-.034,-.4+.09*k,-hT/2-.045-.05*((k*7)%4))],[.010,.008,.012],8) for k in range(10)]; q.rbox('pnt',(0,0,0),(.066,.05,hT),.008,1); [q.rbox('pnt',(0,s*(DW/2-.05),0),(.070,.09,hT),.010,1) for s in(-1,1)]; [q.rbox('pnt',(0,0,s*(hT/2-.03)),(.070,DW-.03,.08),.010,1) for s in(-1,1)]; TP=ob(q.make('painted'),par=TR); RD=ob(P_().tube('spst',[(-.06,YD+DW/2-.02,1.2),(-.06,YD+DW/2-.02,2.55)],.009,6).make('rod'))
SAS=[]
for sx in(-1,1):
    q=P_(); h=(Z1-Z0)/2; q.rbox('glc',(0,0,0),(.012,WW-.14,h-.08),0,1); [q.rbox('whtp',(0,s*(WW/2-.05),0),(.045,.07,h),.006,1) for s in(-1,1)]; [q.rbox('whtp',(0,0,s*(h/2-.03)),(.045,WW-.05,.06),.006,1) for s in(-1,1)]; me=q.make('sash'); up=ob(me,(sx*4.17,YW,Z0+1.5*h)); lo=ob(me,(sx*4.12,YW,Z0+.5*h)); SAS.append((lo,Z0+.5*h,h))
CDY=[ob(P_().rbox('dayc',(sx*4.75,YW,1.95),(.02,2.6,3.2),0,1).make('c')) for sx in(-1,1)]; CNT=[ob(P_().rbox('ngt',(sx*4.75,YW,1.95),(.02,2.6,3.2),0,1).make('c')) for sx in(-1,1)]
SUNL=[area((-6.4,YW-1.6,4.4),(-2.2,2.0,.4),.9,0,(1,.86,.60),spread=.7) if False else spot((-7.4,YW-1.9,5.2),(-2.6,1.9,.5),0,.34,(1,.84,.58),.05)]; KEY=studio(.95,(0,1.2,1.8),1.55); LP=point((-3.4,2.7,1.25),0,(1,.72,.40),.12); MLT=[area((-6.,1.,3.5),(-1,2,.5),1.5,0,(.4,.6,1.))]
FN=empty((-2.1,1.7,HC)); q=P_(); q.tube('wodd',[(0,0,0),(0,0,-.42)],.022,10); q.lathe('spst',[(0,-.60),(.09,-.58),(.13,-.50),(.10,-.42),(0,-.40)],28); q.lathe('lmpw',[(0,-.74),(.07,-.70),(.085,-.62),(0,-.60)],24); ob(q.make('fst'),par=FN); FB=empty((0,0,-.50),par=FN); q=P_(); [q.rbox('wodm',(math.cos(a)*.50,math.sin(a)*.50,0),(.74,.15,.014),.006,1,Matrix.Rotation(a,3,'Z')@Matrix.Rotation(.16,3,'X')) for a in L_(0,2*pi,6)[:5]]; ob(q.make('bl'),par=FB)
AC=empty((-4.05,YW,Z0+.27)); q=P_(); q.rbox('acm',(-.12,0,0),(.74,.98,.48),.035,3); q.rbox('acd',(.255,-.12,.02),(.012,.62,.34),.005,1); [q.rbox('acm',(.264,-.12,-.13+.038*k),(.012,.62,.016),.004,1) for k in range(8)]; [q.lathe('spst',[(0,0),(.035,0),(.03,.03),(0,.03)],18,Matrix.Translation((.25,.34,z))@Matrix.Rotation(pi/2,4,'Y')) for z in(-.08,.08)]; q.rbox('whtp',(.0,-.555,0),(.03,.12,.48),0,1); q.rbox('whtp',(.0,.555,0),(.03,.12,.48),0,1); ob(q.make('ac'),par=AC)
HOT=Dots('dhot',.026,700,2); COL=Dots('dcol',.024,700,2); hq=np.random.default_rng(3).uniform(0,1,(700,5)); G1=[arrow_(.75,.05,'acol') for _ in range(6)]; G2=[arrow_(.75,.05,'ahot') for _ in range(6)]; RNG=ob(P_().tube('gold',[(0,.78*math.cos(a),.56*math.sin(a)) for a in L_(0,2*pi,60)],.018,10,False).make('ring')); RNG.visible_shadow=False; LT=text3('TRANSOM','gold',.26,.015,None,(0,0,0),(pi/2,0,0)); M=Man('father',None,True) if NEED&{'d5','f1','d9'} else None; MM=Man('ais') if NEED&{'d7','g4','g6','d11','g7','g8'} else None; MO=Man('mother') if NEED&{'f2','f3'} else None
def state(t,day=1.,win=0.,tr=0.,door=0.,fan=False,ac=False,paint=0.,hot=0.,cool=0.,sun=1.,lamp=0.,dim=1.):
    for lo,z,h in SAS: lo.location.z=z+win*h*.86*(1 if not(ac and lo is SAS[0][0]) else 0)
    if ac: SAS[0][0].location.z=SAS[0][1]+.50*1.0; 
    hide([AC],not ac); hide([FN],not fan); FB.rotation_euler=(0,0,t*7.); TR.rotation_euler=(0,tr*.85,0); hide([TP],paint<.03); hide([TRm],paint>.97); hide(CDY,day<.5); hide(CNT,day>=.5); DO.rotation_euler=(0,0,door); SUNL[0].data.energy=1500*day*sun; [setattr(a.data,'energy',e*(.18+.82*day)*dim) for a,e in zip(KEY,KE)]; LP.data.energy=38*lamp; MLT[0].data.energy=90*(1-day); [HOT.set(np.full((700,3),-99.)),COL.set(np.full((700,3),-99.))]; hide(G1+G2+[RNG,LT,L47]); [m.show(False) for m in(M,MM,MO) if m]
KE=[a.data.energy for a in KEY]; J9=lambda t,k=1.:np.stack([.05*np.sin(t*1.7+hq[:,3]*40),.05*np.sin(t*1.3+hq[:,4]*40),.04*np.sin(t*1.9+hq[:,2]*40)],1)*k
def hotair(t,n=1.,lo=2.35): a=hq; HOT.set(np.where((a[:,4]<n)[:,None],np.stack([X0+.15+(X1-X0-.3)*a[:,0],.15+(D-.3)*a[:,1],lo+(HC-lo-.08)*a[:,2]],1)+J9(t),-99))
def path(t,P,dots,n=1.,r=.18,sp=.10,T=0.): A_,_=resample(P,[1]*len(P),200); f=((hq[:,0]+t*sp+T)%1); i=(f*199).astype(int); O=A_[i]+(hq[:,1:4]-.5)*2*r; dots.set(np.where((hq[:,4]<n)[:,None],O+J9(t,.5),-99))
THRU=[(-5.3,YW,1.5),(-4.1,YW,1.35),(-2.6,1.6,1.9),(-1.2,1.55,2.6),(0,YD,2.66),(1.2,1.6,2.5),(2.6,1.7,1.9),(4.1,YW,1.5),(5.3,YW,1.6)]
def oc(t,c,r,az,el,lens=32,amp=3): view(orbit(c,r,az,el)+hand(t,amp),V3(c),lens)
def ringT(t,t0,t1): s=pp(t,t0)*(1-smooth((t-t1)/.2)); hide([RNG],s<.03); RNG.location=(-.10,YD,(T0+T1)/2); RNG.scale=(max(.01,s),)*3
def a8(t,x,u): state(t,1.,1.,1.); path(t,THRU,COL,.7,.16,.16); q=smooth(u); oc(t,(0,1.6,1.8),9.6-.6*q,-.40+.25*q,.16,31)
ANIM['a8']=a8
def d5(t,x,u): state(t,1.); k=smooth((t-143.2)/1.0); hotair(t,k); M.show(True); M.act(t,(-2.0,1.45,.02),.2,lk=(0,-.35*smooth((t-140.6)/.5)*(1-smooth((t-144.8)/.6))),seed=4); q=smooth(u); oc(t,(-1.6+.3*q,1.6,1.75+.12*q),7.2-.4*q,-.30+.30*q,.02,31)
ANIM['d5']=d5
def d6(t,x,u):
    k=smooth((t-151.1)/.5); state(t,1.,smooth((t-150.9)/.6),k); ringT(t,147.3,150.9); s=pp(t,149.8)*(1-smooth((t-151.0)/.2)); put(LT,(-.35,YD-.3,3.28),s); LT.rotation_euler=(pi/2,0,-.75); w=smooth((t-151.7)/.8); w>.02 and path(t,THRU,COL,w,.15,.17); q=smooth((t-146.4)/3.); z=smooth((t-151.)/1.6); oc(t,(-.7+.7*z,1.6,2.15-.35*z),6.4-1.7*q+4.6*z,-.80+.10*q+.42*z,.06,32)
ANIM['d6']=d6
def d7(t,x,u): state(t,1.,0,0,0,True); MM.show(True); MM.sit(t,(-2.35,2.72,.05),0.,L=None,R=None,lk=(.1,-.25*(1-smooth((t-158.7)/.6))),seed=3,mor={'smile':.7*smooth((t-159)/.4)}); a=hq; f=(a[:,0]+t*.5)%1; rr=.15+.65*a[:,1]; an=a[:,2]*6.28+t*1.5; COL.set(np.where((a[:,4]<.28)[:,None],np.stack([-2.1+rr*np.cos(an)*(1+.5*f),1.75+rr*np.sin(an)*(1+.5*f),3.15-2.5*f],1),-99)) if t>158.6 else None; q=smooth(u); oc(t,(-2.15,1.9,1.75-.25*q),6.2-.8*q,.18-.25*q,.03,32)
ANIM['d7']=d7
def d9(t,x,u): k=smooth((t-169.0)/1.1); state(t,0.,k,1.*k,lamp=1.); hotair(t,1-.92*smooth((t-170.)/1.6)) if t<169.4 else path(t,[(-1.2,1.6,3.3),(-.2,YD,2.8),(-2.4,1.7,2.9),(-3.6,YW,2.2),(-4.1,YW,1.6),(-5.6,YW,1.9),(-7.2,YW,2.8)],HOT,.8*(1-smooth((t-171.2)/.9)),.22,.22); 
_d9=d9
def d9(t,x,u): _d9(t,x,u); q=smooth(u); oc(t,(-.5-.5*q,1.6,1.85),9.8-.6*q,.35-.35*q,.10,31)
ANIM['d9']=d9
def d10(t,x,u): k=smooth((t-172.9)/.9); state(t,1.,1-k,0,sun=smooth((t-173.3)/1.4)); a=hq; COL.set(np.where((a[:,4]<.5)[:,None],np.stack([X0+.2+(X1-X0-.4)*a[:,0],.2+(D-.4)*a[:,1],.15+1.7*a[:,2]],1)+J9(t),-99)); q=smooth(u); oc(t,(-1.4,1.6,1.7),8.6-.6*q,.30-.1*q,.08,31)
ANIM['d10']=d10
def d11(t,x,u): k=smooth((t-176.0)/.8); state(t,0.,k,0,lamp=1.,fan=True); path(t,[(-5.6,YW,1.5),(-4.1,YW,1.3),(-2.6,1.7,1.0),(-1.0,1.5,.8)],COL,.6*k,.2,.22); q=smooth(u); oc(t,(-2.5,1.7,1.6),6.6-.5*q,.42-.2*q,.05,31)
ANIM['d11']=d11
def d13(t,x,u): state(t,1.,1.,1.,sun=.4); path(t,THRU,HOT,.7,.18,.20); q=smooth(u); oc(t,(0,1.6,1.8),9.3,-.35+.15*q,.12,31)
ANIM['d13']=d13
def d14(t,x,u): state(t,1.,0,0,paint=1.); q=smooth(u); oc(t,(-.1,YD,2.45),3.9-.9*q,-1.02+.1*q,-.02,36,2)
ANIM['d14']=d14
def f1(t,x,u): k=smooth((t-236.2)/.9); state(t,1.,1.*(1-k)*.9,0,ac=t>235.6); AC.location=(-4.05-.9*(1-k),YW,Z0+.27+.10*(1-k)); s=pp(t,234.2)*(t<236.4); hide([L47],s<.03); L47.location=(-1.75,.7,2.62); L47.scale=(max(.01,s),)*3; q=smooth(u); oc(t,(-2.6-.5*q,1.7,1.65-.2*q),6.4-1.6*q,.62,.04,32)
L47=text3('1947','gold',.62,.03,None,(0,0,0),(pi/2,0,.5)); hide([L47])
ANIM['f1']=f1
def coldac(t,k): path(t,[(-3.75,YW-.1,1.05),(-3.0,1.6,1.25),(-2.2,1.5,1.0),(-1.0,1.5,.6),(-.5,1.4,.4)],COL,k,.24,.30)
def f2(t,x,u): hide([L47]); state(t,1.,0,0,ac=True); AC.location=(-4.05,YW,Z0+.27+.0025*math.sin(t*90)); coldac(t,.8*smooth((t-239.9)/.5)); q=smooth(u); oc(t,(-3.3,1.6,1.25),4.0-.5*q,.80-.1*q,.04,34)
ANIM['f2']=f2
def f3(t,x,u): hide([L47]); g=t>244.0; state(t,1. if g else 0.,0,0,ac=True,paint=1. if t>245.5 else 0,lamp=0 if g else 1.); AC.location=(-4.05,YW,Z0+.27); (not g) and coldac(t,.7); s=smooth((t-245.35)/.5); q=smooth(u); oc(t,(-.4,YD,2.3),5.0-1.4*q,-.95+.1*q,-.01,34,2)
ANIM['f3']=f3
def f5(t,x,u): hide([L47]); state(t,1.,0,0,ac=True,paint=1.,dim=1-.6*u,sun=1-.6*u); AC.location=(-4.05,YW,Z0+.27); hotair(t,smooth(u*1.5)); q=smooth(u); oc(t,(0,1.6,1.8),8.8+.6*q,-.25,.12,31)
ANIM['f5']=f5
def g4(t,x,u): hide([L47]); state(t,1.,0,0,ac=True); AC.location=(-4.05,YW,Z0+.27); coldac(t,.6); hotair(t,.7*(1-.5*smooth((t-270.5)/1.))); MM.show(True); MM.sit(t,(-2.35,2.72,.05),0.,seed=3); q=smooth(u); oc(t,(-1.6,1.6,1.75),7.8-.6*q,.25-.2*q,.07,31)
ANIM['g4']=g4
def g6(t,x,u): state(t,1.,0,0,0,True); a=hq; f=(a[:,0]+t*.6)%1; an=a[:,2]*6.28+t*1.5; COL.set(np.where((a[:,4]<.5)[:,None],np.stack([-2.1+(.15+.65*a[:,1])*np.cos(an),1.75+(.15+.65*a[:,1])*np.sin(an),3.15-2.5*f],1),-99)); oc(t,(-2.1,1.8,2.2),5.2,.12-.05*u,.0,32)
ANIM['g6']=g6
def g7(t,x,u): k=smooth((t-275.2)/.45); state(t,0.,k,1.*k,lamp=1.,fan=False); path(t,THRU,COL,.7*k,.17,.24); oc(t,(-1.8,1.7,1.7),7.0-.3*u,.30-.1*u,.05,31)
ANIM['g7']=g7
def g8(t,x,u): state(t,1.,0,0,ac=True); AC.location=(-4.05,YW,Z0+.27); hotair(t,.75-.6*smooth((t-277.)/1.8)); coldac(t,.35); q=smooth(u); oc(t,(-.4,1.6,1.8),9.2+.4*q,-.2+.35*q,.12,31)
ANIM['g8']=g8
def h2(t,x,u): state(t,1.,0,0,paint=1.); ringT(t,285.9,288.9); q=smooth(u); oc(t,(-.1,YD,2.3-.05*q),4.6-1.1*q,-1.0+.2*q,-.02,35,2)
ANIM['h2']=h2
