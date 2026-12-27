env('studio_small_03_1k',.7,1.0,*BG); EXPO=-.05; studio(.05,(0,0,.0),.42); os.environ['TMB']='30'; B=BSuit('pil',.012); act(B.P.a,0,(0,0,-1.62),0.,L=np.array([.5,-.1,-.7]),R=np.array([-.5,-.1,-.7]),feet=((.19,0),(-.19,0)),seed=2); B.show(True); B.set(); sm('g1',(.55,.82,.95),.03,alpha=.24,coat=1.); sm('g1e',(.45,.85,1.),.1,alpha=.85,emit=(.2,.7,1,.4)); sm('frg9',(.24,.25,.27),.3,.9); HM=[o for o in B.H.children if o.name.startswith('bvisor')]; hide(HM); C=np.array(B.hd)
def shell(R,mt,par=None):
    V=[];F=[]; n=26; h=18
    for r in(R,R+.006):
        for j in range(h+1):
            for i in range(n+1): a=(i/n-.5)*1.62; b=(j/h-.5)*1.02-.08; V.append((r*math.sin(a)*math.cos(b*.6),-r*math.cos(a)*math.cos(b*.6),r*math.sin(b)))
    k=(n+1)*(h+1); q=lambda f,i,j:f*k+j*(n+1)+i; p=P_(); p.add(V,[(q(0,i,j),q(0,i,j+1),q(0,i+1,j+1),q(0,i+1,j)) for i in range(n) for j in range(h)]+[(q(1,i,j),q(1,i+1,j),q(1,i+1,j+1),q(1,i,j+1)) for i in range(n) for j in range(h)],mt); rim=[(q(0,i,0),q(0,i+1,0),q(1,i+1,0),q(1,i,0)) for i in range(n)]+[(q(0,i,h),q(1,i,h),q(1,i+1,h),q(0,i+1,h)) for i in range(n)]+[(q(0,0,j),q(1,0,j),q(1,0,j+1),q(0,0,j+1)) for j in range(h)]+[(q(0,n,j),q(0,n,j+1),q(1,n,j+1),q(1,n,j)) for j in range(h)]; p.add(V,rim,'g1e',False); return ob(p.make('vs'))
S1_,S2_=shell(.215,'g1'),shell(.262,'g1'); [setattr(o,'location',C) for o in(S1_,S2_)]; v=np.random.default_rng(4).uniform(-1,1,(6,3))*.027; p=P_(); p.add([tuple(a) for a in v],[(0,1,2),(0,2,3),(0,3,4),(0,4,1),(5,2,1),(5,3,2),(5,4,3),(5,1,4)],'frg9',False); FR=ob(p.make('f')); D9=np.array([.20,-.97,.05]); D9/=np.linalg.norm(D9); CR=[]; r=random.Random(3); p=P_(); q1=C+D9*.2695
e1=np.cross(D9,[0,0,1.]); e1/=np.linalg.norm(e1); e2=np.cross(e1,D9)
for i in range(13): a=2*pi*i/13+r.uniform(-.2,.2); L=r.uniform(.025,.075); P=[q1+(e1*math.cos(a+.25*math.sin(k))+e2*math.sin(a+.25*math.sin(k)))*L*k/4-D9*(L*k/4)**2*1.9 for k in range(5)]; p.tube('wtx',P,[.0016]*4+[.0004],6)
for rr_ in(.012,.028): p.tube('wtx',[q1+(e1*math.cos(a)+e2*math.sin(a))*rr_*(1+.12*math.sin(5*a))-D9*rr_**2*1.9 for a in L_(0,2*pi,30)],.0010,6,False)
CRK=ob(p.make('crk')); HOLE=ob(P_().lathe('blk',[(0,.0),(.011,.0)],20).make('ho')); HOLE.location=q1+D9*.001; HOLE.rotation_mode='QUATERNION'; HOLE.rotation_quaternion=V3(D9).to_track_quat('Z','Y'); SK=Streaks('spk',90,.0011); rq=np.random.default_rng(5).normal(0,1,(90,4)); T0=171.35; L12=[text3(s,'wtx',.030,.002,None,(0,0,0),(pi/2,0,0),'LEFT') for s in('FRONT LAYER','SECOND LAYER')]
def f6(t,x,u):
    act(B.P.a,t,(0,0,-1.62),0.,L=np.array([.5,-.1,-.7]),R=np.array([-.5,-.1,-.7]),feet=((.19,0),(-.19,0)),seed=2,lk=(0,0)); B.set(); hide(HM); k=smooth((t-169.5)/.6); S2_.location=C+np.array([0,-.0*k,0]); y=t-T0; d=.62-(.35/ .45)*0-0*y
    if y<0: dist=.268+(-y)*1.1
    else: dist=max(.240,.268-.0105*y)
    FR.location=C+D9*dist; FR.rotation_euler=((9*y if y<0 else 2.2*min(y,2.9)),1,2); hide([CRK,HOLE],y<0); hide([FR],y<-1.2); D=(-0+D9)[None]*np.abs(rq[:,:1])*.9+e1[None]*rq[:,1:2]*.6+e2[None]*rq[:,2:3]*.6; SK.o.hide_render=False; SK.set(q1+D*max(0,y)*.5,D,.02,(y>0)&(rq[:,3]>-1+y*3.5))
    for j,(l,z,t0) in enumerate(((L12[0],.10,172.9),(L12[1],-.02,174.8))): s=max(0,min(1.1,bump(t,t0,10,7))); hide([l],s<.02); l.location=C+np.array([.235,-.12,z]); l.scale=(max(.01,s),)*3
    q=smooth(u); a=.95-.35*q; view(orbit(tuple(C),1.15-.22*q,a,.05)+hand(t,.6),V3(tuple(C+np.array([.13,-.08,.0]))),38)
ANIM['f6']=f6
