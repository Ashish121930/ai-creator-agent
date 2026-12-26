# row 25, seen from outside and inside, and the wall that leaves
em('cw',(1,.52,.17),6.); W_=world((.012,.020,.042),.8); C=Cabin(0,5,hole=2,outer=True); LG=lights(6,2.,.55,(1,.86,.70)); HR_=2; EY=HR_*PIT; HY=C.hy+WP/2; PW,PH=WP*2,1.50
for sd in(1,-1): LG.append(area((sd*1.05,2,.95),(sd,2,3),.8,3,(1,.88,.76),5))
RD=[spot((sd_x,EY-.36,1.60),(sd_x,EY-.12,.7),7,1.1,(1,.88,.72),.03,.8) for sd_x in(.53,1.01,1.49)]
for k in C.door: C.drop(k,3,.42)
KID=Pax('boy',(.42,.44,.46)); MOM=Pax('mother',(.20,.085,.09)); WOM=Pax('wom0',(.10,.17,.16)); BK=Pax('man1',(.05,.055,.06)); 
for n,p in WOM.a.parts.items():   # darker hair, so the two women do not look alike
    if n[:4]!='eye_' and str(WOM.a.d[n+'/mat']).startswith('hair'):
        for q in p[0].data.materials[0].node_tree.nodes:
            if q.type=='MIX': q.inputs[7].default_value=(.10,.085,.08,1)
            if q.type=='BSDF_PRINCIPLED' and not q.inputs[0].links: q.inputs[0].default_value=(.008,.007,.006,1)
BUN=[p[0] for n,p in MOM.a.parts.items() if n[:4]!='eye_' and str(MOM.a.d[n+'/mat']).startswith('hair:')]; print('bun',len(BUN))
# the plug: panels already in C.plug; make it one piece that can fly, plus the frame it leaves
pl=empty((1.86,HY,1.0)); bpy.context.view_layer.update()
for o in C.plug: o.parent=pl; o.location=Vector(o.location)-Vector((1.86,HY,1.0))
p=P_(); z0,z1=.12,1.60
for y in(HY-PW/2,HY+PW/2): p.tube('primer',[(xi(z,1.86),y,z) for z in np.linspace(z0,z1,18)],.030,8); p.tube('alu',[(xi(z,1.90),y,z) for z in np.linspace(z0,z1,18)],.012,8)
for z in(z0,z1): p.rbox('primer',(xi(z,1.86),HY,z),(.09,PW,.05),.008,2)
rg=random.Random(8)
for i in range(80):   # torn insulation round the edge
    e=i%4; s_=rg.uniform(-1,1); y,z=(HY+s_*PW/2,z1 if e==0 else z0) if e<2 else (HY+(PW/2 if e==2 else -PW/2),.86+s_*.72); n=Vector((0,(HY-y),(.86-z))).normalized(); a=rg.uniform(.02,.09); c_=Vector((xi(z,1.85),y,z)); t_=Vector((0,-n.z,n.y))*rg.uniform(.02,.06); q=Vector((rg.uniform(.02,.12),0,0)); p.add([c_-t_,c_+t_,c_+t_*.6+n*a+q,c_-t_*.5+n*a*rg.uniform(.6,1.1)+q],[(0,1,2,3)],('insul','primer','insul')[i%3],False)
FRM=ob(p.make('frame')); ob(hull_mesh(C.Y0,C.Y1)); _q=P_(); [_q.add([(xi(z,RO-.006),y,z) for y in(HY-PW/2-.01,HY+PW/2+.01) for z in np.linspace(za,zb,14)],[(k,k+1,15+k,14+k) for k in range(13)],'skinout') for za,zb in((0,.14),(1.60,2.21))]; ob(_q.make('sill')); hs=C.seat[1,HR_]; hs.data=row_mesh((2,))
# loose things sucked out
fly_=[]; q=random.Random(5)
pm=P_().rbox('paper',(0,0,0),(.21,.28,.001),0,1).make('sheet'); mg=P_().rbox('magazine',(0,0,0),(.20,.27,.006),.001,1).make('mag'); cu=P_().lathe('strap',[(0,0),(.026,0),(.036,.09),(.034,.09),(.025,.003),(0,.003)],24).make('cup')
for i in range(34): o=ob((pm,pm,mg,pm,cu)[i%5]); a=Vector((q.uniform(-.6,1.2),HY+q.uniform(-1.9,1.6),q.uniform(.6,1.6))); fly_.append((o,a,q.uniform(-.2,2.6),Vector((q.uniform(-9,9),q.uniform(-9,9),q.uniform(-9,9))),q.uniform(.7,1.3)))
def debris(t,t0,on=True):
    for o,a,d,w,s_ in fly_:
        x=t-t0-d; o.hide_render=not on or x<0 or x>1.6
        if o.hide_render: continue
        b=Vector((1.9,HY+.1,1.0)); u=min(1,(x*1.6*s_)**1.8); p_=a.lerp(b,u)+Vector((0,.15*math.sin(9*x+a.z*5),.10*math.sin(7*x+a.y*4)))*(1-u)
        if u>=1: y=x-1/(1.6*s_); p_=b+Vector((3*y+.5*math.sin(a.z*9)*y,26*y,-.8*y))
        o.location=p_; o.rotation_euler=w*x
        if (p_-Vector((.45,HY+.92,1.42))).length<.75: o.hide_render=True
