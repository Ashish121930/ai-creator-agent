# teaser: a submarine cut open in dark water
EXPO=1.5; q_=random.Random(3); LS=17.; RS=2.6; M['hull']=pbr('hull',rough=.5,noise=.25,nscale=.8,bump=.006,bscale=9,metal=.0,spec=.4); M['stl']=pbr('stl',rough=.55,noise=.15,nscale=2,bump=.004,bscale=20)
def rad(x): u=x/LS; return RS*(max(0,1-max(0,(-u-.62)/.38)**2.2)**.5 if u<0 else max(0,1-max(0,(u-.45)/.55)**1.9)**.8)
def hull(u,v): x=u*LS; a=pi*.5+(v)*pi*.5*1.0; r=rad(x)+.0; a=(-.5+(v+1)/2)*pi; return (x,r*math.cos(a),r*math.sin(a))   # the far half
o=put(grid('hb','hull',hull,120,40,(.055,.065,.075)),(0,0,0)); o.modifiers.new('t','SOLIDIFY').thickness=.10
def lip():
    n=110
    for s in(-1,1):
        for i in range(n): a,b=[-LS+2*LS*(i+q)/n for q in(0,1)]; ra,rb=rad(a),rad(b); cyl('emx',(a,0,s*ra),(b,0,s*rb),.045,(1,1,1),seg=6,cap=False)
M['emx'],_=emis('emx',(1,.42,.12),2.2); lip()
for x in np.arange(-13.5,13.6,1.5): # ribs
    r=rad(x)-.10; n=14; P=[Vector((x,r*math.cos(a),r*math.sin(a))) for a in np.linspace(-pi/2,pi/2,n)]; [cyl('stl',a,b,.045,(.20,.21,.21),seg=6,cap=False) for a,b in zip(P[:-1],P[1:])]
for z,x0,x1 in((.55,-11,9.5),(-.95,-11.5,10)): box('stl',((x0+x1)/2,.95,z),(x1-x0,1.9,.07),(.26,.27,.27))
for x in(-11,-7.5,-3.2,1.2,5.,9.5): box('stl',(x,.95,-.1),(.08,1.95,3.9),(.24,.25,.24)); cyl('brass',(x-.06,.75,-.35),(x-.02,.75,-.35),.42,(.16,.17,.16),seg=24)
for i in range(4): cyl('stl',(-15.2,.35+.45*(i%2),-.15-.5*(i//2)),(-11.4,.35+.45*(i%2),-.15-.5*(i//2)),.19,(.10,.22,.14),seg=18)
for i in range(9): box('fab_' if 'fab_' in M else 'cloth',(-6.9+(i%3)*1.25,1.35,.85+.0+.0),(1.1,.6,.10),(.40,.36,.28)); 
for i in range(3):
    for k in range(3): box('cloth',(-6.8+i*1.25,1.45,-.65+k*.42),(1.12,.6,.08),(.42,.38,.30)); box('stl',(-6.8+i*1.25,1.45,-.70+k*.42),(1.16,.64,.03),(.25,.26,.25))
for i in range(6): box('stl',(-2.7+i*.62,1.5,.95),(.55,.5,.75),(.18,.22,.22)); box('emx2',(-2.7+i*.62,1.24,1.05),(.36,.02,.22),(1,1,1))
M['emx2'],_=emis('emx2',(.25,.9,.55),3)
cyl('brass',(-.6,.9,.55),(-.6,.9,5.6),.09,(.35,.33,.28),seg=14); cyl('stl',(2.9,.95,-.2),(4.6,.95,-.2),.72,(.36,.31,.10),seg=26); cyl('stl',(6.0,.95,-.15),(8.8,.95,-.15),.62,(.17,.20,.24),seg=26); cyl('brass',(8.8,.6,-.1),(15.8,.05,0),.09,(.4,.35,.25),seg=12)
for i in range(7): cyl('stl',(5.6+i*.55,.4,-1.7),(5.6+i*.55,1.6,-1.7),.20,(.30,.13,.08),seg=12)
box('hull',(-.8,.55,RS+1.2),(4.6,1.1,2.6),(.055,.065,.075)); box('hull',(-1.2,.5,RS+1.9),(1.6,5.2,.12),(.055,.065,.075)); [box('hull',(14.2,.0,s*1.7),(1.7,.12,2.3),(.055,.065,.075)) for s in(-1,1)]; box('hull',(14.2,1.2,0),(1.7,2.4,.12),(.055,.065,.075))
flush(); PRP=group(lambda:[box('brass',(0,1.0*math.cos(a),1.0*math.sin(a)),(.08,1.5,.42),(.40,.26,.10),rot=Matrix.Rotation(a,3,'X')@Matrix.Rotation(.5,3,'Y')) for a in np.arange(0,6.2,2*pi/7)]+[cyl('brass',(-.4,0,0),(.7,0,0),.24,(.40,.26,.10),r2=.05,seg=20)]); PRP.location=(16.4,0,0)
for x,e,c in((-9.2,70,(1,.75,.45)),(-5.3,60,(1,.55,.30)),(-1.,70,(.45,.8,1)),(3.1,70,(1,.75,.45)),(7.2,70,(1,.62,.34))): light('POINT',(x,.5,1.7),(0,0,0),e,c,.12,'r'); light('POINT',(x,.5,.2),(0,0,0),e*.7,c,.12,'r')
put(grid('sea','stone',lambda u,v:(u*90,v*60+20,-11+2.2*math.sin(u*9+v*4)+1.2*math.sin(u*23+v*17)),90,70,(.05,.07,.085)),(0,0,0))
light('AREA',(-6,-14,24),(0,0,0),5200,(.16,.46,.80),9); light('AREA',(8,16,12),(0,0,0),1800,(.12,.42,.75),7); sky((.004,.020,.040),(.001,.004,.010),1.); PT=Snow(5200,(-20,-24,-10),(20,14,12),(.10,.05,-.06),r=(.008,.020),near=2.)
HZ=haze((0,-2,2),(60,44,30),.004,.013,(.35,.70,1),.10)
def n2(t,f): PT.update(t); PRP.rotation_euler=(t*5,0,0); u=t/4.; view(mix3((-12.5,-15.0,3.4),(-5.5,-23.5,3.4),u),mix3((-6.5,0,.5),(-.4,0,.8),u),25,9,None,t,.03)
ANIM['n2']=n2
