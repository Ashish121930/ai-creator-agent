em('ring',(1,.03,.015),2.4); env('studio_small_03_1k',.85,1.0,(.030,.110,.34),(.006,.018,.075)); EXPO=-.25; area((7,-10,11),(0,0,1.5),5,2300,(1,.95,.88)); area((-9,-6,6),(0,0,2),5,1500,(.5,.72,1)); area((3,9,8),(0,0,2),4,1500,(1,.8,.6))
H=civ(); PL=Pilot('dad'); em('disc',(1,.03,.015),.9); m=MT['disc']; DF=mix_fade(m); p=P_(); p.lathe('ring',[(5.45,-.05),(5.6,0),(5.45,.05),(5.45,-.05)],96); p.lathe('disc',[(5.2,.002),(5.4,.002)],72); RD=ob(p.make('rd')); RD.location=(0,-.15,3.44); AW=arrow_(1.,.13); AW.location=(-.42,-1.5,2.1); sm('aira',(.25,.72,1.),.3,emit=(.12,.55,1.,1.0)); AR=[ob(P_().lathe('aira',[(0,.95),(.20,.62),(.085,.62),(.085,0),(0,0)],24).make('u')) for _ in range(16)]
def cl(t): return 2*pi*2.15*t
def pil(t):
    PL.P.sit(t,(-.42,-1.52,.60),L=(-.24,-2.02,1.25),R=(-.62,-2.0,1.20),lk=(.1*math.sin(t),.0),seed=2); PL.cap()
    M=H.e.matrix_world
    ride(PL,M)
def base(t,rx=0,ry=0,z=0,a=None): H.e.location=(0,0,z); H.e.rotation_euler=(rx,ry,0); H.spin(cl(t) if a is None else a); bpy.context.view_layer.update(); pil(t); hide([RD,AW]); hide(AR)
def a2(t,x,u): base(t); s=max(.02,min(1.08,bump(t,3.95,9,7))); hide([AW],False); AW.scale=(1,1,1.18*s); q=smooth(u); view(orbit((0,-.9,2.1),10.8-1.2*q,-1.05+.2*q,.02)+hand(t,5),V3((-.1,-.8,2.15)),36)
ANIM['a2']=a2
def a3(t,x,u): base(t); hide([RD,AW],False); AW.scale=(1,1,1.18); DF.default_value=.05*smooth((t-5.6)/.5)*(.8+.2*math.sin(t*12)); q=smooth(u); view(V3((2.6-1.6*q,-6.4+1.6*q,17.2-1.2*q))+hand(t,6),V3((-.05,-.3,2.6)),35)
ANIM['a3']=a3
def d3(t,x,u):
    base(t,.02+.02*math.sin(t*1.2),.03*math.sin(t*.9),0,2*pi*(2.15*t if t<44.5 else 2.15*44.5+1.75*(t-44.5)))
    s=smooth((t-44.9)/.5)
    for i,o in enumerate(AR): a=i*2.4; r=1.2+3.6*((i*.618)%1); f=((i*.37+t*.85)%1); k=min(1,f*6,(1-f)*6)*s; hide([o],k<=.03); o.scale=(k,k,k); o.location=(r*math.cos(a),-.15+r*math.sin(a),-1.6+7.0*f)
    q=smooth(u); view(orbit((0,.2,2.0),14.5-1.5*q,.75-.35*q,.10)+hand(t,6),V3((0,.1,2.1)),36)
ANIM['d3']=d3
