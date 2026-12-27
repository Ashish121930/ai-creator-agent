# row 25, seen from outside and inside, and the wall that leaves
em('cw',(1,.52,.17),6.); W_=world((.012,.020,.042),.8); C=Cabin(0,5,hole=2,outer=True); LG=lights(6,2.,.55,(1,.86,.70)); HR_=2; EY=HR_*PIT; HY=C.hy+WP/2; PW,PH=WP*2,1.50
for sd in(1,-1): LG.append(area((sd*1.05,2,.95),(sd,2,3),.8,3,(1,.88,.76),5))
RD=[spot((sd_x,EY-.36,1.60),(sd_x,EY-.12,.7),7,1.1,(1,.88,.72),.03,.8) for sd_x in(.53,1.01,1.49)]
for k in C.door: C.drop(k,3,.42)
KID=Pax('teen'); MOM=Pax('mom'); WOM=Pax('ais'); BK=Pax('dad'); BUN=[]
# the plug: panels already in C.plug; make it one piece that can fly, plus the frame it leaves
pl=empty((1.86,HY,1.0)); bpy.context.view_layer.update()
for o in C.plug: o.parent=pl; o.location=Vector(o.location)-Vector((1.86,HY,1.0))
p=P_(); z0,z1=.12,1.60
for y in(HY-PW/2,HY+PW/2): p.tube('primer',[(xi(z,1.86),y,z) for z in np.linspace(z0,z1,18)],.030,8); p.tube('alu',[(xi(z,1.90),y,z) for z in np.linspace(z0,z1,18)],.012,8)
for z in(z0,z1): p.rbox('primer',(xi(z,1.86),HY,z),(.09,PW,.05),.008,2)
rg=random.Random(8)
for i in range(80):   # torn insulation round the edge
    e=i%4; s_=rg.uniform(-1,1); y,z=(HY+s_*PW/2,z1 if e==0 else z0) if e<2 else (HY+(PW/2 if e==2 else -PW/2),.86+s_*.72); n=Vector((0,(HY-y),(.86-z))).normalized(); a=rg.uniform(.02,.09); c_=Vector((xi(z,1.85),y,z)); t_=Vector((0,-n.z,n.y))*rg.uniform(.02,.06); q=Vector((rg.uniform(.02,.12),0,0)); p.add([c_-t_,c_+t_,c_+t_*.6+n*a+q,c_-t_*.5+n*a*rg.uniform(.6,1.1)+q],[(0,1,2,3)],('insul','primer','insul')[i%3],False)
FRM=ob(p.make('frame')); ob(hull_mesh(C.Y0,C.Y1)); _q=P_(); [_q.add([(xi(z,RO-.006),y,z) for y in(HY-PW/2-.01,HY+PW/2+.01) for z in np.linspace(za,zb,14)],[(k,k+1,15+k,14+k) for k in range(13)],'skinout') for za,zb in((0,.14),(1.60,2.21))]; _y0=min(HY-WP/2+k_*WP-WP/2 for sd_,k_ in C.side if sd_>0); _y1=max(HY-WP/2+k_*WP+WP/2 for sd_,k_ in C.side if sd_>0); print('panels',_y0,_y1,C.Y0,C.Y1); [_q.add([((RO-.004)*math.cos(q_),y,ZC+(RO-.004)*math.sin(q_)) for y in(ya,yb) for q_ in np.linspace(-.6,.72,30)],[(k,k+1,31+k,30+k) for k in range(29)],'skinout') for ya,yb in((C.Y0-.03,_y0+.02),(_y1-.02,C.Y1+.03)) if yb>ya]; setem(MT['winfar'],.35); ob(_q.make('sill')); hs=C.seat[1,HR_]; ROWA=row_mesh((2,)); ROWB=row_mesh((2,),(2,)); hs.data=ROWA; _t=P_(); _t=seat_mesh(head=False); SEAT2=ob(_t.make('seat2'),(1.49,EY,0)); SEAT2.hide_render=True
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
        if (p_-Vector((.45,HY+.92,1.42))).length<.75 or (p_-cam.location).length<1.4: o.hide_render=True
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
    KID.sit(t,(1.49,EY,0),lk=(.55 if mode==0 else .15,.02),seed=2,lean=-.14,shake=wind,mor={'worry':.8*wind},shift=(-.03,-.0,.0)); MOM.sit(t,(1.01,EY,0),lk=(.30 if mode==0 else .75,.05),seed=5,lean=-.14,shake=wind,mor={'worry':.8*wind},L=None if mode==0 else (1.40,EY-.24,.92),R=None if mode==0 else (1.28,EY-.27,1.05)); WOM.sit(t,(.53,EY,0),lk=(-.05 if mode==0 else .5,.10),seed=8,lean=-.14,shake=wind,mor={'worry':.6*wind})
    BK.sit(t,(.53,EY+PIT,0),seed=9,lk=(0,.1),shake=wind)
    HD.hide_render=False; HD.location=(1.49,EY+.345,1.095); HD.rotation_euler=(-.20,0,0); SHT.hide_render=True; BK.a.show(mode==0); BUN and [setattr(o,'hide_render',True) for o in BUN]