# mist that condenses at the hole
class Mist:
    def __init__(s):
        me=P_().rbox('mist_',(0,0,0),(1,1,1),0,1) if 'mist_' in MT else None; m=bpy.data.materials.new('mist'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); n=nt.nodes; l=nt.links; tc=n.new('ShaderNodeTexCoord'); ln=n.new('ShaderNodeVectorMath'); ln.operation='LENGTH'; l.new(tc.outputs['Object'],ln.inputs[0]); a=n.new('ShaderNodeMapRange'); a.interpolation_type='SMOOTHERSTEP'; a.inputs[1].default_value=.5; a.inputs[2].default_value=.05; l.new(ln.outputs['Value'],a.inputs[0]); mp=n.new('ShaderNodeMapping'); g=n.new('ShaderNodeNewGeometry'); l.new(g.outputs[0],mp.inputs[0]); z=n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=2.4; z.inputs['Detail'].default_value=2; l.new(mp.outputs[0],z.inputs[0]); b=n.new('ShaderNodeMapRange'); b.inputs[1].default_value=.40; b.inputs[2].default_value=.72; l.new(z.outputs[0],b.inputs[0]); mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; l.new(a.outputs[0],mu.inputs[0]); l.new(b.outputs[0],mu.inputs[1]); m2=n.new('ShaderNodeMath'); m2.operation='MULTIPLY'; l.new(mu.outputs[0],m2.inputs[0]); s.d=m2.inputs[1]; s.l=mp.inputs['Location']; v=n.new('ShaderNodeVolumeScatter'); v.inputs['Color'].default_value=(.9,.95,1,1); v.inputs['Anisotropy'].default_value=.3; l.new(m2.outputs[0],v.inputs['Density']); o=n.new('ShaderNodeOutputMaterial'); l.new(v.outputs[0],o.inputs['Volume']); MT['mist']=m; s.o=ob(P_().rbox('mist',(0,0,0),(1,1,1),0,1).make('mistbox'))
    def set(s,loc,sc,den,mv): s.o.location=loc; s.o.scale=sc; s.d.default_value=den; s.l.default_value=mv; s.o.hide_render=den<.02
MI=Mist(); S.cycles.volume_step_rate=3
moon=area((9,-3,6),(1.9,HY,1),4,170,(.50,.66,1)); rim=area((5,6,1.0),(1.9,HY,1),2,22,(1,.62,.34)); KF=area((.62,EY-1.0,1.55),(1.15,EY-.1,1.15),.3,5,(1,.9,.78))
# far city lights for the outside views and through the hole
g=np.random.default_rng(3); n=5200; a=g.uniform(-pi*.5,pi*.5,n); d=g.uniform(500,6000,n)**1.0; P=np.c_[1.9+d*np.cos(a),d*np.sin(a),-1500+0*d]; s_=g.uniform(2,5.5,n)[:,None]; e=np.array([[1,0,0],[-.5,.87,0],[-.5,-.87,0],[0,0,1.5]]); V=(P[:,None]+e[None]*s_[:,None]).reshape(-1,3); F=(np.array([(0,1,3),(1,2,3),(2,0,3)])[None]+np.arange(n)[:,None,None]*4).reshape(-1,3); me=bpy.data.meshes.new('cl'); me.from_pydata(V.tolist(),[],F.tolist()); me.materials.append(MT['cw']); CT=ob(me); CT.visible_diffuse=False; CT.visible_shadow=False
TB=50.74
def gone(t):
    x=max(0,t-TB); pl.location=Vector((1.86,HY,1.0))+Vector((4.6*x-.4*x*x,1.2*x+15*x*x,1.1*x-1.2*x*x)); pl.rotation_euler=(1.6*x,1.5*x,2.6*x); FRM.hide_render=x<=0
    for o in list(pl.children): o.hide_render=x>1.6
