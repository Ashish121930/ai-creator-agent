env('studio_small_03_1k',.75,1.0,(.030,.110,.34),(.006,.018,.075))
area((.35,-.5,.45),(0,0,0),.30,3.4,(1,.96,.9)); area((-.45,-.1,.25),(0,0,0),.25,2.2,(.5,.72,1)); area((.2,.3,-.4),(0,0,0),.3,2.2,(1,.7,.45)); area((-.1,-.6,-.2),(0,0,0),.4,1.5,(1,1,1))
D=Det(); D.e.rotation_euler=(-pi/2,0,0)     # its face looks at the camera (-y); up is +z
cam_=lambda c,r,az,el,lens,t=0,fs=None,a=1.,roll=0.: view(orbit(c,r,az,el)+hand(t,.14*a*r),c,lens,fs,r,roll)
CC=V3((.018,-.026,.010))    # the chamber, seen from the front
em('wav',(1,.10,.04),2.2); WV=[Tube('wav',.0013,90) for _ in range(4)]; PF=Puffs(70,(.30,.31,.33),.25); pr=np.random.default_rng(4).uniform(0,1,(70,4))
em('alp',(1.,.78,.10),4.); AL_=Streaks('alp',46,.00042); ar=np.random.default_rng(6).uniform(0,1,(46,4)); 
XR=ob((lambda p:[p.rbox('xred',(0,0,0),(.13,.010,.017),.005,3,Matrix.Rotation(s*pi/4,3,'Y')) for s in(-1,1)] and p)(P_()).make('x'))
def screwdriver():
    sm('hdl',(.75,.03,.01),.25,coat=.6); p=P_(); p.lathe('hdl',[(0,.105),(.009,.105),(.0125,.100),(.0125,.060),(.0100,.052),(.0115,.044),(.0085,.036),(0,.036)],12); p.lathe('spst',[(.0030,.037),(.0030,.006),(.0022,.002),(.0008,0),(0,0)],20); return ob(p.make('driver'))
SD=screwdriver()
# the back label, on the far side of the base
LB=empty(par=D.e); LB.location=(0,0,.0004); LB.rotation_euler=(0,0,pi); p=P_(); p.rbox('lab',(0,0,.0003),(.074,.052,.0006),.0002,1); p.rbox('yel',(0,.0195,.0007),(.074,.013,.0004),.0001,1); ob(p.make('label'),par=LB)
for tx,mt,sz,y in(('SMOKE ALARM','ink',.0058,.0195),('CONTAINS RADIOACTIVE','ink',.0044,.0085),('MATERIAL','ink',.0044,.0025),('AMERICIUM-241','ink',.0066,-.0080),('0.9 microcurie','ink',.0040,-.0170)): text3(tx,mt,sz,.0001,LB,(0,y,.0009))
HL=ob((lambda p:p.tube('hlt',[(.031*math.copysign(abs(math.cos(a))**.35,math.cos(a)),-.0080+.0056*math.copysign(abs(math.sin(a))**.35,math.sin(a)),.0012) for a in np.linspace(0,2*pi,80)],.0006,8,False))(P_()) .make('hl') if em('hlt',(1,.12,.03),1.8) else None,par=LB)
FV=None
def base(t,cover=0.,can=True,red=0.):
    """cover 0..1 = lifted off toward the camera"""
    k=cover; D.cv.location=(0,.16*k*k,-.19*k); D.cv.rotation_euler=(-.9*k*k,0,.3*k); hide([D.cv],k>=.99); hide([D.can],not can); [setattr(w.o,'hide_render',True) for w in WV]; PF.off(); AL_.off(); hide([XR,SD,HL]); setem(MT['ledr'],red*8); setem(MT['ledg'],3.*(math.sin(t*3.2)>.2)); D.e.rotation_euler=(-pi/2,0,0); D.can.location=(0,0,0); D.e.location=(0,0,0); hide([LB],True)
    if FV is not None: FV.default_value=1; D.f2.default_value=1
