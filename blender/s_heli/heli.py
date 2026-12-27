sm('blk',(.02,.02,.022),.45); sm('rub',(.012,.012,.013),.7); sm('spst',(.72,.73,.75),.28,1); sm('kpl',(.105,.135,.075),.55,nor='plastic_n',ns=1.5,nst=.12,grime=.25,gs=.6); sm('kdk',(.05,.062,.045),.6); sm('kbl',(.045,.048,.052),.5); sm('yel',(.90,.52,.02),.4); sm('cwh',(.80,.81,.82),.25,coat=.8); sm('crd',(.62,.025,.018),.25,coat=.8); sm('gls',(.05,.075,.09),.04,alpha=.15,coat=1.); sm('glsd',(.02,.03,.04),.05,coat=1.); sm('sute',(.17,.19,.10),.85); sm('hlm',(.62,.63,.60),.3,coat=.7); sm('arr',(1.,.75,.05),.3,emit=(1,.7,.03,.7)); sm('hred',(.70,.015,.01),.3,coat=.4); em('redem',(1,.03,.015),2.2); em('spk',(1,.62,.18),9.); em('flash',(1,.72,.35),30.); sm('seatc',(.09,.10,.075),.85,nor='weave_n',ns=20,nst=.5); sm('cab',(.05,.05,.052),.5)
def ghost(k,al): m=sm(k,(.045,.048,.052),.5,alpha=al); return m
for i,a in enumerate((.34,.22,.13,.07)): ghost(f'gh{i}',a)
def loft(ST,Ys,Ph,mat):
    """ST rows: y,w,zb,zt,n. mat(y0,y1,p0,p1)->material or None. returns dict material->P_"""
    ST=np.array(ST,float); o={}; pc=[]
    from scipy.interpolate import PchipInterpolator as PC
    f=[PC(ST[:,0],ST[:,k]) for k in range(1,5)]
    def pt(y,ph): w,zb,zt,n=[float(g(y)) for g in f]; c,s=math.cos(ph),math.sin(ph); e=2/n; return (w*math.copysign(abs(c)**e,c),y,(zb+zt)/2+(zt-zb)/2*math.copysign(abs(s)**e,s))
    V=[pt(y,p) for y in Ys for p in Ph]; m=len(Ph); B={}
    for i in range(len(Ys)-1):
        for k in range(m-1):
            q=mat((Ys[i]+Ys[i+1])/2,(Ph[k]+Ph[k+1])/2)
            if q: B.setdefault(q,[]).append((i*m+k,(i+1)*m+k,(i+1)*m+k+1,i*m+k+1))
    B['_c0']=[tuple(range(m-1,-1,-1))]; B['_c1']=[tuple((len(Ys)-1)*m+k for k in range(m))]; return V,B,pt
def grid(a,b,step,marks): 
    M=sorted(set([a,b]+[m for m in marks if a<m<b])); G=[]
    for x,y in zip(M,M[1:]): n=max(1,int(math.ceil((y-x)/step))); G+=list(np.linspace(x,y,n+1)[:-1])
    return G+[b]
def mesh_(V,F,mt,par,name,ang=.9):
    p=P_(); used=sorted({i for f in F for i in f}); ix={u:i for i,u in enumerate(used)}; p.add([V[u] for u in used],[tuple(ix[i] for i in f) for f in F],mt); o=ob(p.make(name),par=par); o.data.set_sharp_from_angle(angle=ang); return o
D2=math.radians
def blade_mesh(L,ch,r0=.55,sweep=.25,tip=True):
    p=P_(); n=26; V=[];F=[]; prof=[(-.32,0),(-.28,.055),(-.12,.082),(.12,.06),(.40,.022),(.68,.0),(.40,-.012),(.12,-.030),(-.12,-.045),(-.28,-.035)]; k=len(prof)
    for i in range(n+1): u=i/n; x=r0+(L-r0)*u; c=ch*(min(1,.35+u*7)); sw=sweep*max(0,(u-.93)/.07)**1.4; V+=[(x,-(a*c+sw),b*c+.012-.0*u) for a,b in prof]
    F=[(i*k+j,(i+1)*k+j,(i+1)*k+(j+1)%k,i*k+(j+1)%k) for i in range(n) for j in range(k)]+[tuple(range(k)),tuple(n*k+j for j in range(k-1,-1,-1))]; b=int((n)*.93) if tip else n; p.add(V,F[:b*k],'kbl'); 
    if tip: p.add(V,F[b*k:n*k]+[F[-1]],'yel')
    p.add(V,[F[-2]],'kbl',False); return p.make('blade')
