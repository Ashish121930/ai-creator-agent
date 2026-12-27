sm('blk',(.02,.02,.022),.42); sm('rub',(.012,.012,.013),.6); sm('spst',(.80,.81,.83),.28,1); sm('camw',(.72,.73,.75),.35,coat=.3)
sm('rope',(.66,.64,.60),.30,1,grime=.25,gs=6); sm('ropel',(1.,.62,.06),.35,.6,emit=(1,.5,.02,.9)); sm('gir',(.42,.07,.03),.45,.2,grime=.25,gs=1.5); sm('stl',(.34,.35,.37),.4,.7,grime=.25,gs=2); sm('grail',(.70,.71,.73),.22,1,nor='brushed_n',ns=4,nst=.25); sm('wood',(.33,.17,.075),.32,coat=.4,nor='brushed_n',ns=1.2,nst=.25); sm('cabf',(.055,.058,.065),.35,coat=.3); sm('cabm',(.66,.67,.69),.26,.9,nor='brushed_n',ns=2,nst=.2); sm('conc',(.30,.295,.285),.9,nor='plastic_n',ns=1.,nst=.8,grime=.35,gs=.5); sm('brick',(.26,.12,.08),.9,nor='carpet_n',ns=1.2,nst=.8,grime=.35,gs=.5); sm('safe',(.95,.45,.02),.35,coat=.4); sm('wedg',(.05,.42,.12),.32,coat=.3); sm('ldoor',(.13,.14,.16),.42,.5,nor='brushed_n',ns=2,nst=.2); em('cl',(1,.95,.86),5.); em('hot',(1.,.70,.05),2.2); em('sprk',(1.,.62,.15),9.); sm('grope',(.10,.45,.95),.4,.3,emit=(.05,.3,1,.12)); em('fln',(1,.80,.45),1.6)
def strand(p,x,y,z0,z1,r=.0125,mt='rope',pitch=.11):
    n=int((z1-z0)/pitch*7)+2
    for k in range(6): a0=2*pi*k/6; p.tube(mt,[(x+r*.62*math.cos(a0+2*pi*(i/7)),y+r*.62*math.sin(a0+2*pi*(i/7)),z0+(z1-z0)*i/(n-1)) for i in range(n)],r*.42,6)
RPX=[(-.20+.08*i,0.) for i in range(6)]
def car_mesh():
    p=P_(); W,D,H=.80,.70,2.35; p.rbox('cabf',(0,0,.03),(2*W,2*D,.06),.006,2); p.rbox('stl',(0,0,-.03),(2*W+.06,2*D+.06,.07),.006,2); p.rbox('wood',(0,D-.015,H/2),(2*W,.03,H),.004,1)
    for i in range(4): p.rbox('wood',(-.60+.40*i,D-.040,1.42),(.36,.018,1.55),.006,2); p.rbox('wood',(-.60+.40*i,D-.040,.40),(.36,.018,.40),.006,2)
    p.tube('spst',[(-.70,D-.10,.95),(.70,D-.10,.95)],.018,14); [p.tube('spst',[(s*.6,D-.10,.95),(s*.6,D-.03,.95)],.010,8) for s in(-1,0,1)]
    for s in(-1,1): p.rbox('cabm',(s*(W-.012),0,H/2),(.024,2*D,H),.004,1)
    p.rbox('cabm',(0,0,H+.02),(2*W,2*D,.05),.006,2); [p.rbox('cl',(x,.0,H-.012),(.42,.42,.012),.004,1) for x in(-.38,.38)]; p.rbox('stl',(0,0,H+.05),(2*W+.05,2*D+.05,.03),.004,1)
    p.rbox('cabm',(W-.035,-.10,1.15),(.02,.18,.62),.004,2); [p.lathe('cl' if k in(3,) else 'camw',[(0,.006),(.014,.005),(.016,0)],16,Matrix.Translation((W-.046,-.14+.08*(k%2),.95+.07*(k//2)))@Matrix.Rotation(-pi/2,4,'Y')) for k in range(12)]
    # steel sling
    for y in(-.055,.055): p.rbox('gir',(0,y,H+.42),(2*W+.22,.028,.20),.004,2); p.rbox('gir',(0,y,-.16),(2*W+.22,.028,.18),.004,2)
    for s in(-1,1): p.rbox('gir',(s*(W+.075),0,H/2+.12),(.035,.16,H+.72),.004,2); p.rbox('stl',(s*(W+.13),0,H+.60),(.12,.12,.10),.01,2); p.lathe('rub',[(0,.02),(.045,.02),(.05,.014),(.05,-.014),(.045,-.02),(0,-.02)],24,Matrix.Translation((s*(W+.145),-.0,H+.72))@Matrix.Rotation(pi/2,4,'X')); p.rbox('safe',(s*(W+.135),0,-.17),(.16,.17,.22),.012,3); p.rbox('safe',(s*(W+.135),0,-.30),(.10,.12,.05),.008,2)
    p.rbox('stl',(0,0,H+.54),(.56,.20,.03),.004,2); [p.lathe('spst',[(0,.0),(.016,.0),(.016,.10),(.010,.13),(.010,.20),(0,.20)],14,Matrix.Translation((x,y,H+.55))) for x,y in RPX]
    p.rbox('stl',(W+.05,.28,H+.30),(.05,.30,.05),.006,2); return p.make('car')
CARZ=2.35
def shaft_mesh(n,front=False,fl=3.6,num=True):
    """n floors, back wall with landing doors, side walls, rails"""
    p=P_(); Z=n*fl; p.rbox('conc',(0,1.12,Z/2),(2.6,.10,Z),0,1); [p.rbox('brick',(s*1.30,0,Z/2),(.10,2.3,Z),0,1) for s in(-1,1)]
    for s in(-1,1): p.rbox('grail',(s*.955,0,Z/2),(.062,.016,Z),.002,1); p.rbox('grail',(s*.990,0,Z/2),(.012,.12,Z),.002,1)
    for i in range(n):
        z=i*fl; p.rbox('stl',(0,1.055,z+1.05),(1.16,.03,2.14),.004,1); p.rbox('ldoor',(-.27,1.035,z+1.05),(.52,.02,2.06),.003,1); p.rbox('ldoor',(.27,1.035,z+1.05),(.52,.02,2.06),.003,1); p.rbox('stl',(0,1.00,z-.06),(2.5,.16,.14),.008,2); [p.rbox('stl',(s*1.13,0,z+1.7),(.26,.16,.09),.006,2) for s in(-1,1)]; p.rbox('fln',(1.0,1.06,z+2.6),(.16,.02,.10),.004,1); p.rbox('stl',(s*1.13,0,z+3.4),(.26,.16,.09),.006,2)
    return p.make('shaft')
class Rope:
    def __init__(s,mt='rope',r=.0125,n=40): s.t=Tube(mt,r,n); s.n=n
    def line(s,a,b): u=np.linspace(0,1,s.n)[:,None]; s.t.set(np.array(a)*(1-u)+np.array(b)*u)
    def whip_low(s,a,L,k,ph,t):
        """lower end after the break: falls over in a curl"""
        u=np.linspace(0,1,s.n); th=2.6*k*u*(1+.3*math.sin(ph))+.7*k*np.sin(u*5+t*9+ph)*u; d=np.stack([np.sin(th)*math.cos(ph),np.sin(th)*math.sin(ph)*.6-.0,np.cos(th)],1)*L/s.n; s.t.set(np.array(a)+np.cumsum(d,0))
def show(o,v): o.hide_render=not v