def a2(t,x,u): base(t); cam_(V3((0,-.03,0)),.42-.05*u,-.45+.3*u,.10,50,t,8.)
ANIM['a2']=a2
def b1(t,x,u): base(t,smooth((x-.10)/1.15)); q=smooth(u); cam_(V3((0,-.02,0)),.40-.06*q,-.15+.25*q,.16,50,t,None)
ANIM['b1']=b1
def b2(t,x,u): base(t,1.); k=smooth((x-.35)/.8); D.can.location=(.0,.030*k*k,-.075*k); hide([D.can],k>.985); q=smooth(u*1.1); cam_(V3((0,-.02,0)).lerp(V3((.018,-.0195,.010)),q),.34-.255*q,.10+.35*q,.16+.22*q,55,t,None if q<.7 else 11.,.5)
ANIM['b2']=b2
def puffs(t,x,k=1.,cx=0.):
    q=pr; a=((q[:,0]+x*.42*(.7+.6*q[:,3]))%1); P=np.stack([(q[:,1]-.5)*.17+.02*np.sin(x*2+q[:,0]*20)+cx,-.075-.05*q[:,2]+.02*a,-.20+.30*a],1); PF.set(P,.026+.040*a,.34*k*np.sin(np.pi*np.clip(a,0,1))**.8,x)
def d1(t,x,u): base(t); cam_(V3((0,-.03,0)),.46-.05*u,.50-.30*u,.02,50,t); puffs(t,x+.8)
ANIM['d1']=d1
def d3(t,x,u): base(t,1.); q=smooth(u); cam_(V3((.0,-.018,-.004)),.26-.05*q,-.35+.25*q,.18,52,t,9.); setem(MT['ledg'],3.*(1-u))
ANIM['d3']=d3
def d4(t,x,u):
    on=(t*3.1)%1<.55; base(t,0,True,1. if on else .05); j=.0012*math.sin(t*95)*on; D.e.location=(j,0,j*.6); cam_(V3((0,-.03,0)),.44+.03*u,.30-.25*u,.06,48,t); setem(MT['ledg'],0)
    a=np.linspace(0,2*pi,90)
    for i,w in enumerate(WV): f=((t*1.55+i/4)%1); R_=.075+.13*f; w.o.hide_render=False; w.set(np.stack([R_*np.cos(a),0*a-.045-.03*f,R_*np.sin(a)],1)); w.c.bevel_depth=.0015*(1-f)
    puffs(t,x+2.,.55)
ANIM['d4']=d4
def rays(t,ln): 
    q=ar; a=q[:,1]*2*pi; el=.15+1.35*q[:,2]; d=np.stack([np.cos(a)*np.cos(el),-np.sin(el),np.sin(a)*np.cos(el)],1); f=(q[:,0]+t*1.7*(.8+.4*q[:,3]))%1; s0=np.array([.018,-.0205,.010]); AL_.o.hide_render=False; AL_.set(s0+d*(f*ln)[:,None],d,.0065*np.ones(1)[0],f<.93)
def f1(t,x,u): base(t); q=smooth(u); cam_(V3((0,-.03,0)),.40-.04*q,-.55+.35*q,.12,50,t,8.)
ANIM['f1']=f1
def f2(t,x,u):
    global FV
    if FV is None: FV=mix_fade(MT['dw']); sm('dws2',(.5,.5,.5)); D.f2=mix_fade(MT['dws'])
    k=smooth((t-42.7)/.6); base(t); FV.default_value=1-.86*k; D.f2.default_value=1-.9*k; hide([D.can],k>.3); rays(t,.0205); q=smooth(u); cam_(V3((.010,-.028,.006)),.24-.05*q,-1.05+.45*q,.10,52,t,None,.6)
ANIM['f2']=f2
def f3(t,x,u):
    base(t); k=smooth(x/.55); SD.location=(.052-.012*k,-.19+.128*k,.052-.012*k); SD.rotation_euler=(pi/2+.18,.0,.12); hide([SD],False); SD.rotation_euler[1]=t*5*(k>.98)*0; s=max(0,min(1.2,bump(t,47.55,14,9))); hide([XR],s<=.02); XR.scale=(s,)*3; XR.location=(0,-.155,0); cam_(V3((0,-.05,.0)),.52-.04*u,-.30+.18*u,.14,48,t)
ANIM['f3']=f3
def g1(t,x,u):
    base(t); hide([LB],False); k=smooth((x-.05)/.85); D.e.rotation_euler=(-pi/2,0,pi*k); q=smooth((x-.9)/1.6); D.e.location=(0,.0,0); s=smooth((t-50.75)/.3); hide([HL],s<=.02); cam_(V3((0,-.0+(-.0)*q,-.004*q)),.42-.24*q,-.12+.12*q,.06,50,t,None,.6)
ANIM['g1']=g1