class Rotor:
    """nb blades with a soft smear behind them"""
    def __init__(s,par,loc,L,ch,nb,dirn=1,ghosts=True,tip=True):
        s.e=empty(loc,par=par); s.d=dirn; me=blade_mesh(L,ch,tip=tip); s.b=[]; s.g=[]; s.L=L; s.nb=nb
        for i in range(nb):
            a=2*pi*i/nb; o=ob(me,(0,0,0),(0,0,a),par=s.e); s.b.append((o,a))
            if ghosts:
                for j in range(4):
                    g=ob(me.copy(),(0,0,-.004*(j+1)),(0,0,a-dirn*.085*(j+1)),par=s.e); g.data.materials.clear(); [g.data.materials.append(MT[f'gh{j}']) for _ in range(3)]; s.g.append(g)
    def set(s,ang,blur=True,show=True):
        s.ang=ang*s.d; s.e.rotation_euler=(0,0,s.ang); hide(s.g,not(blur and show)); hide([o for o,_ in s.b],not show)
        for o,a in s.b: o.location=(0,0,0); o.rotation_euler=(0,0,a)
    def fly(s,x,v=22.,up=2.,seed=0):
        """x seconds after the bolts blew: blades leave along their own direction"""
        hide(s.g); r=np.random.default_rng(seed)
        for o,a in s.b: q=r.uniform(-1,1,4); hide([o],False); o.location=(math.cos(a)*v*x-s.d*math.sin(a)*v*.55*x,math.sin(a)*v*x+s.d*math.cos(a)*v*.55*x,(up+1.5*q[0])*x-3.*x*x); o.rotation_euler=(q[1]*1.6*x,q[2]*1.2*x,a+s.d*2.2*x)
