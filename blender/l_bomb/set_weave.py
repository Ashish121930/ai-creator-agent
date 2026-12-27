"""pieces of metal caught in woven fibre"""
env('studio_small_03_1k',.75,1.0,*BG); EXPO=-.1; area((.12,-.40,.35),(0,0,0),.2,3.0,(1,.95,.88)); area((-.38,-.25,.12),(0,0,0),.2,2.0,(.5,.72,1)); area((.1,.35,.25),(0,0,0),.2,1.6,(1,.8,.6))
sm('yn1',(.92,.62,.09),.5,nor='brushed_n',ns=60,nst=.5,sheen=.3); sm('yn2',(.74,.43,.04),.5,nor='brushed_n',ns=60,nst=.5,sheen=.3); sm('ynh',(1.,.22,.02),.45,emit=(1,.14,.01,.35)); sm('frg9',(.24,.25,.27),.3,.9); N=44; SP=.0042; HW=N*SP/2; TB=[]; m=150; HITS=[(-.028,.018,152.6),(.034,-.016,153.2),(.004,.040,153.75)]
for fam in(0,1):
    for i in range(N): c=(i-N/2+.5)*SP; TB.append((Tube('ynh' if min(abs(c-(h[1] if fam==0 else h[0])) for h in HITS)<.0052 else('yn1' if fam else 'yn2'),.00185,m),fam,i,c))
s_=np.linspace(-HW*1.02,HW*1.02,m); FRG=[]; g=np.random.default_rng(4)
for i in range(3): v=g.uniform(-1,1,(6,3)); v/=np.linalg.norm(v,axis=1)[:,None]; v*=.0085; p=P_(); p.add([tuple(a) for a in v],[(0,1,2),(0,2,3),(0,3,4),(0,4,1),(5,2,1),(5,3,2),(5,4,3),(5,1,4)],'frg9',False); FRG.append(ob(p.make('f')))
def cloth(t,deps):
    def surf(x,z):
        d=.0012*np.sin(40*x+t*1.5)+.0012*np.sin(33*z+t)
        for (hx,hz,_),dd in zip(HITS,deps): r=np.hypot(x-hx,z-hz); d=d+dd*np.exp(-(np.maximum(0,r-.004)/.0145)**1.25)
        return d
    for o,fam,i,c in TB: w=.00125*np.cos(pi*(s_/SP+.5*N-.5+i+fam)); X_,Z_=(s_,np.full(m,c)) if fam==0 else(np.full(m,c),s_); o.set(np.stack([X_,surf(X_,Z_)+w,Z_],1))
    return surf
def f2(t,x,u): cloth(t,(0,0,0)); hide(FRG); q=smooth(u); view(orbit((0,0,0),.34-.13*q,-.75+.55*q,.45-.12*q)+hand(t,.05),V3((0,.0,0)),42)
ANIM['f2']=f2
def f3(t,x,u):
    dp=[0 if t<h[2] else .024*(1-math.exp(-5*(t-h[2])))*(1-.12*math.sin(22*(t-h[2]))*math.exp(-4*(t-h[2]))) for h in HITS]; cloth(t,dp); hide(FRG,False)
    for i,(o,h) in enumerate(zip(FRG,HITS)): y=t-h[2]; o.location=(h[0],-.0085+(y*.22 if y<0 else dp[i]),h[1]); o.rotation_euler=((8*y if y<0 else 0)+i,i*2,i)
    q=smooth(u); view(orbit((0,.008,.005),.235-.03*q,.55-.40*q,.32)+hand(t,.05),V3((0,.006,.004)),42)
ANIM['f3']=f3
