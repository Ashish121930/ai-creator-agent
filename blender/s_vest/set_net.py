env('kiara_1_dawn_1k',.9,2.,(.050,.21,.62),(.72,.84,.92)); EXPO=-.1; SUN=bpy.data.lights.new('sun','SUN'); SUN.energy=2.6; SUN.color=(1,.93,.82); SUN.angle=.015; so=ob(SUN); so.rotation_euler=(.75,.30,.4)
sm('grs9',(.07,.19,.035),1.,nor='carpet_n',ns=2.,nst=1.,grime=.3,gs=.3); sm('post',(.82,.82,.82),.3,coat=.4); sm('cord',(.85,.86,.88),.7); sm('bw',(.82,.82,.81),.35,coat=.4); sm('bb',(.02,.02,.022),.35,coat=.4); p=P_(); p.rbox('grs9',(0,0,-.05),(80,80,.1),0,1); p.tube('post',[(-3.6,0,0),(-3.6,0,2.44),(3.6,0,2.44),(3.6,0,0)],.06,20,False); [p.tube('post',[(s*3.6,0,2.44),(s*3.6,.9,2.44),(s*3.6,1.9,0)],.03,12) for s in(-1,1)]; ob(p.make('goal'))
# soccer ball: truncated icosahedron panels pushed onto a sphere
bm=BM.new(); BM.ops.create_icosphere(bm,subdivisions=1,radius=1.); vs=[v.co.normalized() for v in bm.verts]; bm.free(); bm=BM.new(); BM.ops.create_icosphere(bm,subdivisions=5,radius=1.); me=bpy.data.meshes.new('ball'); bm.to_mesh(me); bm.free(); me.materials.append(MT['bw']); me.materials.append(MT['bb']); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.polygons.foreach_set('material_index',[1 if max(v.dot(f.center.normalized()) for v in vs)>.935 else 0 for f in me.polygons]); BL=ob(me); BL.scale=(.11,)*3
NX,NZ=30,18; m=70; xs=np.linspace(-1.7,1.7,NX); zs=np.linspace(0.02,2.44,NZ); TB=[Tube('cord',.006,m) for _ in range(NX+NZ)]; C=(.15,1.35)
def surf(x,z,d,t): r=np.hypot(x-C[0],z-C[1]); return 1.0+.5*(1-z/2.44)+d*np.exp(-(np.maximum(0,r-.07)/.30)**1.2)+.02*np.sin(6*x+5*z+t*3)
def d2(t,x,u):
    b=27.55; y=t-b; d=0 if y<0 else .75*(1-math.exp(-5*y))*(.62+.38*math.exp(-2.2*y))*(1+.12*math.sin(16*y)*math.exp(-4*y)); q=np.linspace(0,1,m)
    for i,o in enumerate(TB):
        if i<NX: X_=np.full(m,xs[i]); Z_=.02+2.42*q
        else: X_=-1.7+3.4*q; Z_=np.full(m,zs[i-NX])
        o.set(np.stack([X_,surf(X_,Z_,d,t),Z_],1))
    yb=float(surf(np.array(C[0]),np.array(C[1]),0,t))-.115; BL.location=(C[0],yb+min(0,y)*9.+(d if y>0 else 0),C[1]+(.10*min(0,y)*-1 if y<0 else -.10*(1-math.exp(-2*y)))); BL.rotation_euler=(-9*min(t-26.9,.65+.2*max(0,y)),0,.4); w=smooth(u); view(V3((1.75-.35*w,-1.75+.35*w,1.62))+hand(t,3),V3((.12,.85,1.38)),35)
ANIM['d2']=d2
