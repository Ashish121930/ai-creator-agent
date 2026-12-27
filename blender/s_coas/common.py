from scipy.interpolate import PchipInterpolator
sm('blk',(.02,.02,.022),.42); sm('rub',(.012,.012,.013),.6); sm('spst',(.80,.81,.83),.28,1); sm('camw',(.72,.73,.75),.35,coat=.3)
sm('rail',(.015,.13,.36),.32,coat=.5,grime=.12,gs=1.2); sm('spine',(.015,.12,.33),.38,coat=.4,grime=.15,gs=.8); sm('worn',(.70,.71,.73),.22,1,nor='brushed_n',ns=5,nst=.25); sm('teeth',(.62,.63,.66),.32,1,grime=.22,gs=3); sm('chn',(.30,.29,.28),.35,1,grime=.35,gs=5); sm('chn2',(.52,.50,.47),.28,1,grime=.2,gs=5); sm('pawl',(1.,.40,.01),.35,coat=.4,grime=.12,gs=3); sm('frame',(.10,.105,.115),.42,.3,grime=.2,gs=1.5); sm('shellr',(.62,.012,.010),.20,coat=1.); sm('shelly',(.92,.55,.02),.25,coat=.8); sm('seat',(.025,.027,.03),.55,nor='leather_n',ns=8,nst=.4); sm('uret',(.75,.16,.02),.45,coat=.2); em('hot',(1.,.70,.05),2.2); em('sprk',(1.,.62,.15),9.)
PT=.30; TH=.085; TB=.030      # tooth pitch, height, root height
CK=[-.05,.58,1.23,1.72]+[1.72+.60*i for i in range(1,27)]; CK=[c for c in CK if c<17.7]+[18.2,18.85,19.5,20.15,20.8,21.45,22.36,22.98,23.84]+[24.45,25.1]
XT=PchipInterpolator([-1.]+CK,[-1.55*PT]+[i*PT for i in range(len(CK))])
def tipz(x,fr=None):
    """height of the hook's tip over the teeth when the car is at x"""
    f=(x/PT)%1; f=1. if f>.9995 else f; d=min(1,f/.10); drop=1-d*d; return TB+TH*max(f,0)*(f>=.10)+TH*(max(f,drop) if f<.10 else 0)
def rack_mesh(n0,n1,y=.11,w=.05):
    p=P_(); V=[];F=[]
    for i in range(n0,n1):
        a=i*PT; o=len(V); P=[(a,-.02),(a,TB),(a+PT*.985,TB+TH),(a+PT,TB+TH-.004),(a+PT,-.02)]
        for s in(-1,1): V+=[(x,y+s*w/2,z) for x,z in P]
        F+=[tuple(o+k for k in range(5)),tuple(o+9-k for k in range(5))]+[(o+k,o+5+k,o+5+(k+1)%5,o+(k+1)%5) for k in range(5)]
    p.add(V,F,'teeth',False); p.rbox('teeth',((n0+n1)/2*PT,y,-.035),((n1-n0)*PT,w+.09,.03),.004,2)
    for i in range(n0,n1): [p.lathe('spst',[(0,.010),(.011,.010),(.012,.008),(.012,0)],6,Matrix.Translation((i*PT+.15,y+s*.036,-.020)),sharp=True) for s in(-1,1)]
    return p.make('rack')
CP=.12
def link_mesh():
    """two pitches of roller chain, centred on y=0"""
    p=P_(); q=Matrix.Rotation(pi/2,4,'X')
    for i in(0,1): p.lathe('chn2',[(0,.020),(.020,.020),(.020,-.020),(0,-.020)],20,Matrix.Translation((i*CP,0,0))@q); p.lathe('chn2',[(0,.040),(.010,.040),(.011,.037),(.011,-.037),(.010,-.040),(0,-.040)],14,Matrix.Translation((i*CP,0,0))@q)
    def pl(x0,y,m):
        V=[];F=[]; n=12; ring=[(x0+CP+.024*math.cos(a),.024*math.sin(a)) for a in np.linspace(-pi/2,pi/2,n)]+[(x0+.024*math.cos(a),.024*math.sin(a)) for a in np.linspace(pi/2,1.5*pi,n)]; ring=[(a,b*(.72+.28*min(1,abs(a-x0-CP/2)/(CP*.42))**2)) for a,b in ring]; N=len(ring)
        for s in(-1,1): V+=[(a,y+s*.0035,b) for a,b in ring]
        p.add(V,[tuple(range(N)),tuple(range(2*N-1,N-1,-1))]+[(k,N+k,N+(k+1)%N,(k+1)%N) for k in range(N)],m,False)
    for s in(-1,1): pl(0,s*.0245,'chn'); pl(CP,s*.0325,'chn')
    return p.make('links')
