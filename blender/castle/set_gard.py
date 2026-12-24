# the garderobe: a stone box hung on the outside of the wall
EXPO=1.42; SN=(.62,.71,.82); M['snk']=pbr('snk',rough=.8,noise=.12,nscale=.5,bump=.05,bscale=3,spec=.25); blocks('gst',.86,.42,.018); ST_=(.30,.285,.26); IN_=JOBS[0][0]!='c2'
# wall is the plane y=0 (outside is -y); box at x=0, z 0..3.1, sticking out 1.55
BZ=0.; Wx=1.05; Dy=1.55; HB=3.0; HL=.21; HY_=-.98
def wallq(x0,x1,z0,z1): box('gst',((x0+x1)/2,.6,(z0+z1)/2),(x1-x0,1.2,z1-z0),ST_)
wallq(-16,-.52,-26,14); wallq(.52,16,-26,14); wallq(-.52,.52,-26,0); wallq(-.52,.52,2.15,14)
for s in(-1,1): box('gst',(s*(Wx-.14),-Dy/2,HB/2),(.28,Dy,HB),ST_)
box('gst',(0,-Dy+.14,HB/2),(2*Wx-.5,.28,HB),ST_); box('iron',(0,-Dy-.02,1.95),(.20,.08,.95),(.008,.009,.012)); [box('stone',(s*.18,-Dy-.03,1.95),(.14,.12,1.2),(.36,.34,.31)) for s in(-1,1)]; box('stone',(0,-Dy-.03,2.62),(.5,.12,.16),(.36,.34,.31))
box('gst',(0,-Dy/2-.02,HB+.10),(2*Wx+.25,Dy+.25,.24),ST_); bt('snk').add([Vector(v) for v in((-Wx-.2,-Dy-.2,HB+.24),(Wx+.2,-Dy-.2,HB+.24),(Wx+.2,.02,HB+1.35),(-Wx-.2,.02,HB+1.35),(-Wx-.2,.02,HB+.24),(Wx+.2,.02,HB+.24))],[(0,1,2,3),(0,3,4),(1,5,2)],SN)
# floor with a gap under the bench, corbels
box('gst',(0,-.30,-.14),(2*Wx,.62,.28),ST_); [box('gst',(s*(Wx+.30)/2,-1.08,-.14),(Wx-.30,.95,.28),ST_) for s in(-1,1)]; box('gst',(0,-Dy+.10,-.14),(.7,.24,.28),ST_)
for s in(-.82,-.28,.28,.82):
    bt('stone').add([Vector((s*Wx*.98+q,y,z)) for q in(-.14,.14) for y,z in((-(Dy-.04),-.27),(-(Dy-.04),-.50),(-.62,-1.02),(0,-1.95),(0,-.27))],[(0,1,2,3,4),(9,8,7,6,5),(0,5,6,1),(1,6,7,2),(2,7,8,3),(3,8,9,4),(4,9,5,0)],(.115,.110,.102))
# bench with a hole
BY0,BY1=-1.27,-.62
def plank():
    n=44; V=[];ro=[]
    for i in range(n): a=2*pi*i/n; c,s_=math.cos(a),math.sin(a); m=1/max(abs(c)/.78,abs(s_)/((BY1-BY0)/2)); ro.append((c*m,s_*m+(BY0+BY1)/2)); V.append((HL*c,HL*.92*s_+HY_))
    P=[Vector((x,y,.50)) for x,y in V]+[Vector((x,y,.50)) for x,y in ro]+[Vector((x,y,.44)) for x,y in V]; bt('wood').add(P,[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)]+[(i,(i+1)%n,2*n+(i+1)%n,2*n+i) for i in range(n)],(.17,.11,.062))