def e1(t,x,u):   # through the window
    gone(0); masks(0,99); debris(0,99,False); MI.set((0,0,0),(1,1,1),0,(0,0,0)); people(t); moon.data.energy=110; KF.data.energy=9; wy=C.hy-WP; w=hand(t,2)
    KID.sit(t,(1.49,EY,0),lk=(1.05-.35*smooth((t-40.6)/1.3),.0),seed=2,lean=-.14,shift=(-.01,-.03,-.05)); view(Vector((2.86-.42*smooth(u),wy-.13+.14*u,1.27))+w,(1.50,EY-.06,1.19),38,3.5,1.38-.38*smooth(u))
def e2(t,x,u):   # window seat, middle, aisle
    gone(0); masks(0,99); debris(0,99,False); MI.set((0,0,0),(1,1,1),0,(0,0,0)); people(t); LG[0].data.energy=66*.55; v=smooth((t-43.6)/2.1); KF.data.energy=4.4-1.7*v; a=Vector((1.27,EY-.10,1.19)).lerp(Vector((.60,EY-.10,1.16)),v); c_=Vector((.98,EY-.95,1.50)).lerp(Vector((.24,EY-.98,1.42)),v); KF.location=c_+Vector((-.25,.05,.25)); aim(KF,a); view(c_+hand(t,1.2),a,33,2.8)
def e3(t,x,u):   # the wall behind his window
    x_=max(0,t-49.2)/1.45; s=.0035*x_*x_; gone(0); masks(0,99); debris(0,99,False); MI.set((0,0,0),(1,1,1),0,(0,0,0)); people(t); pl.location+=Vector((.020*x_**2+s*math.sin(71*t),s*math.sin(83*t),0)); FRM.hide_render=False; KF.data.energy=4.5; KF.location=(.50,EY-.75,1.75); aim(KF,(1.5,EY+.1,1.1))
    KID.sit(t,(1.49,EY,0),lk=(.35-.9*smooth((t-49.75)/.45),.0),seed=2,lean=-.14,shift=(-.02,0,0),mor={'worry':.9*smooth((t-49.6)/.5)},shake=.5*x_)
    LG[0].data.energy=66*.55*(1-.55*(x_>0)*(math.sin(47*t)>.55)); k=smooth((t-48.5)/.8); w=hand(t,1.2+7*x_); view(Vector((.74+.20*smooth(u),EY-.70+.08*u,1.42-.03*u))+w,Vector((1.52,EY+.02,1.13)).lerp(Vector((1.72,HY-.14,.92)),smooth(u)*.62),31+6*smooth(u),2.6,.98+.42*k)
