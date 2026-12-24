# a town at night: the curfew bell, and windows going dark one after another
EXPO=1.45; SN=(.62,.71,.82); M['snk']=pbr('snk',rough=.8,noise=.12,nscale=.7,bump=.05,bscale=3,spec=.25); blocks('tst',.62,.31,.014); qb=random.Random(12)
M['bronze']=pbr('bronze',rough=.42,noise=.4,nscale=5,bump=.004,bscale=30,metal=1)
TWN=[]
def house(x,y,z,w,d,h,rz,k):
    m='wt%d'%(k%9)
    def f():
        box('plaster',(0,0,h/2),(w,d,h),jit((.21,.175,.135),.15)); rh=w*.75
        for q in(-.5,0,.5): box('beam',(q*w*.96,-d/2-.03,h/2),(.13,.07,h),(.055,.038,.028))
        for zz in(.1,h*.5,h-.06): box('beam',(0,-d/2-.03,zz),(w,.07,.13),(.055,.038,.028))
        bt('plaster').add([Vector(v) for v in((-w/2,-d/2,h),(w/2,-d/2,h),(0,-d/2,h+rh))],[(0,1,2)],(.19,.16,.125)); e=.35
        bt('snk').add([Vector(v) for v in((-w/2-e,-d/2-e,h-e*1.4),(0,-d/2-e,h+rh+.12),(0,d/2+e,h+rh+.12),(-w/2-e,d/2+e,h-e*1.4),(w/2+e,-d/2-e,h-e*1.4),(w/2+e,d/2+e,h-e*1.4))],[(0,1,2,3),(4,5,2,1)],SN); box('stone',(w*.22,d*.1,h+rh*.8),(.55,.55,1.7),(.24,.22,.20)); box('snk',(w*.22,d*.1,h+rh*.8+.9),(.62,.62,.12),SN)
        for wx in(-.25,.25):
            for zz in((h*.28,h*.74) if h>4 else (h*.5,)):
                if qb.random()<.72: box(m,(wx*w,-d/2-.05,zz),(.62,.05,.72),(1,1,1)); box('beam',(wx*w,-d/2-.09,zz),(.05,.04,.74),(.04,.03,.02)); box('beam',(wx*w,-d/2-.09,zz),(.64,.04,.05),(.04,.03,.02))
        box('wood',(0,-d/2-.05,.95),(.95,.07,1.9),(.09,.06,.04))
    g=group(f); g.location=(x,y,z); g.rotation_euler=(0,0,rz)
WE=[]
for i in range(9): M['wt%d'%i],e_=emis('wt%d'%i,(1,.42,.12),6); WE.append(e_)
gz=lambda x,y:-15.5+.020*y+1.0*math.sin(x*.05)*math.cos(y*.04)
k=0
for r_ in range(7):
    for c_ in range(-7,8):
        x=c_*7.0+qb.uniform(-1.,1.)+(r_%2)*3; y=16+r_*10.5+qb.uniform(-1.2,1.2)
        if abs(x-.5*r_)<2.6: continue
        house(x,y,gz(x,y),qb.uniform(4.4,5.8),qb.uniform(5,6.5),qb.choice((3.2,5.4,5.8)),qb.uniform(-.16,.16),k); k+=1
put(grid('tgr','snk',lambda u,v:(u*170,(v+1)*110-20,gz(u*170,(v+1)*110-20)-.05),90,70,SN),(0,0,0)); put(grid('th2','snk',lambda u,v:(u*260,140+(v+1)*50,-16+(v+1)*9+6*math.sin(u*9)+4*math.sin(u*21+2)),80,20,(.40,.48,.60)),(0,0,0))
# belfry round the camera: posts, sill, beam, roof edge
for x in(-1.75,1.75): box('tst',(x,0,1.2),(.62,.62,5.2),(.30,.275,.245)); box('snk',(x,-.02,-.02),(.70,.70,.10),SN) if False else None
box('tst',(0,.05,-1.05),(5.2,.66,1.5),(.30,.275,.245)); box('snk',(0,.05,-.25),(2.9,.68,.12),SN); box('beam',(0,0,2.42),(3.3,.30,.34),(.11,.07,.042)); box('tst',(0,.05,3.3),(5.2,.66,1.2),(.30,.275,.245)); flush()
def prof(v): # bell profile: v 0 lip .. 1 crown
    P=[(.62,0),(.60,.06),(.52,.20),(.44,.42),(.395,.64),(.365,.80),(.30,.90),(.14,.955),(.0,.96)]; i=min(int(v*8),7); u=v*8-i; return tuple(P[i][q]*(1-u)+P[i+1][q]*u for q in(0,1))
def bellf(u,v): r_,z=prof((v+1)/2); a=u*pi; return (r_*math.cos(a),r_*math.sin(a),z-1.18)
BE=bpy.data.objects.new('bell',None); S.collection.objects.link(BE); BE.location=(0,0,2.30); o=put(grid('bel','bronze',bellf,64,40,(.42,.27,.13)),(0,0,0)); o.modifiers.new('t','SOLIDIFY').thickness=.045; o.parent=BE
g=group(lambda:[box('wood',(0,0,-.10),(1.5,.24,.26),(.12,.075,.045)),[box('iron',(x,0,-.15),(.06,.27,.40),IR) for x in(-.22,.22)],[cyl('bronze',(.605*math.cos(a),.605*math.sin(a),-1.12),(.605*math.cos(a+.14),.605*math.sin(a+.14),-1.12),.022,(.42,.27,.13),seg=8) for a in np.arange(0,6.28,.13)]]); g.parent=BE
CLP=group(lambda:[cyl('iron',(0,0,0),(0,0,-.95),.025,IR,seg=10),ball('iron',(0,0,-.98),.085,IR,u=20,v=12)]); CLP.location=(0,0,2.02)
light('SUN',(-50,-22,40),(0,0,0),1.7,(.50,.67,1),.03); light('AREA',(-3.2,-3.2,2.6),(0,0,1.2),95,(.45,.62,1),1.4); LN_=light('POINT',(1.15,-.75,.55),(0,0,0),26,(1,.52,.2),.08,'lan'); sky((.021,.033,.062),(.009,.014,.028),1.)
SN1=Snow(12000,(-22,-1.5,-14),(22,46,9),(1.7,-.5,-2.1),r=(.012,.030),near=3.)
def t1(t,f):
    w=2*pi/1.86; a=.62*math.sin(w*t+.6); BE.rotation_euler=(a,0,0); CLP.rotation_euler=(a*1.0-.40*math.sin(w*t+.6-.85),0,0); SN1.update(t)
    for i,e_ in enumerate(WE): ti=1.0+[2.9,.4,1.7,3.4,.9,2.2,1.3,3.0,.1][i]; e_.inputs[1].default_value=6*(1-ease((t-ti)/.35))+.0
    LN_.data.energy=26*(1+.12*math.sin(t*9)); u=ease(t/5.6); view(mix3((.55,-3.4,1.55),(-.10,-2.85,1.50),u),mix3((.05,1.5,.95),(0,6,-.35),u),mix3((23,0,0),(24,0,0),u)[0],9,3.4 if t<1.5 else 3.4+22*ease((t-1.5)/1.6),t,.008)
ANIM['t1']=t1
