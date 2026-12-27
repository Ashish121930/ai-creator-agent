sm('blk',(.02,.02,.022),.45); sm('rub',(.012,.012,.013),.7); sm('spst',(.66,.67,.69),.28,1); sm('dsut',(.42,.028,.016),.62,nor='weave_n',ns=9,nst=.25,coat=.05); sm('wsut',(.030,.034,.045),.55,nor='weave_n',ns=9,nst=.2,coat=.1); sm('dblk',(.030,.032,.036),.6); sm('hyel',(.92,.55,.015),.28,coat=.7); sm('visr',(.45,.65,.75),.03,alpha=.16,coat=1.); sm('refl',(.80,.82,.84),.3,emit=(.5,.52,.55,.3)); sm('umbl',(.90,.42,.02),.5,coat=.2); sm('umb2',(.03,.16,.55),.5); sm('arr',(1.,.75,.05),.3,emit=(1,.7,.03,.7)); sm('ared',(.9,.04,.02),.3,emit=(1,.03,.01,.8)); sm('ablu',(.1,.6,1.),.3,emit=(.08,.6,1,1.3)); em('bub',(.62,.90,1.),1.3); em('hlit',(1,.96,.88),18.); sm('sred',(.62,.02,.012),.35,coat=.3)
BG=((.030,.110,.34),(.006,.018,.075)); L_=np.linspace
def arrow_(L=1.,r=.12,mt='arr'): return ob(P_().lathe(mt,[(0,L),(r*2.2,L-r*3.2),(r,L-r*3.2),(r,0),(0,0)],32).make('a'))
def studio(k=1.,c=(0,0,0),s=1.): a=s; return [area((c[0]+1.6*a,c[1]-3.0*a,c[2]+2.4*a),c,1.1*a,110*k*a*a,(1,.95,.88)),area((c[0]-2.4*a,c[1]-1.9*a,c[2]+.8*a),c,1.1*a,65*k*a*a,(.5,.72,1)),area((c[0]+.8*a,c[1]+2.5*a,c[2]+1.6*a),c,1.*a,60*k*a*a,(1,.8,.6))]
def rise(P,t,loc,rz=0.,arms=0.,seed=2,kick=1.,lk=(0,-.35),lean=0.,mor={}):
    s=math.sin; q=np.array(loc,float); C,S_=math.cos(rz),math.sin(rz); W=lambda x,y,z:q+np.array([C*x-S_*y,S_*x+C*y,z]); a=arms; act(P.a,t,loc,rz,L=W(.40-.14*a,-.10-.05*a,.98+.98*a+.03*s(t*3)),R=W(-.40+.14*a,-.10-.05*a,.98+.98*a+.03*s(t*3+1)),lean=lean+.03*s(t*2),feet=((.12,.03+.06*kick*s(t*4)),(-.12,.05-.06*kick*s(t*4))),lift=(.02,.05),lk=lk,seed=seed,lp=(.8,.5,-.3),rp=(-.8,.5,-.3),mor=mor)