def e4(t,x,u):   # from outside
    gone(t); k=max(0,t-TB); masks(0,99); people(t,1,.8 if k>0 else 0); debris(t,TB+.02,k>0); moon.data.energy=170; KF.data.energy=4; MI.set((2.9,HY+1.6+1.2*min(k,1),1.0),(3.0,5.2,2.2),2.6*math.exp(-1.5*k)*(k>0)+.28*(k>0),(0,-24*t,0)); h=.05*math.exp(-2.5*k)*(k>0)+.004; LG[0].data.energy=66*.55*(1+.5*(k>0)*math.sin(40*t)*math.exp(-3*k)); C.ends[1].hide_render=False
    view(Vector((6.3-1.1*smooth(u),HY-2.3+3.7*smooth(u),1.60))+Vector((h*math.sin(61*t),h*math.sin(53*t),h*math.cos(71*t))),(1.9,HY+.35-.10*u,1.03),32,None)
def seat_twist(t):
    a=smooth((t-55.6)/1.2); return a
SR=C.seat[1,HR_]; HB=None; _p=P_(); headrest(_p,lambda x,y,z:Vector((x,y,z-.665)),Matrix.Identity(3)); HD=ob(_p.make('hr'))
def e5(t,x,u):   # inside: the wind takes the headrest
    gone(99); [setattr(o,'hide_render',True) for o in pl.children]; masks(0,99); people(t,1,1.); debris(t,53.2+.0); debris(t,54.1) if x<1.2 else debris(t,55.0); KF.data.energy=5; k=max(0,t-54.95); HD.hide_render=False; q0=Vector((1.49,EY+.20+.145,.44+.655)); q=q0.lerp(Vector((2.3,HY+.35,1.05)),min(1,(k*2.4)**2)); y=max(0,k-.42); HD.location=q+Vector((4*y,28*y,0)); HD.rotation_euler=(-.2-5*k,4*k,7*k); MI.set((1.6,HY,1.0),(1.6,2.4,1.9),.55,(0,-14*t,3*t))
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
    gone(99); [setattr(o,'hide_render',True) for o in pl.children]; masks(0,99); people(t,1,1.); [p_.a.show(False) for p_ in(KID,)]; debris(t,56.2); KF.data.energy=4; HD.hide_render=True; SHT.hide_render=False; y=x-.12; SHT.hide_render=y<0; SHT.location=Vector((1.9+1.5*y,HY+.2+.7*y+.95*y*y,1.12+.16*math.sin(4*y)+.05*y)); SHT.rotation_euler=(.9+2.1*y,.6*math.sin(5*y)+.4,1.0+1.5*y); _c.vertices.foreach_set('co',np.array(shirt_pts(t),np.float32).ravel()); _c.update(); moon.data.energy=170; rim.data.energy=6; MI.set((2.7,HY+2.2,1.0),(2.4,5.2,2.0),.35,(0,-24*t,0)); s=.012
    view(Vector((5.9,HY+3.0+.8*u,1.45))+Vector((s*math.sin(57*t),s*math.sin(49*t),s*math.cos(61*t))),(2.2+.5*u,HY+.55+.9*u,1.08),32,None)

# ---------- after the blowout
AF=Pax('afm'); OL=Pax('old'); AS=Pax('asf'); XT=[AF,OL,AS]
def base(t,wind=1.,md=-20.,seats='a',crew=(),front=False):
    """hole open, everything reset"""
    gone(99); [setattr(o,'hide_render',True) for o in pl.children]; masks(t,md,wind); C.seat[1,1].hide_render=False; [setattr(o.data,'energy',2.5) for o in RD]; (front or (C.opendoor((1,1),0),[m_.show(False) for m_ in C.masks[1,1]])); debris(0,99,False); HD.hide_render=True; SHT.hide_render=True; hs.data=ROWA if seats=='a' else ROWB; SEAT2.hide_render=seats=='a'; SEAT2.location=(1.49,EY,0); SEAT2.rotation_euler=(0,0,.42)
    for p in(KID,MOM,WOM,BK,*XT): p.a.show(p in crew)
    MI.set((1.7,HY,1.0),(1.4,2.0,1.8),.25*wind,(0,-12*t,3*t)); KF.location=(.45,EY-1.05,1.70); aim(KF,(1.1,EY,1.1)); KF.data.energy=9; moon.data.energy=130; rim.data.energy=22; LG[0].data.energy=66*.55