plank(); box('wood',(0,BY1-.02,.24),(1.56,.05,.50),(.13,.085,.05)); [box('wood',(x,BY1+.012,.24),(.035,.02,.46),(.08,.055,.035)) for x in(-.5,0,.5)]
# outside: long wall, buttress, ground far below, trees, frozen moat
for x in(-7.5,7.2): box('gst',(x,-.6,-9),(1.8,1.6,34),ST_); 
for z in(-7.4,6.4): box('stone',(0,-.10,z),(32,.34,.30),(.36,.34,.31)); box('snk',(0,-.14,z+.2),(32,.42,.12),SN)
for x,z in((-4.2,1.2),(4.3,2.),(-4.,-5.),(3.8,-6.)): box('iron',(x,-.02,z),(.30,.08,1.7),(.008,.009,.012)); [box('stone',(x+s*.24,-.04,z),(.18,.16,2.0),(.36,.34,.31)) for s in(-1,1)]
GZ=-21.; put(grid('gg','snk',lambda u,v:(u*70,(v-1)*60+.5,GZ+.5*math.sin(u*9)*math.cos(v*7)+2.2*max(0,-(v)-.3)),80,70,SN),(0,0,0)); q3=random.Random(3)
for i in range(60): x,y=q3.uniform(-50,50),q3.uniform(-95,-16); fir(x,y,GZ-.3,q3.uniform(5,9),q3)
for i in range(16): ball('snk',(q3.uniform(-.9,.9),-q3.uniform(.7,1.5),GZ+.1),q3.uniform(.2,.5),SN,s=(1.2,1,.5),u=10,v=6)
flush()
light('SUN',(-34,-40,38),(0,0,0),1.75,(.50,.67,1),.03); sky((.021,.033,.062),(.008,.013,.026),1.); SN1=Snow(13000,(-14,-26,-21),(14,.0,9),(3.2,.5,-1.6),r=(.010,.024),near=3.)
WG=box; CLt=light('POINT',(.62,-.45,1.35),(0,0,0),7,(1,.55,.22),.03,'cand'); cyl('pil',(.62,-.30,1.14),(.62,-.30,1.28),.018,(.75,.68,.5)); box('stone',(.66,-.28,1.10),(.24,.2,.06),(.34,.32,.29)); cyl('globe',(.62,-.30,1.285),(.62,-.30,1.33),.009,(1,1,1),r2=.002); flush(); IL=light('AREA',(-.35,.55,2.0),(0,-1.1,.6),16,(.42,.58,1),.7,'il'); HL_=light('AREA',(0,HY_,-1.6),(0,HY_,.5),55,(.48,.66,1),.6,'up')
UPS=Snow(900,(-.75,-1.35,-1.0),(.75,-.25,2.3),(.10,.12,2.1),r=(.0022,.0055),seed=4,shutter=.4,near=.32); EXT=Snow(7000,(-3,-4,-21),(3,.0,.0),(1.6,.3,-.4),r=(.006,.014),seed=9,near=.8)
if IN_:
    LG=Person('fan',2,'short02',None,None,hair=(.50,.40),beard=True,LEN=.085,nh=42000); BRE=Breath()
    for n_,p_ in LG.a.parts.items():
        if 'suit' in n_: p_[0].data.materials[0]=woolmat((.52,.47,.38))
box('gst',(0,3.2,1.2),(6,.4,5),(.10,.095,.09)); box('gst',(0,2.2,-.2),(6,2.4,.3),(.12,.11,.10)); flush()
def RESET(): 
    if IN_: [setattr(o,'hide_render',True) for o in LG.a.objs+[h.o for h in LG.things]+[p[0] for p in BRE.p]]
def wx(t,ext): SN1.update(t); SN1.o.hide_render=not ext; UPS.update(t); EXT.update(t); UPS.o.hide_render=EXT.o.hide_render=ext; CLt.data.energy=7*(1+.35*math.sin(t*13)*math.sin(t*3.1))
def c2(t,f): wx(t,True); u=ease(t/5.); view(mix3((6.2,-13.5,-2.6),(3.4,-8.6,-1.6),u),mix3((.4,-.6,.2),(0,-.8,1.0),u),mix3((25,0,0),(27,0,0),u)[0],9,None,t,.03)
def c3(t,f): wx(t+5,False); EXT.o.hide_render=True; u=ease(t/3.5); view(mix3((-.10,1.15,1.72),(0,-.30,1.42),u),mix3((0,-.95,.62),(0,HY_,.45),u),mix3((22,0,0),(28,0,0),u)[0],5,None,t,.005)
def c4(t,f): wx(t+9,False); u=ease((t-.1)/2.9); z=1.36-5.4*max(0,(t-.35)/3.1)**2.0; view((0+.02*math.sin(t),HY_+.004,z),(0,HY_-.01-.55*u,z-3),mix3((26,0,0),(20,0,0),u)[0],8,mix3((.9,0,0),(16,0,0),ease(t/1.6))[0],0,0)
def c5(t,f):
    wx(t+14,False); EXT.o.hide_render=True; [setattr(o,'hide_render',bool(o.get('hid'))) for o in LG.a.objs+[h.o for h in LG.things]]; a=LG.a; stand(a,t+3,.03,.18,0,0,seed=2,arms='down',lk=(0,key(t,(0,.30),(.7,.32),(1.5,-.05))),worry=.9); LG.sync(); BRE.update(t,a,per=2.4,ph=.2,amp=.7); IL.location=(-.55,-.95,2.15); IL.rotation_euler=(Vector((.03,.05,1.5))-Vector(IL.location)).to_track_quat('-Z','Y').to_euler(); IL.data.energy=15; CLt.data.energy*=.28; h=Vector(a.head_point(a.d['mouth']))+Vector((0,0,.05)); view(h+Vector((-.12,-.86+.03*t,-.06)),h+Vector((0,0,-.02)),36,4,None,t+1,.004)
for q in('c2','c3','c4','c5'): ANIM[q]=globals()[q]