class Diver:
    """a commercial diver: hot water suit, yellow helmet, bailout bottles, umbilical socket"""
    def __init__(s,name='pil',suit='dsut',helmet=True,scuba=False):
        s.P=P=Pax(name); s.mt=suit; s.sc=scuba; me=bpy.data.meshes.new('suit'); s.o=ob(me); m=s.o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=.0165; m.use_smooth_shade=True; q=s.o.modifiers.new('s','SMOOTH'); q.factor=.55; q.iterations=6; s.x=ob(bpy.data.meshes.new('trim')); s.cl=[p[0] for n,p in P.a.parts.items() if 'suit' in n or 'shoe' in n]; s.hair=[p[0] for n,p in P.a.parts.items() if n.startswith(('short','long','pony','afro'))]; s.H=empty(); s.B=empty(); s.helm=helmet
        p=P_(); R=.168; nv,nu=40,56; V=[];F=[]; cen=np.array([0,0,0.])
        for i in range(nv+1):
            th=pi*i/nv
            for k in range(nu): a=2*pi*k/nu; V.append((R*.95*math.sin(th)*math.sin(a),-R*1.06*math.sin(th)*math.cos(a),R*1.08*math.cos(th)))
        W=lambda f:sum((V3(V[i]) for i in f),V3())/4
        if not scuba:
            for i in range(nv):
                for k in range(nu):
                    f=(i*nu+k,(i+1)*nu+k,(i+1)*nu+(k+1)%nu,i*nu+(k+1)%nu); c=W(f); 
                    if (c.x/.098)**2+((c.z-.012)/.080)**2<1 and c.y<0: continue
                    if c.z<-.158: continue
                    F.append(f)
            p.add(V,F,'hyel'); ring=[(.100*math.cos(a),-R*1.06*math.sqrt(max(0,1-(.100*math.cos(a)/(R*.95))**2-((.012+.082*math.sin(a))/(R*1.08))**2))-.004,.012+.082*math.sin(a)) for a in L_(0,2*pi,48)]; p.tube('spst',ring,.0095,10,False); p.lathe('dblk',[(.150,-.165),(.160,-.150),(.160,-.120),(.150,-.115)],40); p.cushion('spst',(0,-.185,-.105),(.105,.07,.075),.03,None,.0,8); p.lathe('sred',[(0,0),(.030,0),(.030,.022),(0,.026)],20,Matrix.Translation((0,-.222,-.105))@Matrix.Rotation(pi/2,4,'X')); [p.lathe('spst',[(0,0),(.026,0),(.026,.035),(0,.04)],18,Matrix.Translation((sx*.158,-.015,-.03))@Matrix.Rotation(sx*pi/2,4,'Y')) for sx in(-1,1)]; p.tube('spst',[(-.09,.03,.17),(-.06,.02,.205),(.06,.02,.205),(.09,.03,.17)],.009,8); p.lathe('dblk',[(0,-.03),(.028,-.03),(.034,.03),(.030,.034)],20,Matrix.Translation((.115,-.10,.135))@Matrix.Rotation(pi/2+.05,4,'X')); p.lathe('hlit',[(0,.028),(.029,.030)],20,Matrix.Translation((.115,-.10,.135))@Matrix.Rotation(pi/2+.05,4,'X')); ob(p.make('helm'),par=s.H); g=P_(); G=[f for i in range(nv) for k in range(nu) for f in[(i*nu+k,(i+1)*nu+k,(i+1)*nu+(k+1)%nu,i*nu+(k+1)%nu)] if (W(f).x/.106)**2+((W(f).z-.012)/.088)**2<1 and W(f).y<0]; g.add(V,G,'visr'); ob(g.make('vis'),par=s.H)
        else:
            p.cushion('visr',(0,-.125,.030),(.150,.05,.075),.02,None,.01,10); p.tube('dblk',[(.078*math.cos(a)*(1-.0*abs(math.sin(a))),-.128+.03*abs(math.cos(a)),.030+.044*math.sin(a)) for a in L_(0,2*pi,36)],.010,10,False); p.tube('dblk',[(.10*math.sin(a)*1.06,-.105*math.cos(a)*1.15,.03) for a in L_(1.0,2*pi-1.0,30)],.008,8); p.cushion('dblk',(0,-.135,-.050),(.055,.05,.045),.015,None,0,8); ob(p.make('mask'),par=s.H)
        b=P_(); 
        for sx in((-1,1) if not scuba else(0,)): b.lathe('hyel' if not scuba else 'spst',[(0,-.27),(.055,-.26),(.072,-.22),(.072,.18),(.05,.24),(.02,.26),(.02,.30),(0,.30)],28,Matrix.Translation((sx*.082,.20,.0)))
        b.rbox('dblk',(0,.115,.02),(.24,.05,.46),.02,2); ob(b.make('pack'),par=s.B); s.set0=False
    def show(s,v,helmet=None): 
        s.on=v; hide(s.P.a.objs,not v); hide([s.o,s.x,s.H,s.B],not v); hide(s.cl,True)
        if helmet is not None: s.helm=helmet
        hide([s.H],not(v and s.helm)); hide(s.hair,not(v and(not s.helm or s.sc)))
    def set(s,f=1.):
        a=s.P.a; J=lambda b:np.array(a.Pw[a.I[b]],float); p=P_(); M=s.mt; H,S1,N=J('Hips'),J('Spine1'),J('Neck'); up=(N-H)/np.linalg.norm(N-H); p.tube(M,resample([H-up*.07,H+(S1-H)*.35,S1,N+(S1-N)*.12,N+up*.035],[1]*5,18)[0],list(np.interp(L_(0,1,18),[0,.3,.62,.86,1],np.array([.155,.160,.175,.145,.095])*f)),22)
        for sd in('Left','Right'):
            U,L,F,T=J(sd+'UpLeg'),J(sd+'Leg'),J(sd+'Foot'),J(sd+'ToeBase'); p.tube(M,resample([U+(H-U)*.35+up*.02,U+(L-U)*.35,L,L+(F-L)*.5,F+(L-F)*.08],[1]*5,20)[0],list(np.interp(L_(0,1,20),[0,.3,.55,.8,1],np.array([.115,.105,.080,.078,.068])*f)),18); A_,E,W,G=J(sd+'Arm'),J(sd+'ForeArm'),J(sd+'Hand'),J(sd+'HandFinger1'); p.tube(M,resample([A_+(N-A_)*.45-up*.03,A_,E,E+(W-E)*.5,W],[1]*5,20)[0],list(np.interp(L_(0,1,20),[0,.25,.5,.8,1],np.array([.085,.085,.066,.060,.048])*f)),16)
        old=s.o.data; s.o.data=p.make('suit'); bpy.data.meshes.remove(old); p=P_(); R=a.R[a.I['Spine1']].astype(float); fw=R@np.array([0,-1.,0]); sd_=R@np.array([1.,0,0]); 
        for sd in('Left','Right'):
            L,F,T=J(sd+'Leg'),J(sd+'Foot'),J(sd+'ToeBase'); d=T-F; d/=np.linalg.norm(d)+1e-6
            if s.sc: p.tube('hyel',[F-d*.05,F+d*.10,T+d*.02],[.060,.062,.055],14); q=T+d*.02; w=sd_*.10; n=np.cross(w,d); n/=np.linalg.norm(n); p.add([tuple(q-w*.55+n*o) for o in(-.01,.01)]+[tuple(q+w*.55+n*o) for o in(-.01,.01)]+[tuple(q+d*.42-w*1.05+n*o) for o in(-.004,.004)]+[tuple(q+d*.42+w*1.05+n*o) for o in(-.004,.004)],[(0,2,6,4),(1,5,7,3),(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6)],'hyel',False)
            else: p.tube('dblk',resample([F-d*.055+[0,0,-.02],F+d*.03,T,T+d*.085],[1]*4,14)[0],list(np.interp(L_(0,1,14),[0,.3,.7,1],[.052,.064,.060,.034])),16); u=(L-F)/np.linalg.norm(L-F); p.tube('dblk',[F,F+u*.13],[.066,.070],16)
            E,W,G=J(sd+'ForeArm'),J(sd+'Hand'),J(sd+'HandFinger1'); d=G-W; d/=np.linalg.norm(d)+1e-6; p.tube('dblk',[W-d*.05,W,W+d*.08,W+d*.17,W+d*.20],[.050,.050,.058,.044,.024],14); u=(W-E)/np.linalg.norm(W-E); c=E+u*np.linalg.norm(W-E)*.66; not s.sc and p.tube('refl',[c,c+u*.03],[.063*f]*2,18,False)
        if not s.sc:
            for sx in(-1,1): q=[N+sd_*sx*.085-up*.045+fw*.105,S1+sd_*sx*.085+fw*.178,H+(S1-H)*.35+sd_*sx*.085+fw*.166,H+sd_*sx*.09+fw*.150]; p.tube('dblk',resample(q,[1]*4,16)[0],.014,8)
            c=H+(S1-H)*.42; p.tube('dblk',[c+(fw*math.cos(k)*.172+sd_*math.sin(k)*.172)*f for k in L_(0,2*pi,30)],.018,8,False); p.cushion('spst',tuple(S1+fw*.185),(.05,.05,.05),.01,None,0,4)
        old=s.x.data; s.x.data=p.make('trim'); bpy.data.meshes.remove(old); Rh=a.R[a.I['Head']].astype(float); c=J('Head')+Rh@np.array([0,-.030,.075 if not s.sc else .055]); s.H.matrix_world=Matrix.Translation(Vector(c))@Matrix(Rh.tolist()).to_4x4(); s.B.matrix_world=Matrix.Translation(Vector(S1+up*.02))@Matrix(R.tolist()).to_4x4(); s.sock=S1-fw*.13+sd_*.13+up*.05; s.c=S1; s.fw=fw; s.hd=c
