"""inside the sensing chamber, enlarged: 1 unit = 1 cm"""
env('studio_small_03_1k',.7,1.0,(.020,.075,.24),(.004,.012,.05))
area((4,-6,5),(0,0,0),3.,260,(1,.95,.88)); area((-5,-2,2),(0,0,0),3.,170,(.45,.7,1)); area((2,5,-2),(0,0,0),3.,140,(1,.7,.4))
sm('mol',(.35,.55,.80),.18,coat=.6); sm('pos',(.95,.05,.03),.2,coat=.6,emit=(1,.04,.02,.35)); sm('neg',(.03,.32,1.),.2,coat=.6,emit=(.02,.3,1,.45)); em('sgn',(1,1,1),1.6); em('alp',(1.,.78,.10),5.); sm('soot',(.055,.052,.05),.75,nor='carpet_n',ns=1.5,nst=1.); em('trk',(1.,.80,.12),3.5)
p=P_(); p.lathe('can',[(0,1.75),(2.5,1.75),(2.56,1.69),(2.56,1.60),(2.5,1.55),(0,1.55)],72); p.lathe('can',[(0,-1.55),(2.5,-1.55),(2.56,-1.60),(2.56,-1.69),(2.5,-1.75),(0,-1.75)],72); p.lathe('gold',[(0,-1.36),(.62,-1.36),(.70,-1.42),(.70,-1.55)],48); p.lathe('am',[(0,-1.33),(.34,-1.33),(.34,-1.36)],36); ob(p.make('plates'))
# back wall with slots, open to the viewer
p=P_()
for k in range(13): a=pi*(k+.5)/13; p.rbox('can',(2.75*math.cos(a),2.75*math.sin(a),0),(.10,.34,3.3),.03,2,Matrix.Rotation(a,3,'Z'))
ob(p.make('wall'))
p=P_(); p.tube('gold',[(2.5,0,1.65),(3.1,0,1.65),(3.3,0,1.45),(3.3,0,.5)],.07,14); p.tube('gold',[(2.5,0,-1.65),(3.1,0,-1.65),(3.3,0,-1.45),(3.3,0,-.5)],.07,14); ob(p.make('leads'))
WPT=resample([(2.5,0,1.65),(3.1,0,1.65),(3.3,0,1.45),(3.3,0,.0),(3.3,0,-1.45),(3.1,0,-1.65),(2.5,0,-1.65)],[1]*7,200)[0]; TK=Dots('trk',.10,14,3)
def sphere(mt,r): return ob(P_().lathe(mt,[(r*math.sin(a),-r*math.cos(a)) for a in np.linspace(0,pi,18)],28).make('b'))
rg=np.random.default_rng(12); N_=26; M0=rg.uniform((-2.0,-.9,-1.0),(2.0,1.6,1.25),(N_,3)); M1=[]
for q in M0:   # spread them out
    for _ in range(60):
        if all(np.linalg.norm(q-w)>.72 for w in M1) and np.linalg.norm(q-[0,0,-1.36])>.75: break
        q=rg.uniform((-2.1,-1.0,-1.0),(2.1,1.6,1.25))
    M1.append(q)
M1=np.array(M1); MO=[]
for q in M1: e=empty(tuple(q)); p=P_(); [p.lathe('mol',[(.155*math.sin(a),-.155*math.cos(a)) for a in np.linspace(0,pi,16)],24,Matrix.Translation((s*.115,0,0))) for s in(-1,1)]; ob(p.make('m'),par=e); MO.append(e)
def ion(pos):
    e=empty(); p=P_(); m='pos' if pos else 'neg'; p.lathe(m,[(.17*math.sin(a),-.17*math.cos(a)) for a in np.linspace(0,pi,18)],28); p.rbox('sgn',(0,-.165,0),(.17,.03,.042),.008,2); pos and p.rbox('sgn',(0,-.165,0),(.042,.03,.17),.008,2); ob(p.make('ion'),par=e); return e
IP=[ion(True) for _ in range(12)]; IN_=[ion(False) for _ in range(12)]; AS=Streaks('alp',26,.022); aq=np.random.default_rng(3).uniform(0,1,(26,4))
SO=[]; r=random.Random(8)
for k in range(9):
    e=empty(); p=P_(); 
    for i in range(9): R_=r.uniform(.12,.21); q=Matrix.Translation((r.gauss(0,.17),r.gauss(0,.14),r.gauss(0,.17))); p.lathe('soot',[(R_*math.sin(a),-R_*math.cos(a)) for a in np.linspace(0,pi,12)],16,q)
    ob(p.make('soot'),par=e); SO.append(e)
cam_=lambda c,r,az,el,lens,t=0,fs=None,a=1.,roll=0.: view(orbit(c,r,az,el)+hand(t,.14*a*r),c,lens,fs,r,roll)
def base(t): hide(IP+IN_+SO); hide([TK.o,TK.b]); [setattr(m,'location',V3(tuple(M1[i]+.10*np.array([math.sin(t*1.1+i),math.sin(t*.9+2*i),math.cos(t*1.3+i)])))) for i,m in enumerate(MO)]; [setattr(m,'rotation_euler',(t*.7+i,t*.5+2*i,i)) for i,m in enumerate(MO)]; hide(MO,False); AS.off()
def alpha(t,n=26,ln=2.6):
    q=aq; a=q[:,1]*2*pi; el=.35+1.15*q[:,2]; d=np.stack([np.cos(a)*np.cos(el),np.sin(a)*np.cos(el)*.8,np.sin(el)],1); f=(q[:,0]+t*1.25*(.8+.4*q[:,3]))%1; P=np.array([0,0,-1.32])+d*(f*ln*1.15)[:,None]; AS.o.hide_render=False; AS.set(P,d,.42,(f<.95)&(P[:,2]<1.45)&(np.arange(26)<n))
