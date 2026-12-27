# under the floor: the cargo hold
_src=open(HERE_+'/set_cut.py').read(); 
world((.03,.034,.045),.5); sm('liner',(.56,.55,.51),.55,nor='weave_n',ns=2.2,nst=.25,grime=.35,gs=.9); sm('cfloor',(.30,.31,.32),.45,.7,nor='brushed_n',ns=1.5,nst=.4,grime=.4,gs=1.4); sm('card',(.44,.30,.165),.85,nor='plastic_n',ns=8,nst=.3,grime=.18,gs=2); sm('cardin',(.36,.24,.13),.9); sm('tape',(.52,.40,.22),.25,coat=.5); sm('tire',(.02,.02,.021),.8); sm('char',(.02,.016,.013),.95); em('ember',(1,.16,.015),0.); sm('caseb',(.03,.055,.12),.45,coat=.2); sm('caser',(.30,.035,.03),.45,coat=.2); sm('caseg',(.12,.13,.13),.5); em('ledgn',(.1,1,.25),4); em('lampc',(1,.95,.86),0.); sm('gap',(.01,.01,.01),.9)
YA,YB=-2.6,2.9; ZC_=1.10
prof=[(-.62,0),(.62,0),(1.05,.36),(1.32,.80),(1.36,ZC_)]
prof=[(-1.36,ZC_),(-1.32,.80),(-1.05,.36)]+[(-.62,0),(.62,0)]+prof[2:]
p=P_(); 
for i in range(int((YB-YA)/.92)+1):
    y0=YA+i*.92; y1=min(YB,y0+.905)
    for k,(a,b) in enumerate(zip(prof[:-1],prof[1:])): p.add([(a[0],y0,a[1]),(b[0],y0,b[1]),(b[0],y1,b[1]),(a[0],y1,a[1])],[(0,1,2,3)],'cfloor' if k==3 else 'liner',False)
    p.add([(-1.36,y0,ZC_),(1.36,y0,ZC_),(1.36,y1,ZC_),(-1.36,y1,ZC_)],[(0,1,2,3)],'liner',False)
    for a,b in zip(prof[:-1],prof[1:]): p.tube('alu',[(a[0]*.996,y1+.007,a[1]+.004),(b[0]*.996,y1+.007,b[1]+.004)],.012,6)
p.add([(x,YB,z) for x,z in prof],[tuple(range(len(prof)))],'liner',False); HOLD=ob(p.make('hold'))
# what is above: the passenger floor, seats and feet (seen only in the cutaway)
UP=[]; UP.append(ob(P_().rbox('carpet',(0,.15,1.235),(3.5,YB-YA,.06),0,1).rbox('primer',(0,.15,1.165),(3.5,YB-YA,.05),0,1).make('pf')))
for i in range(6): UP.append(ob(P_().rbox('primer',(0,YA+.2+i*1.0,1.165),(3.5,.05,.10),.004,1).make('beam')))
rw=row_mesh()
for r_ in range(-3,4):
    for s in(1,-1): UP.append(ob(rw,(0,r_*.80+.2,1.265),sc=(s,1,1)))
for s in(-1,1): UP.append(ob(P_().tube('wall',[(s*1.78,YA,1.27),(s*1.86,YA,1.9),(s*1.74,YA,2.6)],.03,8).make('w'))); 
q=P_(); [q.add([(xi_*s,y,z) for y in(YA,YB) for xi_,z in((1.76,1.27),(1.86,1.9),(1.76,2.5),(1.4,3.0))],[(k,k+1,5+k,4+k) for k in range(3)],'wall') for s in(-1,1)]; q.add([(-1.4,YB,1.27),(1.4,YB,1.27),(1.4,YB,3),(-1.4,YB,3)],[(0,1,2,3)],'wall',False); UP.append(ob(q.make('cabw'))); UL=area((0,0,2.95),(0,0,1.3),1.2,34,(1,.93,.84),4.5)
PP=[Pax(n) for n in('dad','aff','asf','afm')]
def feet(on,t):
    for p_,x,r_ in zip(PP,(.53,-.53,1.01,-1.01),(-3,-3,-3,-3)): p_.a.show(on); on and p_.sit(t,(x,r_*.80+.2,1.265),seed=int(x*10)+37,lk=(.1,0))
    [setattr(o,'hide_render',not on) for o in UP]; UL.data.energy=170 if on else 0