def curve_(o,P,n): o.set(resample(P,[1]*len(P),n)[0])
def swim(P,t,c,yaw=0.,pitch=0.,L=None,R=None,legs=0.,lk=(0,0),seed=2,mor={},spread=.0,bend=0.):
    """body floating at c, pitched forward by pitch (0 upright, pi/2 flat, face down)"""
    a=P.a; k=a.k; G=a.rest(); B=Rx(pitch); 
    for b in('Hips','LHipJoint','RHipJoint'): G[b]=B.copy()
    G['LowerBack']=Rx(pitch-bend*.2); G['Spine']=Rx(pitch-bend*.4); G['Spine1']=Rx(pitch-bend*.6)@Rz(.04*math.sin(t*1.3))
    for b in a.bones:
        if b.startswith(('LeftSh','RightSh','Neck','Head')): G[b]=G['Spine1'].copy()
    root=np.zeros(3)
    for sd,l,s in(('Left','LL',1),('Right','RL',-1)): kick=legs*math.sin(t*3.2+(0 if s>0 else pi)); tg=B@np.array([s*(.11+spread)*k,(.06+.24*kick+.10)*k,-(.80-.05*abs(kick))*k]); a.ik(G,root,l,tg,tuple(B@np.array([s*.2,-1,0]))); G[sd+'Foot']=Rx(pitch+.55); G[sd+'ToeBase']=G[sd+'Foot']
    Pk=a.fk(G,root); Q=Rz(-yaw)
    for sd,l,W,s in(('Left','LA',L,1),('Right','RA',R,-1)):
        w=Pk[a.I['Spine1']]+B@np.array([s*.30*k,-.30*k,-.10*k+.03*math.sin(t*1.7+s)]) if W is None else Q@(np.asarray(W,float)-np.asarray(c,float)); a.ik(G,root,l,w,tuple(B@np.array([s*.8,.5,-.5]))); a.hand(G,sd[0],G[sd+'ForeArm'])
    look(G,*lk); a.zfloor=-99; a.apply(G,root,c,yaw,{'blink':blinkf(t,seed+3),**mor},(0,0)); return a.Pw
