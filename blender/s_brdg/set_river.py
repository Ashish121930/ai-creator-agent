"""the East River"""
env('spruit_sunrise_1k',.9,2.4,(.075,.24,.62),(.84,.86,.84)); EXPO=-.25; os.environ['TMB']='30'; SUN=bpy.data.lights.new('sun','SUN'); SUN.energy=3.2; SUN.color=(1,.90,.76); SUN.angle=.012; so=ob(SUN); so.rotation_euler=(.95,.0,.75); FC=(.74,.79,.82)
sm('oce',(.012,.085,.12),.13,coat=.5); sm('brka',(.30,.12,.08),.85); sm('brkb',(.36,.24,.16),.85); sm('roof',(.13,.13,.14),.8); sm('land',(.16,.17,.10),1.); sm('hull',(.05,.05,.055),.5); sm('sail',(.72,.70,.64),.8); exec(open(DIR9+'/bridge.py').read())
gx=np.concatenate([-np.geomspace(4200,60,60),np.linspace(-58,58,110),np.geomspace(60,4200,60)]); N1=len(gx); X,Y=np.meshgrid(gx,gx); me=bpy.data.meshes.new('sea'); me.from_pydata([(float(a),float(b),0.) for a,b in zip(X.ravel(),Y.ravel())],[],[(j*N1+i,j*N1+i+1,(j+1)*N1+i+1,(j+1)*N1+i) for j in range(N1-1) for i in range(N1-1)]); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(MT['oce']); SEA=ob(me); WVS=[(.22,.16,.3,.9),(.16,.30,1.4,1.3),(.10,.55,-.6,1.8),(.05,1.1,2.2,2.4)]
def sea(t):
    z=0*X; d=np.hypot(X,Y)
    for a,k,th,w in WVS: z=z+a*np.sin(k*(X*math.cos(th)+Y*math.sin(th))+w*t)*np.exp(-(d*k/70)**2)
    SEA.data.vertices.foreach_set('co',np.stack([X.ravel(),Y.ravel(),z.ravel()],1).astype(np.float32).ravel()); SEA.data.update()
r=random.Random(4); p=P_()
for s in(-1,1): p.rbox('land',(0,s*1290,-1),(5200,2000,5),0,1); [p.rbox('tim2',(-700+70*i,s*282,1.),(16,40,3.),.2,1) for i in range(21) if abs(-700+70*i)>40]
for i in range(620): s=r.choice((-1,1)); x=r.uniform(-900,900); y=s*r.uniform(318,1000); 
for i in range(760):
    s=r.choice((-1,1)); x=r.uniform(-1000,1000); y=s*r.uniform(312,1100)
    if (abs(x)<34 and abs(y)<560) or (abs(x)<300 and -470<y<0): continue
    w,d,h=r.uniform(14,34),r.uniform(14,30),r.uniform(9,24); p.rbox('brka' if r.random()<.6 else 'brkb',(x,y,h/2+1),(w,d,h),.0,1); p.rbox('roof',(x,y,h+1.3),(w+.8,d+.8,.6),0,1)
for i in range(5): s=(-1,1)[i%2]; x=(-420,-250,330,520,180)[i]; y=s*(470+60*i); p.rbox('brkb',(x,y,18),(13,13,36),0,1); p.lathe('roof',[(9,36),(0,66)],4,Matrix.Translation((x,y,0))@Matrix.Rotation(pi/4,4,'Z'))
CITY=ob(p.make('city')); BR=empty(); bridge(BR); fogify(['oce'],300,3300,FC,.96); fogify(['brka','brkb','roof','land','ston','ston2','iron','tim1','tim2','spst','timc'],260,2400,FC,.93)
SHP=[]
for i in range(3):
    e=empty(); p=P_(); p.cushion('hull',(0,0,1.),(7,34,5),2.2,None,0,8); [p.tube('tim2',[(0,y,3),(0,y,27-3*abs(k-1))],.28,8) for k,y in enumerate((-10,0,10))]; [p.add([(-6+j*.5,y+.3,8+7*j),(6-j*.5,y+.3,8+7*j),(5.4-j*.5,y+1.2,14+7*j),(-5.4+j*.5,y+1.2,14+7*j)],[(0,1,2,3)],'sail',False) for y in(-10,0,10) for j in range(2)]; ob(p.make('ship'),par=e); SHP.append(e)
CS=[]
for y in TY:
    e=empty((0,y,0)); p=P_()
    for j in range(7): p.rbox('tim1' if j%2 else 'tim2',(0,0,1.2*j-.2),(52,31,1.16),.12,1)
    p.rbox('iron',(0,0,8.4),(9,5,2.4),.2,1); [p.tube('iron',[(x,0,8),(x,0,17)],1.0,14) for x in(-13,13)]
    for sx in(-1,1): p.tube('tim1',[(sx*22,-10,8),(sx*22,-10,34)],.55,8); p.tube('tim1',[(sx*22,-10,14),(sx*4,-10,31)],.45,8); p.tube('tim1',[(sx*22,-10,33),(sx*4,-10,31)],.12,6)
    ob(p.make('cs'),par=e); CS.append(e)
TW9=[tower(y) for y in TY]
def ships(t,v=True):
    for i,e in enumerate(SHP): hide([e],not v); e.location=((-190,-330,-150)[i]+(3,-2.4,2.2)[i]*(t%60)*.6,(60,-95,-20)[i],.4*math.sin(t+i)); e.rotation_euler=(0,.02*math.sin(t*.8+i),(pi/2,-pi/2,pi/2)[i])
def c1(t,x,u): sea(t); ships(t); hide([BR]); hide(TW9); [hide([e],False) for e in CS]; k=smooth((t-19.0)/2.2); [setattr(e,'location',(0,TY[i],1.0-5.4*smooth((t-19.0-.55*i)/1.9)+.25*math.sin(t*1.4+i))) for i,e in enumerate(CS)]; q=smooth(u); view(V3((165-30*q,-540+25*q,265-20*q))+hand(t,60),V3((0,-85,0)),29)
ANIM['c1']=c1
def f1(t,x,u): sea(t); ships(t); hide([BR],False); hide(CS+TW9); q=smooth(u); view(V3((150-20*q,-455+30*q,46+6*q))+hand(t,60),V3((0,-150,50)),28)
ANIM['f1']=f1
exec(open(DIR9+'/under.py').read())
def f3(t,x,u): hide([CITY],False); sea(t); ships(t); hide([BR],False); hide(CS+TW9+UN); SEA.hide_render=False; q=smooth(u); view(V3((-120-50*q,-335-40*q,58+30*q))+hand(t,60),V3((-5,-60,44)),27)
ANIM['f3']=f3
hide(UN)
_f=ANIM['c1'],ANIM['f1']; ANIM['c1']=lambda t,x,u:(hide(UN),hide([CITY],False),_f[0](t,x,u)); ANIM['f1']=lambda t,x,u:(hide(UN),hide([CITY],False),_f[1](t,x,u))