def shk(t,s): return Vector((s*math.sin(57*t),s*math.sin(49*t+1),s*math.sin(66*t+2)))
def hold3(t,kidl,moml,wind=.8,rz=.35,**k):
    """the boy twisted toward the hole, his mother's arms round him"""
    SX=np.array([1.49,EY,0]); return SX
RSK=lambda x,y,z:np.array([x,y,z])
ARM=dict(L=(1.60,EY-.20,1.02),R=(1.34,EY-.36,.98))
def mk(i,r_=HR_): return C.masks[1,r_][i]
def loose(i,t,ph=0):  # one mask blown on its hose, kept clear of faces
    m=mk(i); return m
def e7(t,x,u):   # the seat turns toward the dark
    base(t,1.,99,'b',(KID,MOM,WOM)); debris(t,57.6); a=smooth(x/1.5); rz=.95*a; SEAT2.rotation_euler=(0,.04*math.sin(31*t),rz); SEAT2.location=(1.49+.02*math.sin(27*t),EY+.02*a,0)
    KID.sit(t,(1.49+.03*a,EY,0),rz,lk=(.35,.05),seed=2,lean=-.14-.10*a,shake=1.6,mor={'worry':.9,'open':.5},L=(1.60,EY-.36,.72),R=(1.40,EY-.40,.72)); MOM.sit(t,(1.01,EY,0),.35*a,lk=(.75,.05),seed=5,lean=-.10,shake=1.1,mor={'worry':.9,'open':.4*a},L=(1.30,EY-.26,.98),R=(1.22,EY-.34,.95)); WOM.sit(t,(.53,EY,0),lk=(.6,.05),seed=8,shake=1.,mor={'worry':.8})
    view(Vector((.58-.05*u,EY-.98+.05*u,1.55))+shk(t,.008),(1.38+.05*u,EY+.06,1.06),29,3.2)
def e8(t,x,u):   # she grabs him round the body
    base(t,1.,99,'b',(KID,MOM,WOM)); a=smooth(x/.7); b=smooth((x-.9)/1.3); rz=.95-.55*b; SEAT2.rotation_euler=(0,.03*math.sin(31*t),rz+.1); dx=-.12*b
    KID.sit(t,(1.51+dx,EY,0),rz,lk=(-.1-.5*b,.15),seed=2,lean=-.10,roll=.10+.18*b,shake=1.4,mor={'worry':1.,'open':.4},L=(1.52+dx,EY-.36,.80),R=(1.30+dx,EY-.36,.86)); h=KID.head()
    c_=np.array([1.51+dx*1.4,EY+.02,1.0]); MOM.sit(t,(1.03,EY,0),.55*a,lk=(.55,-.02),seed=5,lean=-.02,roll=-.22*a-.05*b,shake=1.1,mor={'worry':1.},L=np.array([1.30,EY-.28,.95])*(1-a)+(c_+[-.06,.10,.10])*a,R=np.array([1.22,EY-.34,.9])*(1-a)+(c_+[-.10,-.22,.02])*a,lp=(.3,.3,-.8),rp=(-.6,-.5,-.8)); WOM.sit(t,(.53,EY,0),lk=(.7,.02),seed=8,shake=1.,mor={'worry':.8})
    view(Vector((.66+.10*u,EY-.95+.06*u,1.55-.02*u))+shk(t,.007),(1.28,EY-.02,1.11),32+5*u,3.0)