def carton(w,d,h_,open_=False):
    p=P_(); 
    if not open_: p.rbox('card',(0,0,h_/2),(w,d,h_),.004,2).rbox('tape',(0,0,h_+.0008),(w*.99,.052,.0012),0,1).rbox('tape',(0,-d/2-.0008,h_-.05),(.052,.0012,.11),0,1).rbox('gap',(0,-.0,h_+.0004),(w*.98,.003,.0014),0,1)
    else:
        for c,dd in(((0,-d/2,h_/2),(w,.005,h_)),((0,d/2,h_/2),(w,.005,h_)),((-w/2,0,h_/2),(.005,d,h_)),((w/2,0,h_/2),(.005,d,h_)),((0,0,.003),(w,d,.005))): p.rbox('card',c,dd,.001,1)
        for s in(-1,1): p.rbox('card',(0,s*(d/2+.092),h_-.012),(w,.004,.19),.001,1,rot=Matrix.Rotation(-s*1.72,3,'X'))
    return p.make('carton')
def suit_(m): return P_().rbox(m,(0,0,.24),(.46,.30,.46),.05,4).rbox('psudark',(0,0,.485),(.20,.03,.03),.012,3).rbox('alu',(0,-.152,.24),(.44,.006,.012),.002,1).make('case')
bC=carton(.52,.42,.32); bO=carton(.52,.42,.32,True); BX=[]
for i,(x,y,z,r_) in enumerate(((-.42,.55,0,.05),(.18,.62,0,-.07),(-.40,1.10,0,-.03),(.16,1.16,0,.06),(-.12,.86,.325,.10))): BX.append((ob(bC),Vector((x,y,z)),r_))
TR=[ob(P_().lathe('tire',[(.20,-.10),(.34,-.13),(.40,-.08),(.40,.08),(.34,.13),(.20,.10),(.20,-.10)],48).lathe('alu',[(0,.03),(.17,.03),(.20,.09)],32).make('tire'),(.86,.95+.28*i,.40),(0,pi/2-.12,0)) for i in range(2)]
LG_=[ob(suit_(m),loc,(0,0,r_)) for m,loc,r_ in(('caseb',(-.86,1.75,.05),.2),('caser',(-.30,2.0,.0),-.1),('caseg',(.25,2.05,0),.15),('caseb',(.72,2.05,.05),-.2))]
# one open box with a can in it, near the camera
OB=ob(bO,(-.10,-.35,0),(0,0,.12)); OG=Gen((-.12,-.36,.075),(0,0,.16),straps=False,hot=True); OG.set(0,0,cordto=(GL/2+.03,.02,-.03)); OG2=Gen((-.10,-.27,.045),(0,0,.09),straps=False); OG2.set(0,0,cordto=(GL/2+.03,.02,-.03)); OPN=[OB]+[o for g_ in(OG,OG2) for o in(g_.can,g_.ho,g_.ham,g_.spr.o,g_.pin,g_.cord.o)]+[OG.heat]
# fire: tongues with their own wobble
fm=bpy.data.materials.new('fire'); fm.use_nodes=True; nt=fm.node_tree; nt.nodes.clear(); n=nt.nodes; l=nt.links; at=n.new('ShaderNodeAttribute'); at.attribute_name='h'; rp=n.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].position=0; e[0].color=(1,.30,.006,1); e[1].position=1; e[1].color=(.42,.012,.0,1); k=e.new(.45); k.color=(1,.105,.001,1); l.new(at.outputs['Fac'],rp.inputs[0]); em_=n.new('ShaderNodeEmission'); l.new(rp.outputs[0],em_.inputs[0]); st=n.new('ShaderNodeMapRange'); st.inputs[3].default_value=.62; st.inputs[4].default_value=.30; l.new(at.outputs['Fac'],st.inputs[0]); l.new(st.outputs[0],em_.inputs[1]); lw=n.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.32; tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(9,9,3.4); l.new(tc.outputs['Object'],mp.inputs[0]); nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.6; nz.inputs['Detail'].default_value=2; l.new(mp.outputs[0],nz.inputs[0]); FLOC=mp.inputs['Location']; a_=n.new('ShaderNodeMath'); a_.operation='MULTIPLY_ADD'; l.new(at.outputs['Fac'],a_.inputs[0]); a_.inputs[1].default_value=.55; l.new(nz.outputs[0],a_.inputs[2]); mr=n.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; mr.inputs[1].default_value=.62; mr.inputs[2].default_value=.98; l.new(a_.outputs[0],mr.inputs[0]); mxa=n.new('ShaderNodeMath'); mxa.operation='MAXIMUM'; l.new(mr.outputs[0],mxa.inputs[0]); l.new(lw.outputs[1],mxa.inputs[1]); tr=n.new('ShaderNodeBsdfTransparent'); mx=n.new('ShaderNodeMixShader'); l.new(mxa.outputs[0],mx.inputs[0]); l.new(em_.outputs[0],mx.inputs[1]); l.new(tr.outputs[0],mx.inputs[2]); o=n.new('ShaderNodeOutputMaterial'); l.new(mx.outputs[0],o.inputs[0]); fm.cycles.emission_sampling='NONE'
NU,NV=20,18; rq=random.Random(5); TNG=[]
for i in range(15):
    me=bpy.data.meshes.new('t'); me.from_pydata([(0,0,0)]*((NV+1)*NU),[],[(j*NU+a,j*NU+(a+1)%NU,(j+1)*NU+(a+1)%NU,(j+1)*NU+a) for j in range(NV) for a in range(NU)]); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(fm); at_=me.attributes.new('h','FLOAT','POINT'); at_.data.foreach_set('value',np.repeat(np.arange(NV+1)/NV,NU).astype(np.float32)); o=ob(me); o.visible_diffuse=False; o.visible_shadow=False; TNG.append((o,rq.uniform(-1,1),rq.uniform(-1,1),rq.uniform(.55,1.15),rq.uniform(0,6.28),rq.uniform(.8,1.3)))
