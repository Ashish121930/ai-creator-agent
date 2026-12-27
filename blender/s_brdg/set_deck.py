"""Emily on the unfinished bridge"""
env('spruit_sunrise_1k',.9,2.4,(.075,.24,.62),(.84,.86,.84)); EXPO=.0; SUN=bpy.data.lights.new('sun','SUN'); SUN.energy=3.0; SUN.color=(1,.90,.76); SUN.angle=.012; so=ob(SUN); so.rotation_euler=(.85,.1,-.5); FC=(.74,.79,.82); exec(open(DIR9+'/bridge.py').read()); sm('oce',(.03,.11,.14),.2,coat=.3); sm('brka',(.30,.12,.08),.85); sm('papr',(.62,.66,.70),.8)
BR=empty(); bridge(BR); Z0=DZ+2.78; p=P_(); p.rbox('oce',(0,0,-.5),(6000,6000,1),0,1); r=random.Random(4)
for i in range(420): s=r.choice((-1,1)); x=r.uniform(-900,900); y=s*r.uniform(312,1100); h=r.uniform(9,24); abs(x)>34 and p.rbox('brka',(x,y,h/2),(r.uniform(14,34),r.uniform(14,30),h),0,1)
for i in range(120): p.rbox('tim1' if i%2 else 'tim2',(0,80+.28*i,Z0-.03),(4.3,.265,.06),.008,1)
for s in(-1,1): [p.tube('iron',[(s*2.1,80+2*i,Z0),(s*2.1,80+2*i,Z0+1.1)],.03,8) for i in range(17)]; [p.tube('iron',[(s*2.1,78,Z0+z),(s*2.1,114,Z0+z)],.022,8) for z in(.4,.75,1.1)]
ob(p.make('near')); fogify(['oce','brka','ston','ston2'],160,2200,FC,.9); M=Pax('mother'); M.a.skirt and setattr(M.a.skirt,'hide_render',False); area((-2.2,88,Z0+2.6),(0,92,Z0+1.),1.6,70,(1,.94,.86)); RL=ob(P_().tube('papr',[(-.26,0,0),(.26,0,0)],.032,20).tube('papr',[(-.25,.03,.05),(.25,.02,.05)],.026,18).make('plans')); W1=Pax('man1'); W2=Pax('man2'); BB1=Boots(W1); BB2=Boots(W2); h1,q1=hat(W1,1); h2,q2=hat(W2,0)
_F=lambda t:walk(M.a,'07_01',t-48.85,0,96.0,Z0,0.,t0=.3,speed=.92,lk=(.10*math.sin(t*1.1),-.02),worry=.05)
def e2(t,x,u):
    warm(M.a,_F,t); a=M.a; hp=np.array(a.Pw[a.I['LeftHand']]); C=np.array(a.Pw[a.I['Hips']]); RL.location=hp+np.array([-.02,-.06,-.03]); RL.rotation_euler=(.2,0,1.45)
    act(W1.a,t,(-1.45,99.2,Z0),.5,lk=(.5,0),seed=5,L=np.array([-1.05,98.9,Z0+1.0])); q1(); BB1.set(); act(W2.a,t+2,(1.5,98.6,Z0),-.55,lk=(-.5,0),seed=6); q2(); BB2.set(); q=smooth(u); y=C[1]; view(V3((-1.05+.55*q,y-3.5+.35*q,Z0+1.55-.15*q))+hand(t,4),V3((.02,y,Z0+1.12)),30)
ANIM['e2']=e2