def pose3(t,wa,ka,ma,wl=(0,0),ml=(.6,.0),wr=0.,wR=None,wL=None,shake=.8,wsh=(0,0,0),mL=None,mR=None):
    """woman, mother, son; masks on when wa/ka/ma"""
    SEAT2.rotation_euler=(0,.02*math.sin(31*t),.38); KID.sit(t,(1.36,EY,0),.12,lk=(-.35,.12),seed=2,lean=-.10,roll=.22,shake=shake,mor={'worry':.9},L=(1.46,EY-.34,.76),R=(1.24,EY-.36,.80)); MOM.sit(t,(.99,EY+.01,0),.30,lk=ml,seed=5,lean=-.06,roll=-.10,shake=shake,mor={'worry':.9},L=mL or (1.36,EY+.08,1.10),R=mR or (1.36,EY-.26,.92),lp=(.3,.3,-.8),rp=(-.6,-.5,-.8)); WOM.sit(t,(.53,EY,0),lk=wl,seed=8,lean=-.12,roll=wr,shake=shake*.8,mor={'worry':.6,'squint':.3},R=wR,L=wL,shift=wsh)
    for on,p,i in((wa,WOM,0),(ma,MOM,1),(ka,KID,2)):
        if on: p.wear(mk(i),t,.12*math.sin(17*t+i))
def f1(t,x,u):   # masks fall out of the ceiling
    base(t,.9,64.32,'b',(KID,MOM,WOM)); pose3(t,0,0,0,wl=(.2,-.25)); view(Vector((.42,EY-1.00+.06*u,1.22))+shk(t,.006),(.98,EY-.12,1.50-.10*smooth(x/.9)),27,3.0); KF.location=(.4,EY-1.1,1.2); aim(KF,(1,EY,1.6)); KF.data.energy=10
def rch(p,P,sd):
    """wrist position whose fingers touch P"""
    sh=p.a.Pw[p.a.I[('Left' if sd=='L' else 'Right')+'Arm']]; d=np.asarray(P)-sh; return np.asarray(P)-d/np.linalg.norm(d)*.125+np.array([0,0,-.015])
def grab(p,m,a,b,t,side,rest,kw):
    """hand goes to the mask (a), mask goes to the face (b)"""
    h=np.array(m.e.location); f,q=p.face(); P=h*(1-b)+f*b; return P,q
def carry(m,P,q0,q,b,t): m.show(True); m.band(b>.9); m.at(P,q0.slerp(q,b),slack=.35*(1-b),t=t,bagsw=(-1.62*b,0))
QH=Euler((-.15,.1,.3)).to_quaternion()
def f2(t,x,u,close=False):   # the woman on the aisle takes hers
    base(t,.55,64.32,'b',(KID,MOM,WOM)); m=mk(0); a=smooth((t-66.3)/.9); b=smooth((t-68.9)/.9); h=np.array(m.e.location); T=np.array([.80,EY-.24,1.24]); P=h*(1-a)+T*a
    pose3(t,0,0,0,wl=(.42*(1-b),-.20+.15*b)); f,q=WOM.face(); P=P*(1-b)+f*b; L_=np.array([.62,EY-.32,.74])*(1-a)+(rch(WOM,P,'L')*(1-b)+(P+np.array([.05,.03,-.085]))*b)*a; R_=np.array([.44,EY-.32,.74])*(1-smooth((t-68.8)/.7))+(P+np.array([-.055,.02,-.07]))*smooth((t-68.8)/.7); w=smooth((t-69.75)/.75); L_=L_*(1-w)+np.array([.63,EY-.34,.74])*w; R_=R_*(1-w)+np.array([.45,EY-.34,.74])*w; pose3(t,0,0,0,wl=(.42*(1-b),-.20+.15*b),wL=L_,wR=R_); f,q=WOM.face(); carry(m,h*(1-a)+T*a if b<=0 else T*(1-b)+f*b,QH,q,b,t)
    if close: view(Vector((.10+.03*u,EY-.86+.05*u,1.36))+shk(t,.004),(.60,EY-.12,1.20),40,2.8)
    else: view(Vector((.18+.06*u,EY-1.18+.12*u,1.46))+shk(t,.005),(.80,EY-.10,1.17),31,3.0)
