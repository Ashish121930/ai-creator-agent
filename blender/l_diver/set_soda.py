env('studio_small_03_1k',.75,1.0,*BG); EXPO=-.15; os.environ['TMB']='30'; studio(.055,(0,0,.13),.28)
sm('btl',(.75,.88,.92),.03,alpha=.14,coat=1.); sm('cola',(.13,.032,.008),.10,coat=1.,emit=(.35,.07,.01,.10)); sm('labl',(.62,.03,.02),.4,coat=.3); sm('labw',(.82,.80,.76),.5); sm('capr',(.70,.05,.03),.35,coat=.3); sm('foam',(.90,.80,.66),.7,emit=(.6,.45,.3,.12)); em('fiz',(1,.88,.66),1.3); em('gdot',(.45,.92,1.),1.8)
OUT=[(0,.0),(.026,0),(.033,.006),(.034,.03),(.031,.06),(.034,.10),(.034,.145),(.028,.180),(.016,.215),(.0125,.235),(.0125,.252)]; IN=[(r-.0016,z) for r,z in OUT[1:]]
def fine(P,n=70): a,_=resample([(r,z,0) for r,z in P],[1]*len(P),n); return [(max(0,float(q[0])),float(q[1])) for q in a]
BT=empty(); p=P_(); p.lathe('btl',fine(OUT),72); p.lathe('btl',[(.0125,.246),(.0148,.247),(.0148,.250),(.0125,.251)],48); ob(p.make('bottle'),par=BT); Q=fine([(0,.0022)]+[(r,z+.0015) for r,z in IN[:7]]+[(.0145,.213)],60); p=P_(); p.lathe('cola',Q+[(0,Q[-1][1])],64); ob(p.make('liq'),par=BT); p=P_(); p.lathe('labl',[(.0345,.066),(.0349,.068),(.0349,.112),(.0345,.114)],64); p.lathe('labw',[(.0351,.080),(.0351,.099)],64); ob(p.make('lab'),par=BT); tx=[]
for i,ch in enumerate('SODA'): a=(i-1.5)*.36; c=text3(ch,'labl',.016,.0004,BT,(.0353*math.sin(a),-.0353*math.cos(a),.0893),(pi/2,0,a)); tx.append(c)
CP=empty(par=BT); p=P_(); p.lathe('capr',[(0,.262),(.0150,.262),(.0158,.260),(.0158,.242),(.0145,.242)],48); [p.rbox('capr',(.0160*math.cos(a),.0160*math.sin(a),.251),(.0011,.0011,.017),0,1) for a in L_(0,2*pi,37)[:36]]; ob(p.make('cap'),par=CP)
FZ_=Dots('fiz',.0011,900,1); q9=np.random.default_rng(3).uniform(0,1,(900,5)); JT=Streaks('fiz',700,.0011); FM=[ob(P_().lathe('foam',[(math.sin(q),-math.cos(q)) for q in L_(0,pi,10)],12).make('fm')) for _ in range(46)]; fr_=np.random.default_rng(5).uniform(0,1,(46,4)); FLOOR=ob(P_().lathe('blk',[(0,-.004),(.09,-.004),(.092,-.002),(.09,0),(0,0)],64).make('ped')); BW=[ob(P_().rbox('labw',(0,0,0),(.0,.0,.0),0,1).make('n'))]; hide(BW)
def rad(z): return float(np.interp(z,[a[1] for a in Q],[a[0] for a in Q]))
def fizz(t,k,speed=.10,bot=.004,top=.205):
    n=int(900*k); z=bot+(top-bot)*((q9[:,0]+t*speed*(.5+q9[:,1]))%1); R=np.interp(z,[a[1] for a in Q],[a[0] for a in Q])+.0001; a=q9[:,2]*2*pi; r=R*np.sqrt(q9[:,3]); r=R; P=np.stack([r*np.cos(a)+.0006*np.sin(t*9+q9[:,2]*30),r*np.sin(a),z],1); P[n:]=(0,0,-9); FZ_.set(P)
def foam(t,k):
    for i,o in enumerate(FM): f=min(1,max(0,k*1.6-fr_[i,3]*.6)); hide([o],f<.02); z=.215+.037*fr_[i,0]; a=fr_[i,1]*2*pi; o.location=(.008*math.cos(a)*(1+1.*(z>.235)),.008*math.sin(a),z+.004*math.sin(t*7+i)); o.scale=((.0055+.003*fr_[i,2])*f+.0001,)*3
def cu(a,b,lens,t,amp=.3): view(V3(a)+hand(t,amp),V3(b),lens)
def c3(t,x,u):
    b=53.05; y=t-b; j=.0012*math.sin(t*70)*smooth((t-52.2)/.7)*(y<0); BT.location=(j,0,0); BT.rotation_euler=(0,0,-.5+.5*smooth(x/2)); CP.location=(0,0,0) if y<0 else (.10*y,.05*y,.55*y-1.6*y*y); CP.rotation_euler=(0,0,0) if y<0 else (9*y,6*y,0); fizz(t,.14+.10*smooth((t-51.9)/1.)+.75*smooth(y/.25),.10+.9*smooth(y/.3)); foam(t,smooth(y/.25))
    if y>0: f=((q9[:700,0]*1.+t*1.7)%1); f=np.minimum(f,f*0+min(1,y*3)); sp=.62+.5*q9[:700,1]; an=q9[:700,2]*2*pi; h=.11*q9[:700,3]; T=.42*f; V=np.stack([np.cos(an)*h,np.sin(an)*h,sp*1.05],1); P=np.array([0,0,.25])+V*T[:,None]+np.array([0,0,-1.6])*(T**2)[:,None]; JT.o.hide_render=False; JT.set(P,V+np.array([0,0,-3.2])*T[:,None],.020)
    else: JT.off()
    q=smooth(u); cu((.16-.16*q,-.72-.06*q,.17+.05*smooth(y/.6)),(0,0,.145+.075*smooth(y/.6)),41,t)
ANIM['c3']=c3
def k5(t,x,u): JT.off(); foam(t,0); BT.location=(0,0,0); CP.location=(0,0,0); CP.rotation_euler=(0,0,0); BT.rotation_euler=(0,0,.35-.35*smooth(u)); fizz(t,.42,.12); cu((-.10+.08*u,-.62,.16),(0,0,.135),42,t)
ANIM['k5']=k5
def l5(t,x,u): JT.off(); foam(t,0); k=smooth((t-346.6)/2.); BT.location=(0,0,0); BT.rotation_euler=(0,0,-.3+.3*smooth(u)); o=smooth((t-346.55)/.8); CP.location=(.045*o,-.02*o,-.03*smooth((o-.5)*2)+.018*math.sin(pi*o)); CP.rotation_euler=(0,0,6*o); CP.location=(.060*o,-.020*o,.02*math.sin(pi*o)-.242*smooth((t-346.9)/.5)); fizz(t,.34*(1-k)+.006,.10); cu((.12-.10*u,-.66,.17),(.012,0,.130),41,t)
ANIM['l5']=l5
