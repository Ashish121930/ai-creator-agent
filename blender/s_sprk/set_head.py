env('studio_small_03_1k',.70,1.0,(.035,.13,.24),(.006,.022,.050))
area((.16,-.24,.05),(0,0,-.03),.16,.9,(1,.96,.90)); area((-.24,.10,-.10),(0,0,-.03),.14,.9,(.45,.75,1)); area((.10,.22,-.14),(0,0,-.03),.12,.6,(1,.65,.35))
sm('ceilp',(.58,.60,.62),.8,nor='plastic_n',ns=8,nst=.5); 
def ring_plane():
    p=P_(); p.lathe('ceilp',[(.0175,0),(.60,0),(.60,.012),(.0175,.012)],64); return ob(p.make('ceilp'))
CE=ring_plane(); HU=Head(False); HC=Head(True); LI=Lighter()
# cut pipe with water above the cut head
x=Sol(['pipe','pipein','pipesec']); q=Matrix.Rotation(pi/2,4,'Y'); x.add(P_().tube('steel',[(-.30,0,.052),(.30,0,.052)],.0215,48)); x.add(cyl_(0,0,.0,.040,.0190,48)); x.sub(P_().tube('steel',[(-.31,0,.052),(.31,0,.052)],.0180,48)); x.sub(cyl_(0,0,.018,.05,.0118,40)); x.sub(cyl_(0,0,-.01,.0225,.0131,40)); x.cut((0,-.25,0),(1,.5,1)); PI=x.done(None,.6)
def water_static():
    x=Sol(['wat']*3); x.add(P_().tube('steel',[(-.299,0,.052),(.299,0,.052)],.0178,48)); x.add(cyl_(0,0,.018,.05,.0116,40)); x.add(cyl_(0,0,-.0139,.030,.0065,40)); x.cut((0,-.25+.0005,0),(1,.5,1),0); return x.done(None,.6)
WA=water_static(); WB=Dots('watd',.0011,260,2); rw=np.random.default_rng(2).uniform(0,1,(260,4)); JT=ob(P_().lathe('wat',[(.0060,-.0165),(.0056,-.030),(.0058,-.046),(.0100,-.0525),(.0175,-.0540),(.0190,-.0552)],40).make('jet')); SP=Streaks('watd',2600,.00055); sq=np.random.default_rng(3).uniform(0,1,(2600,4)); JD=Streaks('watd',220,.0007); jq=np.random.default_rng(5).uniform(0,1,(220,4))
sm('arr',(1.,.75,.05),.3,emit=(1,.7,.03,.7))
def arrow():
    p=P_(); p.lathe('arr',[(0,0),(.0052,.0075),(.0024,.0075),(.0024,.0190),(0,.0190)],28); return ob(p.make('arrow'))
AR=[arrow() for _ in range(3)]
em('smk',(.5,.5,.5),1.); 
def smoke():
    m=bpy.data.materials.new('smv'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); n=nt.nodes; l=nt.links; pv=n.new('ShaderNodeVolumePrincipled'); pv.inputs['Color'].default_value=(.62,.64,.68,1); tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); l.new(tc.outputs['Object'],mp.inputs[0]); nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=16; nz.inputs['Detail'].default_value=4; nz.inputs['Distortion'].default_value=1.2; l.new(mp.outputs[0],nz.inputs[0]); mr=n.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.50; mr.inputs[2].default_value=.72; mr.inputs[4].default_value=75; l.new(nz.outputs[0],mr.inputs[0]); l.new(mr.outputs[0],pv.inputs['Density']); o=n.new('ShaderNodeOutputMaterial'); l.new(pv.outputs[0],o.inputs[1]); MT['smv']=m; return ob(P_().rbox('smv',(0,0,-.062),(.34,.22,.122),0,1).make('smoke')),mp.inputs['Location']
SMK=[None]
def base(cut,t=0,light=None,k=1.,water=False):
    hide([HU.e],cut); hide([HC.e],not cut); hide([CE],cut); hide([PI,WA,WB.o,WB.b],not cut); hide([JT,SP.o,JD.o]+AR); hide([LI.e],light is None); LI.L.hide_render=light is None; HC.esc.hide_render=True; HC.cap.location=(0,0,0); hide([HC.cap],not cut)
    if SMK[0]: SMK[0][0].hide_render=True
    h=HC if cut else HU; h.intact(True); h.bubble(1.,math.sin(t*2)); 
    if h.shd: h.shatter(-1)
    if light: LI.set(light,t,k)
    if cut:
        x=-.29+.58*((rw[:,0]+t*.02*(1+rw[:,3]))%1); y=.001+.014*rw[:,1]; z=.052+(rw[:,2]*2-1)*.013; WB.set(np.stack([x,y,z],1))
    return h