F2_=f2
def f3(t,x,u): _nb(); F2_(t,x,u,True)
def f4(t,x,u):   # reaches across, puts one on the boy
    base(t,.5,64.32,'b',(KID,MOM,WOM)); m=mk(2); a=smooth((t-71.3)/.8); g=smooth((t-72.2)/1.2); r_=.42*smooth((t-71.2)/1.5)*(1-smooth((t-74.5)/.8)); h=np.array(m.e.location); pose3(t,1,0,0,ml=(.7,.05),wl=(.7,-.05),wr=r_); f,q=KID.face(); T=np.array([.98,EY-.32,1.22]); P=(h*(1-a)+T*a)*(1-g)+f*g; w=smooth((t-74.4)/.6); L_=(np.array([.62,EY-.32,.74])*(1-a)+rch(WOM,P,'L')*a)*(1-w)+np.array([.95,EY-.36,.95])*w
    pose3(t,1,0,0,ml=(.7,.05),wl=(.7,-.05),wr=r_,wL=L_,wR=(.72,EY-.40,.92),wsh=(.10*r_/.42,-.04*r_/.42,0)); f,q=KID.face(); carry(m,(h*(1-a)+T*a)*(1-g)+f*g,QH,q,g,t); view(Vector((.62+.12*u,EY-1.22+.10*u,1.50))+shk(t,.005),(1.05+.08*u,EY-.08,1.12),31,3.2)
def f5(t,x,u):   # turns the mother's face and does hers
    base(t,.45,64.32,'b',(KID,MOM,WOM)); m=mk(1); a=smooth((t-75.5)/.7); g=smooth((t-76.9)/.8); y=.7-1.15*smooth((t-75.9)/.9); h=np.array(m.e.location); r_=.24; ML=(y,.02); pose3(t,1,1,0,ml=ML,wl=(.62,-.05),wr=r_); f,q=MOM.face(); hd=MOM.head(); T=np.array([.78,EY-.36,1.16]); P=(h*(1-a)+T*a)*(1-g)+f*g; ck=hd+np.array([-.175,-.135,-.045])
    R_=np.array([.44,EY-.32,.74])*(1-a)+ck*a; L_=np.array([.66,EY-.34,.80])*(1-a)+rch(WOM,P,'L')*a; w=smooth((t-78.0)/.4); pose3(t,1,1,0,ml=ML,wl=(.62,-.05),wr=r_,wL=L_*(1-w)+np.array([.75,EY-.36,.9])*w,wR=R_*(1-w)+np.array([.5,EY-.34,.8])*w); f,q=MOM.face(); carry(m,(h*(1-a)+T*a)*(1-g)+f*g,QH,q,g,t); view(Vector((.42+.05*u,EY-1.00+.04*u,1.42))+shk(t,.004),(.86,EY-.10,1.17),37,2.8)
def f6(t,x,u):   # all three
    base(t,.6,-20,'b',(KID,MOM,WOM)); debris(t,79.0); pose3(t,1,1,1,ml=(.2,.02),wl=(.15,.02)); view(Vector((.62-.02*u,EY-1.10+.12*u,1.54))+shk(t,.005),(.95,EY,1.09),30,4)
def k1(t,x,u):   # still breathing, a hole beside them
    base(t,1.,-20,'b',(KID,MOM,WOM)); pose3(t,1,1,1,ml=(.35,.05),wl=(.25,.02)); moon.data.energy=170; view(Vector((.12+.10*u,EY-.98+.08*u,1.50))+shk(t,.006),(1.50,EY+.32,1.02),27,4,1.4)