def masks(t,t0,wind=0.):
    for (sd,r_),ms in C.masks.items():
        C.opendoor((sd,r_),1.75*smooth((t-t0+.3)/.2))
        for i,m in enumerate(ms): w=wind*max(0,1-abs(r_*PIT-HY)/3.2); m.hang(t,t0+.05*i+.03*r_,1.,(w*(.45 if sd>0 else .8)+.12*w*math.sin(23*t+i+r_),w*.9*np.sign(HY-r_*PIT)+.12*w*math.sin(19*t+i*2)))
def people(t,mode=0,wind=0.):
    KID.sit(t,(1.49,EY,0),lk=(.55 if mode==0 else .15,.02),seed=2,lean=-.14,shake=wind,mor={'worry':.8*wind},shift=(-.03,-.02,.07)); MOM.sit(t,(1.01,EY,0),lk=(.30 if mode==0 else .75,.05),seed=5,lean=-.14,shake=wind,mor={'worry':.8*wind},L=None if mode==0 else (1.40,EY-.24,.92),R=None if mode==0 else (1.28,EY-.27,1.05)); WOM.sit(t,(.53,EY,0),lk=(-.05 if mode==0 else .5,.10),seed=8,lean=-.14,shake=wind,mor={'worry':.6*wind})
    BK.sit(t,(.53,EY+PIT,0),seed=9,lk=(0,.1),shake=wind)
    HD.hide_render=False; HD.location=(1.49,EY+.345,1.095); HD.rotation_euler=(-.20,0,0); SHT.hide_render=True; BK.a.show(mode==0); BUN and [setattr(o,'hide_render',True) for o in BUN]
def e1(t,x,u):   # through the window
    gone(0); masks(0,99); debris(0,99,False); MI.set((0,0,0),(1,1,1),0,(0,0,0)); people(t); moon.data.energy=110; KF.data.energy=9; wy=C.hy-WP; w=hand(t,2)
    KID.sit(t,(1.49,EY,0),lk=(1.05-.35*smooth((t-40.6)/1.3),.0),seed=2,lean=-.14,shift=(.0,-.03,.09)); view(Vector((2.86-.42*smooth(u),wy-.13+.14*u,1.20))+w,(1.50,EY-.06,1.10),38,3.5,1.38-.38*smooth(u))
def e2(t,x,u):   # window seat, middle, aisle
    gone(0); masks(0,99); debris(0,99,False); MI.set((0,0,0),(1,1,1),0,(0,0,0)); people(t); LG[0].data.energy=66*.55; v=smooth((t-43.6)/2.1); KF.data.energy=4.4-1.7*v; a=Vector((1.30,EY-.10,1.11)).lerp(Vector((.60,EY-.10,1.16)),v); c_=Vector((1.02,EY-.88,1.47)).lerp(Vector((.24,EY-.98,1.42)),v); KF.location=c_+Vector((-.25,.05,.25)); aim(KF,a); view(c_+hand(t,1.2),a,33,2.8)
def e3(t,x,u):   # the wall behind his window
    x_=max(0,t-49.2)/1.45; s=.0035*x_*x_; gone(0); masks(0,99); debris(0,99,False); MI.set((0,0,0),(1,1,1),0,(0,0,0)); people(t); pl.location+=Vector((.020*x_**2+s*math.sin(71*t),s*math.sin(83*t),0)); FRM.hide_render=False; KF.data.energy=4.5; KF.location=(.50,EY-.75,1.75); aim(KF,(1.5,EY+.1,1.1))
    KID.sit(t,(1.49,EY,0),lk=(.35-.9*smooth((t-49.75)/.45),.0),seed=2,lean=-.14,shift=(-.02,-.02,.07),mor={'worry':.9*smooth((t-49.6)/.5)},shake=.5*x_)
    LG[0].data.energy=66*.55*(1-.55*(x_>0)*(math.sin(47*t)>.55)); k=smooth((t-48.5)/.8); w=hand(t,1.2+7*x_); view(Vector((.74+.20*smooth(u),EY-.70+.08*u,1.42-.03*u))+w,Vector((1.52,EY+.02,1.13)).lerp(Vector((1.72,HY-.14,.92)),smooth(u)*.62),31+6*smooth(u),2.6,.98+.42*k)
