sm('blk',(.02,.02,.022),.45); sm('rub',(.012,.012,.013),.7); sm('spst',(.72,.73,.75),.28,1); sm('osuit',(.95,.20,.012),.50,nor='weave_n',ns=9,nst=.16,coat=.12); sm('odark',(.08,.085,.09),.6); sm('hood9',(.55,.75,.85),.03,alpha=.20,coat=1.,emit=(.1,.25,.35,.12)); sm('refl',(.80,.82,.84),.3,emit=(.5,.52,.55,.25)); sm('arr',(1.,.75,.05),.3,emit=(1,.7,.03,.7)); sm('ared',(.9,.04,.02),.3,emit=(1,.03,.01,.8)); em('bub',(.62,.90,1.),1.3); em('spray',(.80,.93,1.),1.2)
class Suit:
    """a man inside a puffy one-piece escape suit with a clear hood; rebuilt every frame from his joints"""
    def __init__(s,P,scale=1.):
        s.P=P; me=bpy.data.meshes.new('suit'); s.o=ob(me); m=s.o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=.0155; m.use_smooth_shade=True; q=s.o.modifiers.new('s','SMOOTH'); q.factor=.55; q.iterations=7; s.x=ob(bpy.data.meshes.new('trim')); p=P_(); th=np.linspace(0,pi,30); p.lathe('hood9',[(.185*math.sin(a),-.215*math.cos(a)) for a in th if a>.62],40); s.h=ob(p.make('hood')); p=P_(); p.tube('odark',[(.118*math.cos(a),.118*math.sin(a),-.172) for a in np.linspace(0,2*pi,36)],.018,10,False); s.rim=ob(p.make('rim')); s.on=True
        for n,pp in P.a.parts.items():
            if 'suit' in n or 'shoe' in n: s.cl=getattr(s,'cl',[])+[pp[0]]
    def show(s,v): s.on=v; hide([s.o,s.x,s.h,s.rim],not v); hide(s.cl,v)
    def set(s,puff=1.,vis=True):
        if not s.on: return
        a=s.P.a; k=a.k; J=lambda b:np.array(a.Pw[a.I[b]],float); hide(s.cl); p=P_(); f=puff
        ball=lambda c,r,sc=(1,1,1):p.lathe('osuit',[(r*math.sin(q),-r*math.cos(q)) for q in np.linspace(0,pi,14)],20,Matrix.Translation(c)@Matrix.Diagonal((*sc,1)))
        H,S1,N=J('Hips'),J('Spine1'),J('Neck'); p.tube('osuit',resample([H+[0,0,-.07],H+(S1-H)*.35,S1,N+(S1-N)*.12,N+[0,0,.045]],[1]*5,18)[0],list(np.interp(np.linspace(0,1,18),[0,.3,.62,.86,1],np.array([.165,.175,.185,.15,.108])*f)),22)
        for sd in('Left','Right'):
            U,L,F,T=J(sd+'UpLeg'),J(sd+'Leg'),J(sd+'Foot'),J(sd+'ToeBase'); p.tube('osuit',resample([U+(H-U)*.35+[0,0,.02],U+(L-U)*.35,L,L+(F-L)*.5,F+(L-F)*.10],[1]*5,20)[0],list(np.interp(np.linspace(0,1,20),[0,.3,.55,.8,1],np.array([.125,.118,.092,.090,.080])*f)),18); d=(T-F); d=d/(np.linalg.norm(d)+1e-6); p.tube('osuit',[F-d*.04,F+d*.10,T+d*.05],[.072,.070,.055],16)
            A_,E,W,G=J(sd+'Arm'),J(sd+'ForeArm'),J(sd+'Hand'),J(sd+'HandFinger1'); p.tube('osuit',resample([A_+(N-A_)*.45+[0,0,-.03],A_,E,E+(W-E)*.5,W],[1]*5,20)[0],list(np.interp(np.linspace(0,1,20),[0,.25,.5,.8,1],np.array([.090,.092,.072,.066,.056])*f)),16); d=G-W; d=d/(np.linalg.norm(d)+1e-6); p.tube('osuit',[W,W+d*.08,W+d*.17],[.055,.062,.034],14)
        old=s.o.data; s.o.data=p.make('suit'); bpy.data.meshes.remove(old); p=P_()
        for sd in('Left','Right'):
            E,W=J(sd+'ForeArm'),J(sd+'Hand'); d=(W-E)/np.linalg.norm(W-E); c=E+d*np.linalg.norm(W-E)*.72; p.tube('refl',[c,c+d*.035],[.0695*f]*2,20,False); L,F=J(sd+'Leg'),J(sd+'Foot'); d=(F-L)/np.linalg.norm(F-L); c=L+d*np.linalg.norm(F-L)*.55; p.tube('refl',[c,c+d*.04],[.0935*f]*2,20,False)
        fw=np.array(a.R[a.I['Spine1']],float)@np.array([0,-1.,0]); up=(N-H)/np.linalg.norm(N-H); c0=H+(N-H)*.05; p.tube('odark',[H+(N-H)*q+fw*(.176 if q<.65 else .176-.30*(q-.65))*f for q in np.linspace(.12,.92,14)],.007,6)
        old=s.x.data; s.x.data=p.make('trim'); bpy.data.meshes.remove(old); R=a.R[a.I['Head']].astype(float); c=J('Head')+R@np.array([0,-.030,.085]); M=Matrix.Translation(Vector(c))@Matrix(R.tolist()).to_4x4(); s.h.matrix_world=M; s.rim.matrix_world=M
def arrow_(L=1.,r=.12,mt='arr'): return ob(P_().lathe(mt,[(0,L),(r*2.2,L-r*3.2),(r,L-r*3.2),(r,0),(0,0)],32).make('a'))
def rise(P,t,loc,rz=0.,arms=0.,seed=2,kick=1.,lk=(0,-.35),lean=0.,mor={}):
    """floating straight up; arms: 0 by the sides, 1 above the head"""
    s=math.sin; q=np.array(loc,float); C,S_=math.cos(rz),math.sin(rz); W=lambda x,y,z:q+np.array([C*x-S_*y,S_*x+C*y,z]); a=arms; act(P.a,t,loc,rz,L=W(.40-.14*a,-.10-.05*a,.98+.98*a+.03*s(t*3)),R=W(-.40+.14*a,-.10-.05*a,.98+.98*a+.03*s(t*3+1)),lean=lean+.03*s(t*2),feet=((.12,.03+.06*kick*s(t*4)),(-.12,.05-.06*kick*s(t*4))),lift=(.02,.05),lk=lk,seed=seed,lp=(.8,.5,-.3),rp=(-.8,.5,-.3),mor=mor)