def m1(t,x,u):   # down the aisle toward the hole
    base(t,.8,-20,'b',(AF,OL,AS),True); 
    for n,(p,sd,r_,i) in enumerate(((AF,-1,1,0),(OL,1,0,0),(AS,-1,0,1))): p.sit(t,(sd*(.53,1.01,1.49)[i],r_*PIT,0),lk=(sd*-.25,.02),seed=n+20,shake=.3); q_=C.masks[sd,r_][0]; p.wear(q_,t)
    a=smooth(u); view(Vector((-.05+.12*a,-.56+.86*a,1.62))+hand(t,2.),Vector((.25,EY+.6,1.10)).lerp(Vector((1.75,HY,1.02)),smooth((u-.40)/.55)),24+3*a,4,2.8); KF.data.energy=3
def m2(t,x,u):   # one thought: what if the next panel goes
    base(t,.35,-20,'b',(KID,MOM,WOM)); y=.65+.30*smooth((x-2.2)/1.0); pose3(t,1,1,1,ml=(y,-.02),wl=(.1,.06),shake=.35); view(Vector((.60+.06*u,EY-.92+.10*u,1.40))+shk(t,.002),(1.16+.05*u,EY-.06,1.14),38+4*u,2.8)
def m3(t,x,u):   # the panel next to it
    base(t,.35,-20,'b',(KID,MOM)); pose3(t,1,1,1,shake=.3); q=C.side[1,-1]; r_=.0035*(1+2*smooth(u)); q.location=SD0+Vector((r_*math.sin(67*t)-.004,r_*math.sin(59*t),r_*math.cos(71*t))); KF.location=(.8,HY-1.2,1.5); aim(KF,(1.75,HY-.75,1.1)); KF.data.energy=7; view(Vector((.98+.10*u,HY-1.30+.05*u,1.42))+shk(t,.003),(1.75,HY-.62,1.12),32,3.2)
SD0=Vector(C.side[1,-1].location)
_p=P_(); _p.rbox('strapd',(-.13,0,0),(.22,.048,.004),.001,1); BL1=ob(_p.make('beltL')); _p=P_(); _p.rbox('strapd',(.145,0,0),(.24,.048,.004),.001,1).rbox('steel2',(.012,0,.001),(.05,.030,.003),.001,2); BR1=ob(_p.make('beltR')) if False else ob(_p.make('beltR')); _p=P_(); _p.rbox('steel2',(0,0,0),(.062,.058,.012),.004,3); BK1=ob(_p.make('buck'),(0,0,.004),par=BL1); _p=P_(); _p.rbox('steel',(-.026,0,.002),(.056,.052,.005),.002,3); BK2=ob(_p.make('flap'),(.026,0,.010),par=BL1); BELT=[BL1,BR1,BK1,BK2]; [setattr(o,'hide_render',True) for o in BELT]
def m4(t,x,u):   # the belt comes off
    base(t,.3,-20,'b',(KID,MOM)); [setattr(o,'hide_render',False) for o in BELT]; a=smooth((x-.75)/.35); b=smooth((x-1.15)/.55); z=.665; c_=Vector((1.36,EY-.115,z)); T_=(.42,0,.0)
    BL1.location=c_+Vector((-.05*b,.0,.004*b)); BL1.rotation_euler=(.42,.10*b,0); BR1.location=c_+Vector((.22*b,-.01*b,.03*math.sin(pi*b))); BR1.rotation_euler=(.42,-.25*b,.1*b); BK2.rotation_euler=(0,1.25*a*(1-.6*b),0)
    g=smooth(x/.6); tp=np.array(c_)+[-.030-.05*b,-.025,.030+.05*(1-g)+.05*b]; R_=tp+[-.082+.032*smooth(x/.6)*(1-b),-.035,.050]; pose3(t,1,1,1,ml=(.5,.35),shake=.25,mR=tuple(R_),mL=(1.30,EY+.20,1.15)); KID.sit(t,(1.36,EY,0),.12,lk=(-.35,.12),seed=2,lean=-.10,roll=.22,shake=.25,mor={'worry':.9},L=(1.74,EY+.30,.70),R=(1.40,EY+.30,.78)); KID.wear(mk(2),t,.12*math.sin(17*t+2)); KF.location=(.95,EY-.95,1.45); aim(KF,c_); KF.data.energy=7; C.seat[1,1].hide_render=True; view(Vector((1.24+.05*u,EY-.70,1.10))+shk(t,.0015),c_+Vector((.015,.0,.022)),58,3.2)