KST=[(-6.62,.05,1.36,1.46,2),(-6.35,.27,1.16,1.68,2.1),(-5.85,.45,1.0,1.90,2.3),(-5.25,.56,.92,2.08,2.6),(-4.55,.61,.88,2.66,2.8),(-4.2,.62,.87,2.78,3),(-3.4,.63,.86,2.80,3),(-2.6,.65,.86,2.80,3),(-1.5,.69,.86,2.84,3),(0,.69,.87,2.84,3),(1.4,.62,.93,2.70,2.8),(2.6,.46,1.15,2.46,2.5),(4,.32,1.45,2.26,2.3),(6,.21,1.66,2.16,2.2),(7.3,.10,1.80,2.08,2)]
def ka50(par=None):
    """single-seat coaxial attack helicopter, nose toward -y"""
    H=type('H',(),{})(); H.e=e=empty(par=par); my=[-5.2,-4.62,-4.52,-4.42,-3.52,-3.62]; mp=[D2(d) for d in(16,20,56,62,66,114,118,124,160,164)]; Ys=grid(-6.62,7.3,.12,my); Ph=grid(0,2*pi,D2(7),mp)
    def mat(y,p):
        d=math.degrees(p)
        if -5.2<y<-4.62 and 66<d<114: return 'gls'
        if -4.42<y<-3.52 and 62<d<118: return 'roof'
        if -4.52<y<-3.62 and (20<d<56 or 124<d<160): return 'gls'
        if -5.2<y<-4.62 and (20<d<56 or 124<d<160): return 'gls'
        if y<-6.33: return 'glsd'
        if -5.35<y<-5.25 or 1.9<y<1.98: return 'kdk'
        return 'kpl'
    V,B,pt=loft(KST,Ys,Ph,mat); H.pt=pt; rf=B.pop('roof')
    for k,F in B.items():
        if k[0]!='_': mesh_(V,F,k,e,k)
    H.roof=mesh_(V,rf,'gls',e,'roof'); so=H.roof.modifiers.new('s','SOLIDIFY'); so.thickness=.03; p=P_()
    fr=lambda P,r=.022: p.tube('kdk',P,r,10); q=lambda y,d:pt(y,D2(d)); L=np.linspace
    for a,b in((62,118),): fr([q(-4.42,d) for d in L(a,b,12)]); fr([q(-3.52,d) for d in L(a,b,12)]); fr([q(y,a) for y in L(-4.42,-3.52,8)]); fr([q(y,b) for y in L(-4.42,-3.52,8)])
    ob(p.make('rf'),par=H.roof); p=P_()
    for y in(-5.2,-4.57,-3.57): fr([q(y,d) for d in L(14,166,30)],.028)
    for d in(18,59,121,162): fr([q(y,d) for y in L(-5.2,-3.55,14)],.026)
    # engines, mast fairing, exhausts
    for s in(-1,1):
        T=Matrix.Translation((s*.86,-1.95,2.42))@Matrix.Rotation(-pi/2,4,'X'); p.lathe('kpl',[(.0,.10),(.20,.10),(.26,.0),(.33,.03),(.37,.35),(.38,1.6),(.34,2.6),(.25,3.1),(0,3.15)],36,T); p.lathe('blk',[(0,.02),(.215,.05),(.24,.02)],28,T); p.lathe('kdk',[(0,-.12),(.08,-.08),(.13,.04)],20,T); p.tube('kdk',resample([(s*.98,.55,2.46),(s*1.16,.80,2.50),(s*1.42,.98,2.56)],[1]*3,14)[0],[.19]*14,22); p.lathe('blk',[(0,0),(.172,.0),(.19,.012)],24,Matrix.Translation((s*1.425,.985,2.562))@Matrix.Rotation(s*.93,4,'Y')@Matrix.Rotation(-.9,4,'X'))
        # stub wings and tanks
        W=[(s*.55,-.45,1.82),(s*.55,.75,1.82),(s*3.45,.62,1.66),(s*3.45,-.05,1.66)]; V2=[(x,y,z+dz) for dz in(-.06,.06) for x,y,z in W]; p.add(V2,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'kpl',False); p.cushion('kpl',(s*3.52,.28,1.66),(.20,1.7,.22),.09,None,0,8)
        for x in(1.62,2.55): p.rbox('kdk',(s*x,.28,1.60),(.07,.9,.22),.015,2); p.lathe('kpl',[(0,-1.25),(.06,-1.22),(.15,-.95),(.20,-.5),(.205,.5),(.16,.95),(.06,1.25),(0,1.28)],28,Matrix.Translation((s*x,.25,1.32))@Matrix.Rotation(-pi/2,4,'X'))
        # tailplane
        W=[(s*.1,5.0,1.95),(s*.1,5.85,1.95),(s*1.75,5.80,1.95),(s*1.75,5.25,1.95)]; V2=[(x,y,z+dz) for dz in(-.035,.035) for x,y,z in W]; p.add(V2,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'kpl',False); W=[(5.10,1.35),(5.95,1.35),(6.15,2.55),(5.65,2.55)]; V2=[(s*1.75+dx,y,z) for dx in(-.03,.03) for y,z in W]; p.add(V2,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'kpl',False)
        # wheels
        p.tube('spst',[(s*.60,.55,1.05),(s*1.18,.62,.50)],.05,14); p.lathe('rub',[(0,-.11),(.24,-.11),(.30,-.07),(.30,.07),(.24,.11),(0,.11)],28,Matrix.Translation((s*1.25,.62,.32))@Matrix.Rotation(pi/2,4,'Y')); p.lathe('kdk',[(0,-.12),(.14,-.12),(.14,.12),(0,.12)],20,Matrix.Translation((s*1.25,.62,.32))@Matrix.Rotation(pi/2,4,'Y')); p.lathe('rub',[(0,-.06),(.17,-.06),(.21,-.03),(.21,.03),(.17,.06),(0,.06)],24,Matrix.Translation((s*.12,-4.7,.24))@Matrix.Rotation(pi/2,4,'Y'))
    p.tube('spst',[(0,-4.6,.95),(0,-4.7,.24)],.045,14); W=[(5.7,1.0),(7.0,1.25),(7.75,4.0),(7.0,4.0)]; V2=[(dx,y,z) for dx in(-.06,.06) for y,z in W]; p.add(V2,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'kpl',False)
    p.cushion('kpl',(0,-.55,3.02),(.95,2.6,.62),.26,None,0,12); p.lathe('kdk',[(.30,3.15),(.22,3.45),(.17,3.52)],28,Matrix.Translation((0,-.6,0))); p.tube('spst',[(0,-.6,3.3),(0,-.6,4.98)],.11,24); p.rbox('kdk',(0,-5.0,1.62),(.86,.34,.72),.05,2); p.rbox('kpl',(.62,-2.7,1.25),(.10,1.4,.34),.04,2)
    for h in(.55,): p.rbox('kdk',(0,-3.95,1.10),(1.0,2.0,.06),0,1); p.rbox('kdk',(0,-3.38,1.7),(1.04,.05,1.3),.01,1)
    ob(p.make('kbody'),par=e); p=P_()
    p.cushion('seatc',(0,-4.0,1.50),(.50,.50,.16),.06,None,.01,10); p.cushion('seatc',(0,-3.68,1.95),(.50,.15,.90),.06,None,.01,12); p.cushion('blk',(0,-3.66,2.46),(.32,.14,.26),.06,None,0,10); p.rbox('kdk',(0,-3.98,1.30),(.44,.44,.26),.02,2); ob(p.make('seat'),par=e); H.handle=empty((0,-4.27,1.50),par=e); p=P_(); p.tube('yel',[(.09*math.cos(a),0,.055*math.sin(a)) for a in L(0,2*pi,28)],.013,10,False); p.tube('spst',[(0,0,-.055),(0,.06,-.14)],.010,8); ob(p.make('hdl'),par=H.handle)
    H.hub=[]; H.rot=[]; H.bolt=[]
    for z,d in((3.68,1),(4.78,-1)):
        p=P_(); p.lathe('kdk',[(0,-.14),(.24,-.14),(.27,-.10),(.27,.10),(.24,.14),(0,.14)],36); hb=empty((0,-.6,z),par=e)
        for i in range(3): R=Matrix.Rotation(2*pi*i/3,4,'Z'); p.tube('kdk',[R@V3((.2,0,0)),R@V3((.62,0,0))],.085,20); p.tube('hred',[R@V3((.50,0,0)),R@V3((.56,0,0))],.098,24)
        ob(p.make('hub'),par=hb); H.hub.append((hb,d)); H.rot.append(Rotor(hb,(0,0,.0),7.1,.55,3,d))
    def spin(a,blur=True,show=True):
        for r in H.rot: r.set(a,blur,show)
        for hb,d in H.hub: pass
    H.hubang=lambda a:[c.__setattr__('rotation_euler',(0,0,a*d)) for hb,d in H.hub for c in hb.children if c.type=='MESH']
    H.spin=lambda a,blur=True,show=True:(H.hubang(a),spin(a,blur,show)); return H
