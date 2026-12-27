# back at the airport, night
from jetlib import *
world((.012,.018,.034),1.); J=empty((0,0,3.65)); ob(jet(),par=J); ob(gear_mesh(),par=J); ob(hole_mesh(),par=J); setem(MT['win'],3.2)
sm('asph',(.035,.036,.038),.42,nor='plastic_n',ns=.6,nst=.5,grime=.45,gs=.08); sm('paint',(.55,.55,.53),.55); em('rw',(1,.93,.80),26); em('blue_',(.05,.16,1),18); em('grn',(.1,1,.3),12); em('bw',(1,.80,.52),2.2); em('cwf',(1,.60,.25),9); sm('bldg',(.10,.105,.115),.7)
p=P_(); p.add([(-900,-1500,0),(900,-1500,0),(900,900,0),(-900,900,0)],[(0,1,2,3)],'asph',False)
for y in range(-1500,900,50): p.rbox('paint',(0,y,.01),(.9,30,.012),0,1)
for x in(-28,28): p.rbox('paint',(x,-300,.01),(.9,2400,.012),0,1); [p.lathe('rw',[(0,.42),(.16,.34),(.16,.14),(0,.10)],8,Matrix.Translation((x*1.1,y,0))) for y in range(-1500,900,30)]
for i in range(60): p.lathe('blue_',[(0,.40),(.12,.34),(.12,.16),(0,.12)],8,Matrix.Translation((70+3*math.sin(i),-900+i*30,0)))
g=random.Random(4); 
for i in range(9): x=190+g.uniform(0,40); y=-520+i*105; h_=g.uniform(9,17); p.rbox('bldg',(x+18,y,h_/2),(36,96,h_),.3,1); [p.add([(x-.05,y-44+k*8.,2+4.*l_),(x-.05,y-38+k*8.,2+4.*l_),(x-.05,y-38+k*8.,4.6+4.*l_),(x-.05,y-44+k*8.,4.6+4.*l_)],[(0,1,2,3)],'bw',False) for k in range(11) for l_ in range(int(h_/4)) if g.random()<.72]
for i in range(900): a=g.uniform(-1.5,1.5); d=g.uniform(500,2600); s=g.uniform(.5,1.4); c=Vector((d*math.cos(a),d*math.sin(a)-300,g.uniform(4,38)*g.random())); p.add([c+Vector(q)*s for q in((0,-1,0),(0,1,0),(0,0,1.6))],[(0,1,2)],'cwf',False)
ob(p.make('field')); MN=bpy.data.lights.new('m','SUN'); MN.energy=.35; MN.color=(.55,.70,1); mo=ob(MN); mo.rotation_euler=(.7,.5,.3)
FL1=area((26,-6,16),(1,2,3.5),7,9000,(1,.90,.76)); FL2=area((20,26,11),(1,4,3.5),6,3800,(.62,.78,1)); LD=spot((0,-13,2.2),(0,-60,0),9000,.7,(1,.95,.85),.15); LD.parent=None; WL=[point((s*17,6.4,4.3),0,(1,1,1),.1) for s in(-1,1)]; [setattr(o,'parent',J) for o in WL]; [setattr(o,'location',(s*17,6.4,.7)) for o,s in zip(WL,(-1,1))]; EMR=[point((13,17,2.2),0,(1,.04,.02),.12),point((14.5,15,2.2),0,(.05,.18,1),.12)]
sm('fred',(.42,.02,.015),.35,coat=.4); em('fr',(1,.05,.03),0); em('fb',(.08,.25,1),0); q=P_(); q.rbox('fred',(17,19,1.75),(2.5,6.4,2.2),.14,3).rbox('fred',(17,15.0,1.55),(2.5,1.9,1.8),.2,3).rbox('dark',(17,14.02,1.95),(2.2,.06,.7),.04,2).rbox('dark',(15.73,15.0,1.95),(.06,1.3,.65),.04,2).rbox('white',(17,19,1.35),(2.54,6.42,.22),.02,1).rbox('fr',(16.4,15.0,2.62),(.7,.4,.26),.05,2).rbox('fb',(17.6,15.0,2.62),(.7,.4,.26),.05,2)
for y in(15.2,20.6): [q.lathe('tire',[(0,-.18),(.52,-.18),(.55,0),(.52,.18),(0,.18)],28,Matrix.Translation((17+s*1.2,y,.55))@Matrix.Rotation(pi/2,4,'Y')) for s in(-1,1)]
FT=ob(q.make('truck'))
def strobe(t): b=math.exp(-((t*1.05)%1.-.1)**2/.0012); setem(MT['strobe'],700*b); [setattr(o.data,'energy',1500*b) for o in WL]
def n1(t,x,u):   # down
    FT.hide_render=True; [setattr(o.data,'energy',0) for o in EMR]; strobe(t); y=70-52*x+3.6*x*x; h_=max(0,1.1*(1-x/.55))**1.3; pt=.055*(1-smooth((x-.6)/1.3)); J.location=(0,y,3.65+h_*1.4); J.rotation_euler=(-pt,0,0); setem(MT['land'],120); LD.location=(0,y-13,2.4); aim(LD,(0,y-60,0)); LD.data.energy=14000; FL1.data.energy=5200; FL2.data.energy=0; FL1.location=(34,y-8,17); aim(FL1,(0,y,3.5)); w=.05*math.exp(-3*max(0,x-.55))*(x>.55); view(Vector((25-2*u,y-34+13*u,2.3+.4*u))+Vector((w*math.sin(47*t),0,w*math.cos(53*t))),(0,y-3.5,3.7),31,None)
def n7(t,x,u):   # everybody walked off
    FT.hide_render=False; strobe(t*.0); J.location=(0,0,3.65); J.rotation_euler=(0,0,0); setem(MT['land'],0); LD.data.energy=0; FL1.data.energy=5200; FL2.data.energy=3000; FT.location=(-3.5,-7.5,0); EMR[0].location=(9.6,9,2.6); EMR[1].location=(10.6,8,2.6); FL1.location=(26,-6,16); aim(FL1,(1,2,3.5)); r_=max(0,math.sin(5.2*t)); b_=max(0,-math.sin(5.2*t)); setem(MT['fr'],30*r_); setem(MT['fb'],30*b_); EMR[0].data.energy=1500*r_; EMR[1].data.energy=1500*b_; a=smooth(u); view(Vector((30-8.5*a,-7+7.5*a,3.4+1.2*a)),Vector((0,1.5+3.4*a,3.6)),27+5*a,None)
ANIM.update(n1=n1,n7=n7); EXPO=.5