FPT=[point((0,0,0),0,(1,.36,.09),.10) for _ in range(2)]
def fire(t,c,k,sx=.24,sy=.18,top=1.02):
    """k 0..1.4 size; flames spread along the ceiling when they reach it"""
    FLOC.default_value=(0,0,-3.2*t); v=np.arange(NV+1)/NV; an=2*pi*np.arange(NU)/NU
    for o,a,b,s_,ph,w_ in TNG:
        o.hide_render=k<.04
        if k<.04: continue
        H_=k*.62*s_*(1+.16*math.sin(9*w_*t+ph)+.10*math.sin(17*t+ph*2)); R_=(.050+.045*s_)*(.45+.55*min(1.2,k)); r_=R_*np.sin(pi*np.clip(v*.86+.14,0,1)**.62)*(1-v**3)+.001; cx=c[0]+a*sx*min(1,.4+k*.6)+.10*k*v**1.5*np.sin(4.1*t*w_+ph+3.2*v)-.06*a*v; cy=c[1]+b*sy*min(1,.4+k*.6)+.08*k*v**1.5*np.cos(3.7*t*w_+ph*1.7+2.8*v); z=c[2]+H_*v; ov=np.maximum(0,z-top); z=np.minimum(z,top-.01*0); cx=cx+ov*1.1*np.sign(a+.01); cy=cy+ov*.5*b
        P=np.stack([cx[:,None]+(r_[:,None]*(1+.18*np.sin(3*an+6*v[:,None]-9*t+ph)))*np.cos(an),cy[:,None]+r_[:,None]*np.sin(an),np.repeat(z[:,None],NU,1)],-1); o.data.vertices.foreach_set('co',P.astype(np.float32).ravel()); o.data.update()
    f=1+.18*math.sin(23*t)+.12*math.sin(37*t+1); FPT[0].location=(c[0],c[1]-.05,c[2]+.22+.15*k); FPT[0].data.energy=9*k**1.3*f; FPT[1].location=(c[0]+.1,c[1]+.1,min(.95,c[2]+.5*k)); FPT[1].data.energy=5*k**1.5*(2-f)
