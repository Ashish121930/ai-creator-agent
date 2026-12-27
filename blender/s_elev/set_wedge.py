"""safety gear cut open: two wedges pulled up against the rail"""
env('studio_small_03_1k',.75,1.0,(.030,.110,.34),(.006,.018,.075)); area((.8,-1.3,.9),(0,0,0),.6,24,(1,.95,.88)); area((-1.1,-.6,.2),(0,0,0),.6,16,(.5,.72,1)); area((.3,1.,.5),(0,0,0),.5,14,(1,.75,.5)); area((0,-1.2,-.7),(0,0,0),.5,6,(1,1,1))
sm('nsec',(.52,.55,.60),.5); SL_=.17   # slope of the housing faces
G=empty(); RB=.016
def hous():
    s=Sol(['safe','safe','nsec']); s.add(P_().rbox('steel',(0,0,0),(.34,.17,.40),.012,2)); V=[];h=.21; zz=(-h,h)
    x=lambda z:.098-SL_*(z+.20)
    c=P_(); P=[(-x(-h),-h),(x(-h),-h),(x(h),h),(-x(h),h)]; Q=[(a,y,b) for y in(-.05,.05) for a,b in P]; c.add(Q,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'safe',False); s.sub(c,1); s.cut((0,-.25,0),(1,.5,1)); return s.done(G,.6)
hous()
def wedge(sg):
    x0=lambda z:.098-SL_*(z+.20)-.0; z0,z1=-.20,-.02; a,b=x0(z0)-.004,x0(z1)-.004; w0=.030; P=[(w0*0+a-.052,z0),(a,z0),(b,z1),(a-.052,z1)]; y0,y1=-.0,.045; Q=[(sg*q,y,z) for y in(y0,y1) for q,z in P]; p=P_(); F=[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]; p.add(Q,F if sg>0 else [f[::-1] for f in F],'wedg',False)
    for i in range(9): z=z0+.012+.0195*i; p.rbox('spst',(sg*(a-.054),.0225,z),(.006,.044,.010),.001,1)
    o=ob(p.make('wedge'),par=G); m=o.modifiers.new('b','BEVEL'); m.width=.002; m.segments=2; m.limit_method='ANGLE'; return o,a-.057
WG=[wedge(1),wedge(-1)]; GAP=WG[0][1]-RB
p=P_(); p.rbox('grail',(0,.02,0),(2*RB,.10,60),.002,1); p.rbox('grail',(0,.10,0),(.17,.022,60),.003,1); RAIL=ob(p.make('rail')); p=P_(); [p.rbox('stl',(s2*.055,.086,-6+.45*i),(.018,.012,.018),.003,2) for i in range(30) for s2 in(-1,1)]; BLT=ob(p.make('bolts'))
RD=[Tube('grope',.0052,10,G) for _ in(0,1)]; p=P_(); p.rbox('grope',(0,.022,.34),(.20,.014,.014),.003,2); p.tube('grope',[(0,.022,.34),(0,.022,.95)],.007,12); LK_=ob(p.make('link'),par=G)
p=P_(); p.rbox('gir',(.0,.07,.33),(.52,.05,.17),.006,2); 0; SPK=Streaks('sprk',420,.0011); sq=np.random.default_rng(3).uniform(0,1,(420,4)); sm('arr',(1.,.75,.05),.3,emit=(1,.7,.03,.7))
AR=[ob(P_().lathe('arr',[(0,0),(.022,.032),(.010,.032),(.010,.080),(0,.080)],28).make('a'),par=G) for _ in range(2)]
HM=[n for n in ()]
def base(t,k,z,sp=0.):
    """k 0..1 wedges home, z = how far the car has slid, sp = spark strength"""
    G.location=(0,0,0); RAIL.location=(0,0,0); BLT.location=(0,0,(-z)%.45); up=GAP/SL_*0+k*.115
    for (o,g),s in zip(WG,(1,-1)): x=-s*(GAP)*k; o.location=(x,0,up)
    for i,s in enumerate((1,-1)): x=s*(.062)-s*GAP*k; RD[i].line((x,.022,-.03+up),(s*.085,.022,.34+up)) if False else RD[i].set(np.linspace((x,.022,-.022+up),(s*.075,.022,.34+up),10))
    LK_.location=(0,0,up); hide(AR); q=sq
    if sp>0: s_=np.where(q[:,0]>.5,1,-1); a=(q[:,1]*7+t*4.5*(.7+.6*q[:,2]))%1; V=np.stack([s_*(.03+.30*q[:,2]),-.10-.55*q[:,3],.55+1.1*q[:,1]],1); P=np.stack([s_*RB,0*a-.002,-.09+up*.5+.12*q[:,3]-.05],1)+V*(a*.34)[:,None]+np.stack([0*a,0*a,-1.2*(a*.34)**2*4],1); SPK.o.hide_render=False; SPK.set(P,V,.03,q[:,3]<sp)
    else: SPK.off()
cam_=lambda c,r,az,el,lens,t=0,fs=None,a=1.,roll=0.: view(orbit(c,r,az,el)+hand(t,.12*a*r),c,lens,fs,r,roll)
def slide(t):
    y=t-24.2; return 3.0*y if t<26 else 5.4+3.0*(t-26)-.33*(t-26)**2
def d4(t,x,u): k=smooth((t-24.65)/1.25); base(t,k,slide(t),smooth((t-25.75)/.3)*.16); q=smooth(u); j=.0025*math.sin(t*75)*k; cam_(V3((j,0,.03-.03*q)),1.55-.35*q,.42-.30*q,.10,48,t)
ANIM['d4']=d4
def d5(t,x,u):
    base(t,1+.06*smooth(x/2.5),slide(t),.24); j=.0035*math.sin(t*80)*(1-u*.6); s=max(0,min(1.15,bump(t,27.9,11,8))); s2=max(0,min(1.15,bump(t,29.3,11,8)))
    for i,a in enumerate(AR): hide([a],s2<=.02); g=(-1,1)[i]; a.location=(g*(.105-.008*math.sin(t*8)),-.05,-.02); a.rotation_euler=(0,-g*pi/2*-1,0); a.scale=(s2,)*3
    cam_(V3((j,0,.0)),1.02-.14*u,-.22+.30*u,.06,48,t,None,.6)
ANIM['d5']=d5