def chassis(sides=(-1,1),frame=True):
    """under-frame with wheels; the hook hinges at (0,.11,.30)"""
    p=P_()
    if frame: p.rbox('frame',(.25,0,.40),(2.0,.62,.07),.012,3); [p.rbox('frame',(.25,s*.27,.35),(2.0,.05,.12),.010,2) for s in(-1,1)]
    for x in(-.60,1.10):
        frame and p.tube('frame',[(x,-.58,.33),(x,.58,.33)],.035,18)
        for s in sides:
            y=s*.62; p.lathe('uret',[(.095,-.040),(.120,-.045),(.128,-.036),(.128,.036),(.120,.045),(.095,.040)],44,Matrix.Translation((x,y,.33-.055))@Matrix.Rotation(pi/2,4,'X')); p.lathe('spst',[(0,.045),(.030,.045),(.034,.036),(.096,.030),(.096,-.030),(.034,-.036),(.030,-.045),(0,-.045)],32,Matrix.Translation((x,y,.275))@Matrix.Rotation(pi/2,4,'X')); p.rbox('frame',(x,s*.76,.16),(.16,.035,.40),.010,2); p.lathe('uret',[(0,.03),(.055,.03),(.06,.022),(.06,-.022),(.055,-.03),(0,-.03)],28,Matrix.Translation((x,y,-.035))@Matrix.Rotation(pi/2,4,'X'))
    if not frame: return p.make('wheels')
    for s in(-1,1): p.rbox('frame',(0,.11+s*.040,.335),(.09,.014,.11),.006,2)
    p.lathe('spst',[(0,.062),(.016,.062),(.018,.058),(.018,-.058),(.016,-.062),(0,-.062)],24,Matrix.Translation((0,.11,.30))@Matrix.Rotation(pi/2,4,'X')); return p.make('chassis')
PL=.36
def pawl_mesh():
    """local: hinge at 0, tip at (-PL,0,0)"""
    P=[(.040,.036),(.0,.050),(-.06,.040),(-.20,.034),(-PL+.05,.030),(-PL+.005,.016),(-PL,.0),(-PL,-.028),(-PL+.055,-.032),(-.20,-.030),(-.06,-.040),(.0,-.050),(.040,-.036),(.052,0)]; n=len(P); p=P_(); V=[(x,s*.022,z) for s in(-1,1) for x,z in P]; p.add(V,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(k,n+k,n+(k+1)%n,(k+1)%n) for k in range(n)],'pawl',False); p.rbox('worn',(-PL+.016,0,-.008),(.040,.0445,.040),.004,2); p.lathe('spst',[(0,.027),(.026,.027),(.028,.024),(.028,-.024),(.026,-.027),(0,-.027)],28,Matrix.Rotation(pi/2,4,'X')); o=p.make('pawl'); return o
def bev(o,w=.004): b=o.modifiers.new('b','BEVEL'); b.width=w; b.segments=3; b.limit_method='ANGLE'; b.angle_limit=.6; return o
def dog_mesh(): p=P_(); p.rbox('pawl',(-.10,0,.0),(.26,.036,.045),.010,3); p.rbox('worn',(-.235,0,-.045),(.032,.034,.075),.006,2); p.lathe('spst',[(0,.026),(.022,.026),(.022,-.026),(0,-.026)],24,Matrix.Rotation(pi/2,4,'X')); return p.make('dog')
def pawl_ang(z): return math.asin(max(-1,min(1,(.30-z-.02)/PL)))