SPK=[ob(P_().tube('sparkc',[(0,0,-.008),(0,0,.008)],.0014,5).make('s')) if 'sparkc' in MT else None for _ in range(0)]; em('sparkc',(1,.55,.14),28); sk=P_().tube('sparkc',[(0,0,-.010),(0,0,.010)],.0013,5).make('s'); SPK=[ob(sk) for _ in range(46)]
def sparks(t,c,on,v=1.):
    for i,o in enumerate(SPK):
        y=((t*1.15*(1+.3*math.sin(i))+i*.618)%1.); r_=random.Random(i*7+int(t*1.15*(1+.3*math.sin(i))+i*.618)); d=Vector((r_.uniform(-.55,.55),r_.uniform(-.6,.3),r_.uniform(.5,1.3)))*v; p_=Vector(c)+d*y*.8+Vector((0,0,-.55*y*y)); o.location=p_; w=d*.8+Vector((0,0,-1.1*y)); o.rotation_euler=w.to_track_quat('Z','Y').to_euler(); o.hide_render=not on or i>46*on or p_.z>1.08 or p_.z<.01
SL=point((0,0,0),0,(1,.6,.25),.01); KEY=area((-.2,-2.3,.95),(0,.7,.3),.6,0,(1,.95,.88)); RIM=area((.9,1.6,1.02),(0,.7,.2),.5,0,(.6,.75,1)); DOORL=area((-2.2,-.6,.8),(0,.4,.2),1.0,0,(.75,.86,1))
def boxes(on,k=1.,dy=0.,dark=0): 
    for o,c,r_ in BX: o.hide_render=not on; o.location=c+Vector((0,dy,0)); o.rotation_euler=(0,0,r_)
def openb(on): [setattr(o,'hide_render',not on) for o in OPN]; (not on) and OG.setheat(0)
# modern kit
q=P_(); M_=Matrix.Translation((.18,.45,ZC_))@Matrix.Rotation(pi,4,'X'); q.lathe('white_',[(0,.052),(.045,.050),(.055,.040),(.058,.030),(.075,.028),(.085,.018),(.088,0)],40,M_) if 'white_' in MT else None
sm('white_',(.78,.78,.76),.4,coat=.2); q=P_(); q.lathe('white_',[(0,.056),(.040,.054),(.052,.046),(.054,.036)],40,M_); q.lathe('gap',[(.050,.037),(.050,.026)],40,M_); q.lathe('white_',[(.060,.028),(.078,.024),(.088,.014),(.090,0)],40,M_); [q.rbox('white_',M_@Vector((.053*math.cos(a),.053*math.sin(a),.032)),(.006,.006,.016),.001,1) for a in np.linspace(0,2*pi,13)[:-1]]; q.lathe('ledgn',[(0,.0585),(.005,.057),(.006,.054)],12,M_@Matrix.Translation((.026,.0,.0)))
M2=Matrix.Translation((-.42,.62,ZC_))@Matrix.Rotation(pi,4,'X'); q.tube('red',[(-1.3,.62,ZC_-.03),(-.42,.62,ZC_-.03),(1.3,.62,ZC_-.03)],.014,10); q.lathe('brass',[(.014,.0),(.016,.05),(.026,.055),(.028,.075),(.012,.082),(0,.082)],24,M2); [q.lathe('gap',[(0,.004),(.004,.003)],10,M2@Matrix.Rotation(a,4,'Z')@Matrix.Translation((.0275,0,.066))@Matrix.Rotation(pi/2,4,'Y')) for a in np.linspace(0,2*pi,9)[:-1]]
for x in(-.9,.9): q.rbox('alu',(x,.62,ZC_-.022),(.03,.05,.044),.004,1)
MOD=ob(q.make('modern'))
def scene(t,box=True,op=False,mod=False,up=False): fire(t,(0,0,0),0); sparks(t,(0,0,0),0); SL.data.energy=0; feet(up,t); boxes(box); openb(op); MOD.hide_render=not mod; [setattr(o,'hide_render',False) for o in TR+LG_]; [setattr(o.data,'energy',0) for o in(KEY,RIM,DOORL)]; [setattr(o.data,'energy',0) for o in FPT]
OC=Vector((-.12,-.36,.075))
def p2(t,x,u):   # it lights where it should not
    scene(t,op=True); KEY.data.energy=9; RIM.data.energy=6; tf=288.75; e=math.exp(-4*max(0,t-tf))*(t>tf); h=smooth((t-tf-.15)/2.0); OG.set(0,smooth((t-tf+.06)/.05),cordto=(GL/2+.03,.02,-.03)); OG.setheat(h*.95,.42); SL.location=OC+Vector((GL/2+.02,-.02,.05)); SL.data.energy=2.5*e+.5*h*(1+.15*math.sin(19*t)); sparks(t,OC+Vector((GL/2+.01,.02,.02)),.35*(t>tf)*(1-.4*h),.28); view(Vector((-.30+.20*u,-.92+.10*u,.90-.08*u))+hand(t,.7),(-.09,-.33,.10),38,4,1.0)