def e4(t,x,u):   # from outside
    gone(t); k=max(0,t-TB); masks(t,TB+.10,.9); people(t,1,.8 if k>0 else 0); debris(t,TB+.02,k>0); moon.data.energy=170; KF.data.energy=4; MI.set((2.9,HY+1.6+1.2*min(k,1),1.0),(3.0,5.2,2.2),2.6*math.exp(-1.5*k)*(k>0)+.28*(k>0),(0,-24*t,0)); h=.05*math.exp(-2.5*k)*(k>0)+.004; LG[0].data.energy=66*.55*(1+.5*(k>0)*math.sin(40*t)*math.exp(-3*k)); C.ends[1].hide_render=False
    view(Vector((6.3-1.1*smooth(u),HY-2.3+3.7*smooth(u),1.60))+Vector((h*math.sin(61*t),h*math.sin(53*t),h*math.cos(71*t))),(1.9,HY+.35-.10*u,1.03),32,None)
def seat_twist(t):
    a=smooth((t-55.6)/1.2); return a
SR=C.seat[1,HR_]; HB=None; _p=P_(); headrest(_p,lambda x,y,z:Vector((x,y,z-.665)),Matrix.Identity(3)); HD=ob(_p.make('hr'))
def e5(t,x,u):   # inside: the wind takes the headrest
    gone(99); [setattr(o,'hide_render',True) for o in pl.children]; masks(t,50.8,1.); people(t,1,1.); debris(t,53.2+.0); debris(t,54.1) if x<1.2 else debris(t,55.0); KF.data.energy=5; k=max(0,t-54.95); HD.hide_render=False; q0=Vector((1.49,EY+.20+.145,.44+.655)); q=q0.lerp(Vector((2.3,HY+.35,1.05)),min(1,(k*2.4)**2)); y=max(0,k-.42); HD.location=q+Vector((4*y,28*y,0)); HD.rotation_euler=(-.2-5*k,4*k,7*k); MI.set((1.6,HY,1.0),(1.6,2.4,1.9),.55,(0,-14*t,3*t))
    s=.012; view(Vector((.42+.08*u,HY+.92,1.42))+Vector((s*math.sin(57*t),s*math.sin(49*t+1),s*math.sin(66*t+2))),(1.72,HY-.14,1.06),25,4.,1.5)
_c=bpy.data.meshes.new('shirt'); SHN=34
def shirt_pts(t):
    P=[]
    for j in range(SHN+1):
        for i in range(SHN+1):
            u=2*i/SHN-1; v=j/SHN; w=.25+.02*v if v>.28 else .25+.20*(1-v/.28)*smooth((.30-v)/.10); w=.25 if v>.30 else .43; X=u*w; Y=v*.62-(0 if abs(u)<.35 else .12*(abs(u)-.35)*(v<.30)*1.4); b=.045*math.sin(5*u+13*t)+.055*math.sin(5*v-15*t+2*u)+.010*math.sin(21*v+9*u-25*t); P.append((X*(1-.12*math.sin(6*v-9*t)**2),Y,b))
    return P
_c.from_pydata(shirt_pts(0),[],[(j*(SHN+1)+i,j*(SHN+1)+i+1,(j+1)*(SHN+1)+i+1,(j+1)*(SHN+1)+i) for j in range(SHN) for i in range(SHN)]); _c.polygons.foreach_set('use_smooth',[True]*len(_c.polygons)); _c.materials.append(sm('tee',(.62,.64,.66),.9)); SHT=ob(_c); SHT.modifiers.new('t','SOLIDIFY').thickness=.003
def e6(t,x,u):   # outside again: a shirt goes past into the dark
    gone(99); [setattr(o,'hide_render',True) for o in pl.children]; masks(t,50.8,1.); people(t,1,1.); [p_.a.show(False) for p_ in(KID,)]; debris(t,56.2); KF.data.energy=4; HD.hide_render=True; SHT.hide_render=False; y=x-.12; SHT.hide_render=y<0; SHT.location=Vector((1.9+1.5*y,HY+.2+.7*y+.95*y*y,1.12+.16*math.sin(4*y)+.05*y)); SHT.rotation_euler=(.9+2.1*y,.6*math.sin(5*y)+.4,1.0+1.5*y); _c.vertices.foreach_set('co',np.array(shirt_pts(t),np.float32).ravel()); _c.update(); moon.data.energy=170; rim.data.energy=6; MI.set((2.7,HY+2.2,1.0),(2.4,5.2,2.0),.35,(0,-24*t,0)); s=.012
    view(Vector((5.9,HY+3.0+.8*u,1.45))+Vector((s*math.sin(57*t),s*math.sin(49*t),s*math.cos(61*t))),(2.2+.5*u,HY+.55+.9*u,1.08),32,None)
HD.hide_render=True; SHT.hide_render=True; ANIM.update(e1=e1,e2=e2,e3=e3,e4=e4,e5=e5,e6=e6); EXPO=.95