CST=[(-3.55,.08,.98,1.12,2),(-3.3,.42,.74,1.45,2.1),(-2.8,.72,.60,1.86,2.3),(-2.1,.90,.52,2.30,2.5),(-1.1,.98,.50,2.50,2.7),(.2,.96,.54,2.52,2.7),(1.1,.74,.78,2.44,2.6),(1.9,.40,1.25,2.24,2.4),(3,.24,1.50,2.08,2.2),(5,.17,1.70,2.03,2),(6.6,.12,1.80,2.02,2)]
def civ(par=None):
    """ordinary single-rotor helicopter"""
    H=type('H',(),{})(); H.e=e=empty(par=par); my=[-3.25,-3.0,-1.95,-1.8,-.72,-.5,.55]; mp=[D2(d) for d in(8,10,34,50,54,86,94,126,130,146,170,172)]; Ys=grid(-3.55,6.6,.11,my); Ph=grid(0,2*pi,D2(7),mp)
    def mat(y,p):
        d=math.degrees(p)
        if -3.25<y<-1.95 and (34<d<86 or 94<d<146): return 'gls'
        if -1.8<y<-.72 and (8<d<50 or 130<d<172): return 'gls'
        if -.5<y<.55 and (8<d<50 or 130<d<172): return 'gls'
        if 200<d<340 and y<2.2: return 'crd'
        if y>5.3: return 'crd'
        return 'cwh'
    V,B,pt=loft(CST,Ys,Ph,mat); [mesh_(V,F,k,e,k) for k,F in B.items() if k[0]!='_']; H.pt=pt; p=P_(); L=np.linspace; q=lambda y,d:pt(y,D2(d))
    p.cushion('cwh',(0,.05,2.72),(.95,2.5,.62),.27,None,0,12); p.rbox('blk',(0,-1.16,2.78),(.5,.08,.22),.03,2); p.tube('kdk',[(.25,1.0,2.78),(.34,1.5,2.86)],.13,20); p.tube('kdk',[(-.25,1.0,2.78),(-.34,1.5,2.86)],.13,20); p.lathe('kdk',[(.22,2.95),(.12,3.2),(.09,3.3)],24,Matrix.Translation((0,-.15,0))); p.tube('spst',[(0,-.15,3.),(0,-.15,3.52)],.065,18)
    for s in(-1,1):
        p.tube('spst',resample([(s*1.08,-2.9,.30),(s*1.10,-2.6,.06),(s*1.10,-2.0,.03),(s*1.10,.5,.03),(s*1.10,1.3,.03)],[1]*5,40)[0],.045,14)
        for y in(-1.7,.35): p.tube('spst',resample([(s*.45,y,.60),(s*.85,y,.42),(s*1.10,y,.05)],[1]*3,14)[0],.04,12)
        W=[(s*.1,4.5,1.86),(s*.1,5.05,1.86),(s*1.15,5.0,1.86),(s*1.15,4.65,1.86)]; V2=[(x,y,z+dz) for dz in(-.025,.025) for x,y,z in W]; p.add(V2,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'cwh',False)
    W=[(5.9,1.85),(6.65,1.85),(7.35,3.25),(6.95,3.25)]; V2=[(dx,y,z) for dx in(-.05,.05) for y,z in W]; p.add(V2,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'crd',False); W=[(6.1,1.9),(6.6,1.9),(6.9,1.05),(6.6,1.05)]; V2=[(dx,y,z) for dx in(-.03,.03) for y,z in W]; p.add(V2,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'cwh',False)
    p.rbox('kdk',(0,-2.62,1.18),(1.0,.3,.42),.06,2); p.rbox('kdk',(0,-1.0,.68),(1.6,3.4,.06),0,1)
    for x in(-.42,.42): p.cushion('seatc',(x,-1.60,1.02),(.48,.48,.14),.05,None,.01,8); p.cushion('seatc',(x,-1.30,1.40),(.48,.13,.80),.05,None,.01,10)
    p.rbox('kdk',(0,.62,1.5),(1.5,.05,1.7),.02,1); ob(p.make('cbody'),par=e); H.mast=empty((0,-.15,3.46),par=e); hb=P_(); hb.lathe('kdk',[(0,-.10),(.17,-.10),(.19,.0),(.17,.10),(0,.10)],30); [hb.tube('kdk',[Matrix.Rotation(pi/2*i,4,'Z')@V3((.1,0,0)),Matrix.Rotation(pi/2*i,4,'Z')@V3((.62,0,0))],.055,16) for i in range(4)]; H.hb=ob(hb.make('chub'),par=H.mast); H.rot=Rotor(H.mast,(0,0,0),5.4,.36,4,1)
    H.tr=empty((.14,6.95,2.72),(0,pi/2,0),par=e); H.trr=Rotor(H.tr,(0,0,.06),.92,.18,2,1,tip=False); [o.__setattr__('scale',(1,1,1)) for o,_ in H.trr.b]
    def spin(a): H.hb.rotation_euler=(0,0,a); H.rot.set(a); H.trr.set(a*2.7)
    H.spin=spin; return H