def q6(t,x,u):   # under the floor of a passenger plane
    scene(t,up=True); KEY.data.energy=26; RIM.data.energy=12; DOORL.data.energy=60; s=1-smooth(x/1.6); boxes(True); 
    for i,(o,c,r_) in enumerate(BX): k=1-smooth((x-.12*i)/1.0); o.location=c+Vector((-1.1*k*0,-1.7*k,0)); 
    view(Vector((.35-.25*u,-5.9+.25*u,1.62+.05*u))+hand(t,1.),(.02,.2,1.66),21.5,None)
def glow(t,k):   # light leaking from the seams of the top box
    c=BX[4][1]; SL.location=c+Vector((0,-.05,.335)); SL.data.energy=1.6*k*(1+.2*math.sin(21*t))
def q7(t,x,u):   # in the dark, one of them goes off
    scene(t); k=smooth((x-1.0)/.25); KEY.data.energy=3.4; RIM.data.energy=3.2; glow(t,k); sparks(t,BX[4][1]+Vector((.0,-.0,.325)),.8*k,.55); g=smooth((x-2.1)/1.4); fire(t,BX[4][1]+Vector((0,-.02,.315)),.42*g,.16,.05); view(Vector((-.78+.18*u,-1.10+.30*u,.72))+hand(t,1.),(-.08,.80,.42),32,4,1.9)
def q8(t,x,u):   # its own oxygen
    scene(t); KEY.data.energy=.5; RIM.data.energy=.5; g=.42+.75*smooth(u); fire(t,BX[4][1]+Vector((0,-.0,.31)),g,.13+.03*u,.08+.05*u); sparks(t,BX[4][1]+Vector((0,0,.32)),1.,.8); view(Vector((.70-.18*u,-1.02+.02*u,.55))+hand(t,1.2),(-.06,.80,.52),31,4,1.9)
def q9(t,x,u):   # an ordinary fire runs out of air
    scene(t); KEY.data.energy=2.6; RIM.data.energy=2.6; k=.95*(1-smooth((x-.9)/3.0))+.08*(x<4.0); fire(t,Vector((-.10,.80,.33)),k,.22,.12); sparks(t,Vector((-.10,.8,.4)),.25*k,.5); view(Vector((.05+.10*u,-2.30+.15*u,.62))+hand(t,1.),(-.02,.8,.50),29,5,3.)
def q10(t,x,u):   # this one brought its own
    scene(t); KEY.data.energy=.4; k=.30+1.15*smooth(x/.9); fire(t,Vector((-.10,.72,.30)),k,.34,.22); sparks(t,Vector((-.1,.7,.4)),1.,1.1); view(Vector((-.28,-1.55+.10*u,.50))+hand(t,2.),(-.05,.8,.56),29,4,2.2)
def r2(t,x,u):   # what every hold like that has now
    scene(t,box=False,mod=True); KEY.data.energy=32; RIM.data.energy=20; a=smooth((x-2.6)/1.6); setem(MT['ledgn'],1.5+5*(math.sin(4.2*t)>.55)); view(Vector((.44-.72*a,-.42+.06*u,.70-.02*a))+hand(t,.8),Vector((.17,.46,1.055)).lerp(Vector((-.40,.62,1.035)),a),39,4,1.0)
ANIM.update(p2=p2,q6=q6,q7=q7,q8=q8,q9=q9,q10=q10,r2=r2); EXPO=.9
