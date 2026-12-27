sm('blk',(.02,.02,.022),.45); sm('rub',(.012,.012,.013),.7); sm('spst',(.72,.73,.75),.28,1); sm('copp',(.62,.26,.10),.26,1); sm('lead',(.30,.31,.33),.45,.8); sm('bras',(.72,.48,.16),.25,1); sm('kev',(.90,.62,.10),.62,nor='weave_n',ns=26,nst=.8,sheen=.3); sm('kev2',(.72,.44,.045),.62,nor='weave_n',ns=26,nst=.8,sheen=.3); sm('vcar',(.022,.024,.029),.80,nor='weave_n',ns=30,nst=.6,sheen=.2); sm('vstr',(.015,.017,.022),.8); sm('clay',(.42,.36,.31),.7); sm('wood9',(.36,.20,.10),.45,coat=.4); sm('arr',(1.,.75,.05),.3,emit=(1,.7,.03,.7)); em('redem',(1,.03,.015),2.2); em('spk',(1,.62,.18),9.); em('flash',(1,.72,.35),24.); sm('sred',(.70,.015,.01),.3,coat=.4); sm('swht',(.80,.80,.79),.4)
STU=lambda k=1.:(area((1.8,-3.4,3.0),(0,0,1.1),1.2,130*k,(1,.95,.88)),area((-2.6,-2.2,1.6),(0,0,1.1),1.2,80*k,(.5,.72,1)),area((.8,2.6,2.6),(0,0,1.1),1.1,75*k,(1,.8,.6)))
BG=((.030,.110,.34),(.006,.018,.075))
def prof(k):
    """pistol bullet: k 0 fresh .. 1 squashed to a mushroom. radius 1 = 4.5 mm; nose at x=0, body toward -x"""
    a=[(0,0),(.35,-.10),(.65,-.42),(.88,-.95),(1.,-1.7),(1.,-3.0),(.95,-3.25),(0,-3.25)]; b=[(0,.02),(.9,-.02),(1.7,-.12),(2.05,-.40),(1.65,-.62),(1.02,-.72),(.92,-1.15),(0,-1.15)]; return [(p[0]*(1-k)+q[0]*k,p[1]*(1-k)+q[1]*k) for p,q in zip(a,b)]
class Bullet:
    def __init__(s,sc,rifle=False,par=None): s.sc=sc; s.r=rifle; s.o=ob(bpy.data.meshes.new('bul'),par=par); s.k=None; s.set(0)
    def set(s,k):
        if s.k is not None and abs(k-s.k)<1e-4: return
        s.k=k; p=P_(); sc=s.sc; pr=[(0,0),(.10,-.25),(.34,-1.2),(.58,-2.6),(.62,-4.6),(.52,-5.4),(0,-5.4)] if s.r else prof(k); R=np.array([(r*sc,z*sc) for r,z in pr]); R,_=resample(np.c_[R,R[:,0]*0],R[:,0]*0+1,46) if not s.r else resample(np.c_[R,R[:,0]*0],R[:,0]*0+1,46); R=[(max(0,float(a)),float(b)) for a,b in R[:,:2]]; R[0]=(0,R[0][1]); R[-1]=(0,R[-1][1]); p.lathe('copp',R[::-1],40); old=s.o.data; s.o.data=p.make('bul'); bpy.data.meshes.remove(old)
def ball_(p,mt,c,r,n=20): return p.lathe(mt,[(r*math.sin(q),-r*math.cos(q)) for q in np.linspace(0,pi,n)],n+8,Matrix.Translation(c))
class Vest:
    """a soft vest cut from the wearer's own shirt surface, so it always fits"""
    def __init__(s,P,mt='vcar',th=.026,strap=True,full=False):
        s.P=P; a=P.a; n=[k for k in a.parts if 'suit' in k][0]; s.p=a.parts[n]; V=s.p[1]; me=s.p[0].data; zH=a.h('Hips')[2]; zN=a.h('Neck')[2]; xA=abs(a.h('LeftArm')[0]); w=s.p[3]; wi=s.p[2]; arm=[a.I[b] for b in a.bones if ('Arm' in b or 'Hand' in b or 'Shoulder' in b and False)]; aw=np.isin(wi,arm).astype(float)*w; aw=aw.sum(1); ok=(V[:,2]>zH+.045*a.k)&(V[:,2]<zN-.030*a.k)&(aw<.28)&~((V[:,2]>zN-.115*a.k)&(np.abs(V[:,0])<.052*a.k)); ok=((V[:,2]>zH+.04*a.k)&(aw<.80)) if full else ok; F=[tuple(f.vertices) for f in me.polygons]; F=[f for f in F if all(ok[i] for i in f)]; used=sorted({i for f in F for i in f}); ix={u:i for i,u in enumerate(used)}; s.u=np.array(used); m=bpy.data.meshes.new('vest'); m.from_pydata([tuple(V[i]) for i in used],[],[tuple(ix[i] for i in f) for f in F]); m.polygons.foreach_set('use_smooth',[True]*len(m.polygons)); m.materials.append(MT[mt]); s.o=ob(m); q=s.o.modifiers.new('l','LAPLACIANSMOOTH') if False else s.o.modifiers.new('sm','SMOOTH'); q.factor=.5; q.iterations=10; d=s.o.modifiers.new('s','SOLIDIFY'); d.thickness=th; d.offset=1.; d.use_even_offset=False; b=s.o.modifiers.new('b','BEVEL'); b.width=.004; b.segments=2; b.limit_method='ANGLE'; b.angle_limit=1.; z=s.o.modifiers.new('u','SUBSURF'); z.levels=z.render_levels=1
    def fit(s): co=np.empty(len(s.p[0].data.vertices)*3,np.float32); s.p[0].data.vertices.foreach_get('co',co); s.o.data.vertices.foreach_set('co',co.reshape(-1,3)[s.u].ravel()); s.o.data.update()
def cap_(P,mt='cpn'):
    """police cap"""
    H=empty(); p=P_(); p.lathe(mt,[(.098,0),(.102,.045),(.150,.085),(.146,.102),(.10,.118),(0,.122)],40); p.lathe('blk',[(.1005,.0),(.104,.022),(.103,.030)],40); V=[];F=[]
    for i in range(7):
        for k in range(21): a=-1.15+2.3*k/20; r=.100+.060*i/6*math.cos(a*.9); V.append((r*math.sin(a),-r*math.cos(a),.004-.020*(i/6)**1.3))
    F=[(i*21+k,i*21+k+1,(i+1)*21+k+1,(i+1)*21+k) for i in range(6) for k in range(20)]; p.add(V,F,'blk'); p.rbox('bras',(0,-.128,.062),(.034,.012,.040),.006,2); o=ob(p.make('cap'),par=H); o.scale=(.93,1.10,1.)
    def put():
        a=P.a; R=a.R[a.I['Head']].astype(float); c=np.array(a.Pw[a.I['Head']])+R@np.array([0,-.020,.098]); H.matrix_world=Matrix.Translation(Vector(c))@Matrix(R.tolist()).to_4x4()@Matrix.Rotation(-.08,4,'X')
    return H,put
def cross(sz=1.,mt='redem'): p=P_(); [p.rbox(mt,(0,0,0),(sz*1.5,.05*sz,.17*sz),.02*sz,2,Matrix.Rotation(q*pi/4,3,'Y')) for q in(1,-1)]; return ob(p.make('x'))
