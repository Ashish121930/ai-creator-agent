"""the whole depth in one picture"""
env('studio_small_03_1k',.45,1.0,(.10,.30,.62),(.002,.012,.035)); EXPO=.05; SUN=bpy.data.lights.new('sun','SUN'); SUN.energy=2.4; SUN.angle=.1; so=ob(SUN); so.rotation_euler=(.75,.2,.3); exec(open(DIR9+'/shipmdl.py').read()); os.environ['TMB']='24'
SHP=ship_(); SHP.scale=(.42,)*3; sm('watd',(.01,.18,.34),.85,alpha=.70,emit=(.004,.09,.19,.35)); sm('bedd',(.40,.27,.15),.9,nor='carpet_n',ns=.12,nst=.4,grime=.3,gs=.05); sm('tick',(.85,.90,.95),.4,emit=(.7,.85,1,.5)); sm('belw',(.72,.73,.70),.4); em('meter',(1,.68,.04),1.4)
D=91*.42; ob(P_().rbox('watd',(0,30,-D/2),(160,60,D),0,1).make('w')); ob(P_().rbox('bedd',(0,30,-D-20),(160,60,40),0,1).make('b')); p=P_(); X9=17.
for i in range(0,301,50): z=-i*.3048*.42; p.rbox('tick',(X9,-.6,z),(2.6 if i%100==0 else 1.4,.3,.22),0,1)
p.rbox('tick',(X9-1.3,-.6,-D/2),(.22,.3,D),0,1); ob(p.make('scale')); [text3(f'{i} ft','tick',2.9,.12,None,(X9+1.9,-.6,-i*.3048*.42),(pi/2,0,0),'LEFT') for i in(0,100,200,300)]
BL=empty(); p=P_(); p.lathe('belw',[(1.0*math.sin(a),-1.0*math.cos(a)) for a in L_(0,pi,30)],40); [p.tube('hyel',[(1.2*math.cos(a),1.2*math.sin(a),-1.5),(1.2*math.cos(a),1.2*math.sin(a),.9),(.3*math.cos(a),.3*math.sin(a),1.5)],.09,8) for a in L_(0,2*pi,7)[:6]]; p.tube('hyel',[(1.2*math.cos(a),1.2*math.sin(a),-1.5) for a in L_(0,2*pi,30)],.09,8,False); ob(p.make('bl'),par=BL); BL.scale=(1.35,)*3; CB=Tube('blk',.10,8); MN=Diver('pil'); MN.show(True,True); ME=empty(); 
def scale_man(P,s):
    M=Matrix.Translation(V3(P))@Matrix.Scale(s,4)
    for n,p in MN.P.a.parts.items(): o=p[0]; o.matrix_world=M@o.matrix_basis if n.startswith('eye_') else M.copy()
    for o in(MN.o,MN.x): o.matrix_world=M.copy()
    MN.H.matrix_world=M@MN.H.matrix_world; MN.B.matrix_world=M@MN.B.matrix_world
UMB=Tube('umbl',.09,40); DT=[text3(f'DAY {i+1}','meter',3.1,.12,None,(-11.5,-.7,-D+D*(i+.5)/4-.0),(pi/2,0,0),'RIGHT') for i in range(4)]; AR=arrow_(1.,.10); BB=Dots('bub',.22,60,2); bq=np.random.default_rng(3).uniform(0,1,(60,4))
def cu(a,b,lens,t,amp=30.): view(V3(a)+hand(t,amp),V3(b),lens)
def base(t,bz,man=True): SHP.location=(0,4,.25*math.sin(t*1.1)); SHP.rotation_euler=(.01*math.sin(t),.008*math.sin(t*.9),0); BL.location=(-1.3,-1.2,bz); curve_(CB,[(-1.3,-1.2,bz+2),(-1.3,-1.2,bz*.6),(-1.3,-1.2,bz*.3),(-1.3,-1.2,4.)],8)
def b5(t,x,u):
    k=smooth((t-30.1)/1.9); z=-1.5-(D-6.2-1.5)*k; base(t,z); hide(DT+[AR]); rise(MN.P,t,(0,0,0),0,.2,lk=(0,.1)); MN.set(); g=smooth((t-32.0)/1.2); m=(-1.3+6.2*g,-1.6,z-4.6+ (0)); mz=max(-D+.05,z-2.2-3.6*g); hide([MN.o,MN.x,MN.H,MN.B]+MN.P.a.objs,g<.02); hide(MN.cl+MN.hair); s=2.0; scale_man((m[0],-1.8,mz-.0),s) if g>.02 else None; curve_(UMB,[(-1.3,-1.5,z-1.8),(-1.3+3*g,-1.7,z-2.2),(m[0]-.4,-1.4,mz+2.8)],40); hide([UMB.o],g<.05); BB.set(np.full((60,3),-99.)); q=smooth(u); cu((-4+7*q,-62-24*q,3-16*q),(2.+1.5*q,0,-3-14.5*q),34,t)
ANIM['b5']=b5
def c4(t,x,u):
    k=min(1,max(0,(t-55.3)/4.8)); z=-D+6.2+(D-8.5)*k; base(t,z); hide([MN.o,MN.x,MN.H,MN.B,UMB.o]+MN.P.a.objs+MN.cl+MN.hair); hide([AR],False); AR.scale=(4.2,)*3; AR.location=(-6.2,-1.4,z-2.2+.4*math.sin(t*4)); [(hide([o],bump(t,55.6+1.2*i,10,7)<.03),o.__setattr__('scale',(max(.01,bump(t,55.6+1.2*i,10,7)),)*3)) for i,o in enumerate(DT)]; q=smooth(u); f=(bq[:,0]+t*.3)%1; BB.set(np.stack([-1.3+3*(bq[:,1]-.5),-1.5+(bq[:,2]-.5),z-2-6*(1-f)*bq[:,3]-0*f],1)); cu((3-2*q,-88,-14),(2.5,0,-16.8),34,t)
ANIM['c4']=c4
