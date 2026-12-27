env('studio_small_03_1k',.7,1.0,*BG); EXPO=-.1; area((.7,-1.0,.6),(0,0,0),.4,9,(1,.95,.88)); area((-.8,-.7,.2),(0,0,0),.4,6,(.5,.72,1)); area((.3,.9,.5),(0,0,0),.4,6,(1,.8,.6)); os.environ['TMB']='24'
sm('skx',(.20,.50,.95),.35,emit=(.05,.22,.7,.30)); KF=mix_fade(MT['skx']); KF.default_value=.10; sm('bone',(.80,.74,.62),.5,nor='leather_n',ns=3,nst=.25); sm('cart',(.55,.72,.80),.3,coat=.5); sm('ves',(.62,.03,.03),.35,alpha=.42,coat=.5,emit=(.5,.01,.01,.25)); em('bubn',(.75,.95,1.),1.8)
TH=[(.02,.03,.40),(.015,.02,.26),(.005,.0,.12),(0,-.01,.02),(0,.0,-.08),(.0,.035,-.20),(.0,.04,-.40)]; ob(P_().tube('skx',resample(TH,[1]*7,60)[0],list(np.interp(np.linspace(0,6,60),range(7),[.105,.095,.080,.070,.068,.072,.052])),48).make('skin')); sph_=lambda p,m,c,r:p.lathe(m,[(math.sin(q),-math.cos(q)) for q in np.linspace(0,pi,18)],24,Matrix.Translation(c)@Matrix.Diagonal((*r,1)))
def blob(fn,nm):
    p=P_(); fn(p); o=ob(p.make(nm)); m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=.0032; m.use_smooth_shade=True; s=o.modifiers.new('s','SMOOTH'); s.factor=.6; s.iterations=8; return o
blob(lambda p:(p.tube('bone',resample([(.02,.03,.42),(.012,.015,.20),(.0,.005,.07)],[1]*3,24)[0],[.017]*16+list(np.linspace(.018,.030,8)),20),sph_(p,'bone',(-.024,.008,.038),(.026,.032,.030)),sph_(p,'bone',(.024,.008,.038),(.026,.032,.030))),'fem')
blob(lambda p:(p.tube('bone',resample([(0,.005,-.040),(0,.014,-.12),(0,.030,-.42)],[1]*3,24)[0],list(np.linspace(.034,.017,9))+[.0155]*15,20),sph_(p,'bone',(-.022,.006,-.026),(.026,.028,.016)),sph_(p,'bone',(.022,.006,-.026),(.026,.028,.016))),'tib'); blob(lambda p:sph_(p,'bone',(0,-.044,.030),(.022,.011,.026)),'pat'); blob(lambda p:(p.tube('bone',[(.040,.022,-.06),(.044,.045,-.42)],[.012,.008],14)),'fib'); p=P_(); [p.tube('cart',[(s*.022+.019*math.cos(a),.006+.021*math.sin(a),-.004) for a in np.linspace(0,2*pi,30)],.0055,10,False) for s in(-1,1)]; ob(p.make('men'))
VP=[resample(P,[1]*len(P),200)[0] for P in([(.045,-.028,.40),(.050,-.032,.22),(.052,-.045,.10),(.046,-.052,.02),(.048,-.046,-.10),(.040,-.030,-.40)],[(-.055,-.010,.40),(-.052,-.026,.22),(-.050,-.045,.10),(-.050,-.050,.0),(-.046,-.044,-.12),(-.038,-.022,-.40)])]; p=P_(); [p.tube('ves',V,.0085,16) for V in VP]; ob(p.make('vess'))
BN=[ob(P_().lathe('bubn',[(math.sin(q),-math.cos(q)) for q in np.linspace(0,pi,14)],18).make('b')) for _ in range(64)]; bq=np.random.default_rng(3).uniform(0,1,(64,5)); JB=np.random.default_rng(5).normal(0,1,(64,3)); GP=point((0,-.10,.01),0,(1,.10,.04),.06); LB=[q for q in MT['skx'].node_tree.nodes if q.type=='BSDF_PRINCIPLED'][0]
def d3(t,x,u):
    g=smooth((x-.35)/2.2)
    for i,o in enumerate(BN):
        if i<40: V=VP[i%2]; k=int((((bq[i,0]-t*.10)%1))*199); c=V[k]+np.array([.003*math.sin(t*7+i),-.0045,0]); s=(.0014+.0060*g*(.4+.6*bq[i,1]))
        else: c=np.array([0,-.018,.006])+JB[i]*np.array([.024,.012,.011]); s=.0085*smooth((x-.9-.05*(i-40))/.8)*(.4+.6*bq[i,1])
        hide([o],s<.0004); o.location=c; o.scale=(s*(1+.08*math.sin(t*8+i)),)*3
    GP.data.energy=1.5*g*(.7+.3*math.sin(t*8)); q=smooth(u); view(orbit((0,0,.01),1.05-.32*q,-.55+.45*q,.05)+hand(t,.6),V3((0,0,.01)),44)
ANIM['d3']=d3