class Pilot:
    def __init__(s,name='mec',body=None):
        s.P=Pax(name,(.17,.19,.10),'pil'); p=P_(); s.H=empty(); th=np.linspace(0,pi,24); p.lathe('hlm',[(.142*math.sin(a),-.150*math.cos(a)) for a in th if a>.75],36); q=ob(p.make('helm'),par=s.H); q.scale=(.92,1.06,1); p=P_(); V=[];F=[]
        for i in range(9):
            for k in range(25): z=-.075+.105*i/8; a=-1.25+2.5*k/24; r=.150*math.sqrt(max(.05,1-(z/.158)**2)); V.append((r*.94*math.sin(a),-r*1.08*math.cos(a),z))
        F=[(i*25+k,i*25+k+1,(i+1)*25+k+1,(i+1)*25+k) for i in range(8) for k in range(24)]; p.add(V,F,'glsd'); ob(p.make('visor'),par=s.H); p=P_(); [p.rbox('sute',(sx*.10,-.0,0),(.05,.02,.02),.004,1) for sx in(-1,1)]
    def cap(s,par=None):
        a=s.P.a; R=a.R[a.I['Head']].astype(float); c=np.array(a.Pw[a.I['Head']])+R@np.array([0,-.018,.095]); s.H.matrix_world=Matrix.Translation(Vector(c))@Matrix(R.tolist()).to_4x4()
    def show(s,v=True): hide(s.P.a.objs,not v); hide([s.H],not v)
CR=None
I4=Matrix.Identity(4)
def ride(PL,M):
    for n,p in PL.P.a.parts.items(): o=p[0]; o.matrix_world=M@o.matrix_basis if n.startswith('eye_') else M.copy()
    PL.H.matrix_world=M@PL.H.matrix_world
def free(PL):
    for n,p in PL.P.a.parts.items():
        if not n.startswith('eye_'): p[0].matrix_world=I4.copy()
def cross(par=None,sz=1.,mt='redem'): p=P_(); [p.rbox(mt,(0,0,0),(sz*1.5,.05*sz,.17*sz),.02*sz,2,Matrix.Rotation(q*pi/4,3,'Y')) for q in(1,-1)]; return ob(p.make('x'),par=par)
def arrow_(L=1.,r=.12,par=None): return ob(P_().lathe('arr',[(0,L),(r*2.2,L-r*3.2),(r,L-r*3.2),(r,0),(0,0)],32).make('a'),par=par)