O=V3((0,.1,0))
def c1(t,x,u): base(t); alpha(t); q=smooth(u); cam_(V3((0,.1,-.55)).lerp(O,q),7.6+2.6*q,-.30+.30*q,.16,50,t)
ANIM['c1']=c1
HIT=[(0,17.45),(1,18.15),(2,18.75),(3,19.25),(4,19.7),(5,20.1)]
def c2(t,x,u):
    """one shot in close-up, then more: the ball hits a pair of air atoms and knocks it into + and -"""
    base(t); T=[V3((.55,-.75,.35)),V3((-.75,-.6,.75)),V3((.10,-.8,1.05)),V3((-1.25,-.5,.05)),V3((1.35,-.4,.95)),V3((1.0,-.6,-.35))]; hide(MO[:12]); S0=V3((0,0,-1.32)); P=[];V=[]
    for (i,h) in HIT:
        m=MO[i]; hide([m],t>=h); m.location=T[i]+V3((.03*math.sin(t*2+i),0,.03*math.cos(t*1.7+i))); m.rotation_euler=(.2,.3+i,.1)
        d=(T[i]-S0); L_=d.length; d.normalize(); s=(t-h)*6.5+L_; ok=0<s<L_+2.2; P.append(tuple(S0+d*s) if ok else (0,0,-99)); V.append(tuple(d))
        if t>=h: k=1-math.exp(-5*(t-h)); w=d.cross(V3((0,1,0))).normalized(); wob=.05*math.sin(t*2.2+i); a,b=IP[i],IN_[i]; hide([a,b],False); a.location=T[i]+w*(.12+.34*k)+V3((0,-.05,wob)); b.location=T[i]-w*(.12+.34*k)+V3((0,-.05,-wob)); z=min(1.12,bump(t,h,14,10)); a.scale=b.scale=(max(.2,z),)*3; a.rotation_euler=b.rotation_euler=(0,0,0)
    P+=[(0,0,-99)]*(26-len(P)); V+=[(0,0,1)]*(26-len(V)); AS.o.hide_render=False; AS.set(P,np.array(V),.42); q=smooth((t-18.3)/1.6); cam_(T[0].lerp(V3((.05,0,.15)),q),4.6+4.4*q,.12-.10*q,.06,50,t)
ANIM['c2']=c2
iq=np.random.default_rng(21).uniform(0,1,(24,4))
def ions(t,on,stick=0.):
    """charged pieces drift: + down to one plate, - up to the other"""
    for k in range(12):
        for e,s in((IP[k],-1),(IN_[k],1)):
            q=iq[k+(12 if s>0 else 0)]; f=(q[0]+t*.33*(.8+.4*q[3]))%1; x=-1.9+3.8*q[1]; y=-.75+1.2*q[2]; z=s*(-1.2+2.45*f); hide([e],False); e.scale=(min(1,f*8)*min(1,(1-f)*10),)*3; e.location=(x+.06*math.sin(t*2+k),y,z); e.rotation_euler=(0,0,0)
def wire(t,k):
    n=14; P=[]; 
    for i in range(n): f=((i/n+t*.30)%1); P.append(tuple(WPT[int(f*199)]) if i<n*k+.01 else (0,0,-99))
    TK.set(P); hide([TK.b],False)
def c3(t,x,u): base(t); hide(MO[:20]); alpha(t,14); ions(t,1); wire(t,1.); q=smooth(u); cam_(V3((.0+.55*q,.1,0)),9.6+1.6*q,-.05-.20*q,.08,50,t)
ANIM['c3']=c3
def d2(t,x,u):
    base(t); hide(MO); alpha(t,10,1.5); k=smooth((t-26.7)/2.0); ions(t,1)
    for i,e in enumerate(SO): f=smooth((x+.35-.13*i)/1.6); X=-3.6+(-1.75+3.4*((i*.382)%1)+3.6)*f; e.location=(X+.06*math.sin(t+i),-.85+.9*((i*.618)%1),-1.0+2.1*((i*.27+.1)%1)+.08*math.sin(t*1.3+i)); e.rotation_euler=(t*.4+i,t*.3,i); hide([e],False)
    # charged pieces get caught
    for j,e in enumerate(IP+IN_):
        c=26.9+2.3*((j*.618)%1)
        if t>c: s=SO[j%9]; w=smooth((t-c)/.45); a=j*2.399; off=V3((.30*math.cos(a),-.24,.30*math.sin(a))); e.location=e.location.lerp(s.location+off,w); e.scale=(.8,)*3
    wire(t,1-smooth((t-28.0)/1.9)); q=smooth(u); cam_(V3((.45,.1,0)),10.6-1.0*q,-.22+.25*q,.07,50,t)
ANIM['d2']=d2
