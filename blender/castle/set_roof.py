# the ridge of the great hall in the storm: smoke and warmth pour out of the opening
EXPO=1.45; SN=(.62,.71,.82); M['snk']=pbr('snk',rough=.8,noise=.12,nscale=.7,bump=.05,bscale=3,spec=.25); blocks('rst',.8,.4,.016); q0=random.Random(4)
sl=math.radians(43)
for s in(-1,1):
    Q=Matrix.Rotation(s*sl,3,'Y'); L_=9.
    for j in range(26):
        for i in range(56):
            if s*1>0 and False: continue
            y=-11+i*.40+(j%2)*.2; d=.15+j*.34
            if abs(y)<1.0 and d<1.15: continue
            c=Vector((s*d*math.cos(sl),y,-d*math.sin(sl))); box('wood',c+Vector((s*.02,0,.03)),(.42,.385,.030),jit((.085,.062,.048),.3),rot=Q@Matrix.Rotation(.06*s,3,'Y'))
    def sn(u,v,s=s): y=v*11.2; d=.30+(u+1)*4.4; hole=math.exp(-((y/1.45)**4))*math.exp(-((d-.3)/1.7)**4); h=.17+.035*math.sin(y*1.7+d)+.03*math.sin(y*4.1-d*2)-.60*hole; return (s*(d*math.cos(sl)+h*math.sin(sl)),y,-d*math.sin(sl)+h*math.cos(sl))
    put(grid('rs%d'%(s+2),'snk',sn,40,120,SN),(0,0,0))
for y0,y1 in((-11,-1.05),(1.05,11)): cyl('snk',(0,y0,.10),(0,y1,.10),.20,SN,seg=14)
for y in(-1.02,1.02): 
    for s in(-1,1): box('beam',(s*.42,y,-.30),(1.30,.13,.16),(.10,.07,.045),rot=Matrix.Rotation(s*sl,3,'Y'))
for x in(-.80,.80): box('beam',(x,0,-.72),(.13,2.1,.13),(.10,.07,.045))
box('beam',(0,0,.02),(.15,2.1,.15),(.08,.055,.035))
# a louver: a small roof above the hole
for y in(-.95,.95): [cyl('wood',(x,y,-.45),(x,y,1.05),.055,(.10,.07,.045),seg=8) for x in(-.62,.62)]
for s in(-1,1): box('wood',(s*.42,0,1.27),(1.08,2.35,.045),(.09,.065,.045),rot=Matrix.Rotation(s*.62,3,'Y')); box('snk',(s*.42+s*.05,0,1.37),(1.06,2.35,.15),SN,rot=Matrix.Rotation(s*.62,3,'Y'))
cyl('snk',(0,-1.18,1.62),(0,1.18,1.62),.11,SN,seg=10)
for i in range(26): y=q0.uniform(-1.1,1.1); s=q0.choice((-1,1)); cyl('snk',(s*.86,y,.98),(s*.86,y,.98-q0.uniform(.05,.22)),.016,(.8,.9,1),r2=.002,seg=6)
# the towers of the castle behind, dark hills
for x,y,h in((7.5,15,7.5),(-9,19,5.0)): cyl('rst',(x,y,-14),(x,y,h),2.4,(.26,.25,.23),seg=32); cyl('snk',(x,y,h+.6),(x,y,h+5.6),2.9,SN,r2=.05,seg=28); cyl('rst',(x,y,h-.6),(x,y,h+.6),2.75,(.27,.26,.24),seg=32); box('win',(x-.6,y-2.4,h-2.6),(.34,.12,.9),(1,1,1))
put(grid('hls','snk',lambda u,v:(u*160,40+(v+1)*90,-16+7*math.sin(u*7+1)*math.cos(v*3)+5*math.sin(u*17)),70,30,(.42,.50,.62)),(0,0,0)); flush()
GLW=light('AREA',(0,0,-2.2),(0,0,1),420,(1,.42,.12),1.2,'glw'); GP=light('POINT',(0,0,-.15),(0,0,0),30,(1,.42,.12),.3,'gp'); light('SUN',(-40,-30,42),(0,0,0),1.9,(.50,.67,1),.03); light('AREA',(9,12,9),(0,0,0),900,(.45,.62,1),6); sky((.021,.033,.062),(.008,.013,.026),1.)
SK=Vol((2.2,.3,3.6),(8.4,3.8,8.6),'rsmoke',.13,.40,scale=.95,lean=(.42,.05),col=(.70,.68,.66)); SK.o.location=(.05,0,3.45); SN1=Snow(9000,(-9,-14,-3),(11,10,10),(3.6,.9,-2.0),r=(.006,.016),near=2.0)
def r1(t,f): SK.set(t+5,7.,1.7); fl=1+.10*math.sin(t*9)+.07*math.sin(t*15); GLW.data.energy=420*fl; GP.data.energy=30*fl; SN1.update(t); u=ease(t/4.2); view(mix3((-2.6,-5.2,1.55),(-4.6,-9.0,3.3),u),mix3((.25,0,.75),(1.7,0,2.3),u),mix3((29,0,0),(25,0,0),u)[0],7,None,t,.02)
ANIM['r1']=r1
