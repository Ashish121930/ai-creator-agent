sm('blk',(.02,.02,.022),.42); sm('rub',(.012,.012,.013),.6); sm('spst',(.80,.81,.83),.28,1); sm('dskin',(.66,.67,.68),.36,nor='plastic_n',ns=5,nst=.2,coat=.1); sm('dfrm',(.42,.43,.45),.42,nor='plastic_n',ns=5,nst=.2); sm('hred',(.62,.015,.01),.3,coat=.4); sm('hgrip',(.80,.81,.82),.25,.6,coat=.2); em('exs',(1,.05,.02),1.6); em('sgw',(1,1,1),1.8); sm('wint',(.30,.48,.72),.1); em('wing_',(.42,.66,1.),1.5); sm('arr',(1.,.75,.05),.3,emit=(1,.7,.03,.7)); sm('sectd',(.95,.42,.03),.45); sm('sectw',(.50,.54,.60),.5); sm('seal_',(.015,.015,.017),.6)
def rr(w,h,r,n=12): return [(sx*(w/2-r)+r*math.cos(a),sz*(h/2-r)+r*math.sin(a)) for sx,sz,a0 in((1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,1.5*pi)) for a in np.linspace(a0,a0+pi/2,n)]
def slab(p,ring,y0,y1,mt,hole=None):
    n=len(ring); V=[(a,y,b) for y in(y0,y1) for a,b in ring]
    if hole is None: p.add(V,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(k,n+k,n+(k+1)%n,(k+1)%n) for k in range(n)],mt,False)
    else:
        V+=[(a,y,b) for y in(y0,y1) for a,b in hole]; p.add(V,[(k,(k+1)%n,2*n+(k+1)%n,2*n+k) for k in range(n)]+[(n+k,3*n+k,3*n+(k+1)%n,n+(k+1)%n) for k in range(n)]+[(k,n+k,n+(k+1)%n,(k+1)%n) for k in range(n)]+[(2*n+k,2*n+(k+1)%n,3*n+(k+1)%n,3*n+k) for k in range(n)],mt,False)
def bvl(o,w=.006): b=o.modifiers.new('b','BEVEL'); b.width=w; b.segments=3; b.limit_method='ANGLE'; b.angle_limit=.7; return o
DW,DH=.92,1.86
def door_in(par=None):
    """cabin side of the door, centre bottom at 0, faces -y"""
    e=empty(par=par); p=P_(); R_=[(a,b+DH/2) for a,b in rr(DW,DH,.16)]; slab(p,R_,-.10,.0,'dskin'); R2=[(a,b+DH*.40) for a,b in rr(DW-.16,DH*.62,.08)]; slab(p,R2,-.125,-.09,'dfrm'); bvl(ob(p.make('door'),par=e),.012)
    p=P_(); q=[(a,b+1.42) for a,b in rr(.23,.31,.09)]; slab(p,q,-.118,-.09,'dfrm'); q=[(a,b+1.42) for a,b in rr(.17,.25,.07)]; slab(p,q,-.121,-.10,'wing_'); p.rbox('hred',(0,-.128,1.13),(.52,.006,.07),.004,2); p.rbox('dfrm',(-.16,-.13,.98),(.16,.02,.16),.02,3); bvl(ob(p.make('win'),par=e),.004)
    h=empty((-.16,-.145,.98),par=e); p=P_(); p.lathe('spst',[(0,.035),(.045,.035),(.05,.028),(.05,0)],32,Matrix.Rotation(pi/2,4,'X')); p.cushion('hgrip',(.20,-.045,0),(.46,.035,.055),.016,None,0,10); p.rbox('hred',(.33,-.0635,0),(.16,.004,.030),.0015,1); ob(p.make('handle'),par=h); text3('OPEN','sgw',.036,.0005,e,(.12,-.1325,1.13),(pi/2,0,0)); return e,h
def frame_in(p):
    q=[(a,b+DH/2) for a,b in rr(DW+.05,DH+.05,.18)]; q2=[(a*1.0,b) for a,b in [(x,z+DH/2) for x,z in rr(DW+.24,DH+.24,.24)]]; slab(p,q2,-.07,.02,'dfrm',q)