def _nb(): [setattr(o,'hide_render',True) for o in BELT]
def m5(t,x,u):   # nobody left in the row
    base(t,1.,-20,'b',(),True); debris(t,205.2); view(Vector((.40-.10*u,EY-1.10-.25*u,1.52))+shk(t,.007),(1.42,EY+.40,1.00),29,4,1.8)
def m6(t,x,u):   # what the crew sees
    base(t,1.,-20,'b',(),True); a=smooth(u); view(Vector((-.06+.06*a,-.50+.45*a,1.62))+shk(t,.004)+hand(t,1.2),(1.18,EY+.45,1.0),25+4*a,4,2.8); KF.data.energy=6
def m8(t,x,u):   # the hole, from outside
    base(t,1.,-20,'b'); moon.data.energy=140; view(Vector((8.6+2.0*u,HY-3.8-1.0*u,2.1))+shk(t,.012),(1.9,HY+.6,1.0),32,None)
def n3(t,x,u):   # two of them had been empty all along (before the blowout)
    base(t,0,9999,'a',(BK,)); gone(0); [setattr(o,'hide_render',False) for o in pl.children]; MI.set((0,0,0),(1,1,1),0,(0,0,0)); HD.hide_render=False; HD.location=(1.49,EY+.345,1.095); HD.rotation_euler=(-.20,0,0); BK.sit(t,(.53,EY+PIT,0),seed=9,lk=(.5,.05)); y=EY+PIT; KF.location=(.5,y-1.0,1.7); aim(KF,(1.25,y,1.0)); view(Vector((.36+.10*u,y-.60,1.58))+hand(t),(1.24+.06*u,y+.10,.92),30,3.2)
def n5(t,x,u):   # and three had moved
    base(t,.5,-20,'b'); view(Vector((.22+.10*u,EY-.90,1.56))+shk(t,.004),(1.05,EY+.05,.92),29,3.6)
for _n in ('m2','m3','m5','m6','m8','n3','n5','k1','f1','f2','f4','f5','f6','e7','e8','m1'):
    globals()[_n]=(lambda F:lambda t,x,u:(_nb(),setattr(C.side[1,-1],'location',SD0),F(t,x,u)))(globals()[_n])
def _e(F):
    def f(t,x,u):
        _nb(); C.side[1,-1].location=SD0; [p.a.show(True) for p in(KID,MOM,WOM,BK)]; [p.a.show(False) for p in XT]; hs.data=ROWA; SEAT2.hide_render=True; C.seat[1,1].hide_render=False; [setattr(o.data,'energy',7) for o in RD]; KF.location=(.62,EY-1.0,1.55); aim(KF,(1.15,EY-.1,1.15)); KF.data.energy=5; rim.data.energy=22; LG[0].data.energy=66*.55; [setattr(o,'hide_render',False) for o in pl.children]; SHT.hide_render=True; F(t,x,u)
    return f
HD.hide_render=True; SHT.hide_render=True; ANIM.update(e7=e7,e8=e8,f1=f1,f2=f2,f3=f3,f4=f4,f5=f5,f6=f6,k1=k1,m1=m1,m2=m2,m3=m3,m4=m4,m5=m5,m6=m6,m8=m8,n3=n3,n5=n5,e1=_e(e1),e2=_e(e2),e3=_e(e3),e4=_e(e4),e5=_e(e5),e6=_e(e6)); EXPO=.95