cam_=lambda c,r,az,el,lens,t=0,fs=None,a=1.,roll=0.: view(orbit(c,r,az,el)+hand(t,.16*a*r),c,lens,fs,r,roll)
BU=V3((0,0,-.032)); HD=V3((0,0,-.030))
def lp_(t,t0,z1=-.090): return (.004,-.002,-.150+(z1+.150)*smooth((t-t0)/.8))
def a1(t,x,u): base(False,t,lp_(t,-.35,-.099)); cam_(V3((0,0,-.052)),.300-.045*smooth(u),.35-.25*u,-.30+.05*u,50,t,9.)
ANIM['a1']=a1
def a2(t,x,u): base(False,t,(.004,-.002,-.099)); cam_(V3((0,0,-.044)),.215-.045*u,-.55+.30*u,-.12,52,t,9.)
ANIM['a2']=a2
def b1(t,x,u): base(False,t); k=smooth(u); cam_(V3((0,0,-.012-.018*k)),.52-.36*k,.10+.2*k,-1.05+.45*k,45,t,8.)
ANIM['b1']=b1
def b2(t,x,u): base(False,t); cam_(BU,.135-.030*smooth(u),-.35+.80*u,-.10,60,t,8.,.6)
ANIM['b2']=b2
def b3(t,x,u):
    h=base(True,t); k=smooth((t-15.3)/1.0); cam_(V3((0,0,-.016+.004*k)),.235-.05*u,.18+.16*u,.06,55,t)
    for i,o in enumerate(AR): s=max(0,min(1.15,bump(t,16.9+.10*i,12,8))); hide([o],s<=.02); o.scale=(s*.85,)*3; o.location=((i-1)*.0002,-.004,.004-.0025*math.sin(t*6)+.0*i) if i==1 else ((i-1)*.030,-.012,.038-.002*math.sin(t*6))
ANIM['b3']=b3
def b4(t,x,u): base(True,t); k=smooth(u*1.1); cam_(V3((.0,0,-.004)).lerp(V3((.02,0,.034)),k),.20+.34*k,.30-.55*k,.08+.10*k,50,t)
ANIM['b4']=b4
MB=V3((0,0,-.0305))
def c1(t,x,u): base(False,t); cam_(MB,.078-.014*smooth(u),.25-.45*u,.02,62,t,11.,.5)
ANIM['c1']=c1
def c2(t,x,u): base(False,t,lp_(t,24.75,-.093)); cam_(V3((0,0,-.050)),.215-.03*u,-.45+.2*u,-.14,52,t,10.)
ANIM['c2']=c2
def swell(t): return 1-smooth((t-27.2)/2.0)
def c3(t,x,u): h=base(False,t,(.004,-.002,-.093)); h.bubble(swell(t),math.sin(t*5)); cam_(MB,.070-.008*u,-.20+.35*u,-.03,62,t,12.,.5); j=.00018*math.sin(t*70)*smooth((t-29.6)/1.4); h.bulb.location=h.liq.location=(j,0,0)
ANIM['c3']=c3
def c4(t,x,u): h=base(False,t,(.004,-.002,-.093)); h.bubble(0); j=.00025*math.sin(t*80); h.bulb.location=h.liq.location=(j,0,0); cam_(V3((0,0,-.044)),.170-.03*u,.30-.2*u,-.10,55,t,10.)
ANIM['c4']=c4
BK=33.78
def c5(t,x,u):
    h=base(True,t); hide([PI,WA,WB.o,WB.b]); hide([HC.e]); hide([HU.e,CE],False); h=HU
    if t<BK: h.bubble(0); j=.0003*math.sin(t*90); h.bulb.location=h.liq.location=(j,0,0)
    else: h.intact(False); h.shatter((t-BK)*.62)
    hide([HU.cap],False); cam_(V3((0,0,-.034)),.115+.012*u,-.25+.12*u,-.04,58,t,12.,.4)
ANIM['c5']=c5
def c6(t,x,u):
    h=base(True,t); h.intact(False); k=max(0,t-35.42); HC.cap.location=(.010*k*k,0,-1.15*k*k-.02*k); HC.cap.rotation_euler=(0,2.6*k,0); hide([HC.cap],k>.27); cam_(V3((0,0,-.020)),.20,.26,.04,55,t)
    if k>.06: jet(t,35.48)
ANIM['c6']=c6
def jet(t,t0,sp=True):
    g=min(1,(t-t0)/.10); hide([JT],g<1); JT.scale=(1+.05*math.sin(t*50),1+.05*math.cos(t*43),1); q=jq; z=-.0165-((q[:,0]+t*7)%1)*.036*g; a=q[:,1]*2*pi; r=.0050*np.sqrt(q[:,2]); JD.set(np.stack([r*np.cos(a),r*np.sin(a),z],1),np.stack([0*a,0*a,0*a-1.],1),.004); JD.o.hide_render=False
    if sp: umbrella(SP,sq,t*.55,(t0+.10)*.55,(0,0,-.0545),.62,g=1.6,L=.010)
def c7(t,x,u): h=base(False,t); h.intact(False); hide([HU.cap]); jet(t,35.48); k=smooth(u); cam_(V3((0,0,-.040-.02*k)),.24+.16*k,-.15+.35*u,-.16,50,t,None)
ANIM['c7']=c7
def d1(t,x,u):
    base(False,t)
    if not SMK[0]: SMK[0]=smoke()
    SMK[0][0].hide_render=False; SMK[0][1].default_value=(-.05*x,.0,-.10*x); cam_(HD,.215-.02*u,.35-.2*u,-.14,52,t)
ANIM['d1']=d1
def d3(t,x,u): base(False,t,(.004,-.002,-.094)); cam_(V3((0,0,-.050)),.235-.055*u,.45-.75*u,-.16,52,t,10.)
ANIM['d3']=d3
def f1(t,x,u): base(False,t,(.004,-.002,-.150+.050*smooth((t-56.6)/1.4)) if t>56.5 else None); k=smooth(u); cam_(V3((0,0,-.030-.022*k)),.170+.13*k,-.5+.85*k,-.12-.18*k,50,t,9.)
ANIM['f1']=f1
