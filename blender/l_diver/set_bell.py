"""inside the diving bell, cut open; the hatch in the floor opens on the sea"""
env('studio_small_03_1k',.18,1.0,(.006,.050,.095),(.0015,.012,.026)); EXPO=.2; os.environ['TMB']='24'
sm('bwal',(.48,.50,.48),.42,nor='plastic_n',ns=2,nst=.15,grime=.14,gs=1.2); sm('tcut',(.95,.42,.03),.45); sm('bout',(.62,.63,.60),.4); sm('belo',(.75,.20,.02),.45); em('tlmp',(1,.90,.74),7.); sm('tpip',(.50,.53,.55),.35,.5); sm('gcap',(.03,.032,.035),.4); sm('seaw',(.012,.13,.22),.06,alpha=.62,coat=1.,emit=(.004,.05,.09,.4)); sm('wyel',(.90,.55,.02),.35,coat=.4); em('dial',(.85,.95,1.),1.2)
R0=1.32; s=Sol(['bout','bwal','tcut']); sph=lambda r,n=40:P_().lathe('steel',[(r*math.sin(a),-r*math.cos(a)) for a in L_(0,pi,n)],72); s.add(sph(R0+.07)); s.add(cyl_(0,0,-1.95,-1.1,.47,56)); s.sub(sph(R0)); s.sub(cyl_(0,0,-2.2,-.9,.40,56)); s.cut((0,-2,0),(6,4,6),2); s.done(None,.5)
p=P_(); FL9=-.98; q=[(math.sqrt(R0**2-FL9**2)*math.cos(a),math.sqrt(R0**2-FL9**2)*math.sin(a)) for a in L_(0,pi,40)]; o2=[(.42*math.cos(a),.42*math.sin(a)) for a in L_(0,pi,40)]; p.add([(a,b,FL9) for a,b in q]+[(a,b,FL9) for a,b in o2],[(k,k+1,41+k-0,40+k) for k in range(39)],'gcap',False); p.tube('wyel',[(.43*math.cos(a),.43*math.sin(a),FL9+.02) for a in L_(0,pi,40)],.022,10)
for a0,a1 in((.05,.95),(pi-.95,pi-.05)): V=[(r*math.cos(a),r*math.sin(a),z) for z in(-.62,-.55) for r in(.82,1.24) for a in L_(a0,a1,14)]; n=14; p.add(V,[(k,k+1,n+k+1,n+k) for k in range(n-1)]+[(2*n+k,3*n+k,3*n+k+1,2*n+k+1) for k in range(n-1)]+[(k,2*n+k,2*n+k+1,k+1) for k in range(n-1)],'dblk',False)
for i in range(6): a=.5+i*.42; p.tube('tpip',[(1.24*math.cos(a),1.24*math.sin(a),-.42),(1.27*math.cos(a),1.27*math.sin(a),0),(1.10*math.cos(a),1.10*math.sin(a),.62),(.55*math.cos(a),.55*math.sin(a),1.12)],.018+.006*(i%2),10)
for i,a in enumerate((1.05,1.35,1.62,1.95)): T=Matrix.Translation((1.17*math.cos(a),1.17*math.sin(a),.34-.05*(i%2)))@Matrix.Rotation(a+pi/2,4,'Z')@Matrix.Rotation(-pi/2,4,'X'); p.lathe('gcap',[(0,-.03),(.085,-.03),(.085,.02),(.075,.022)],26,T); p.lathe('dial',[(0,.014),(.074,.014)],26,T); p.rbox('sred',tuple(T@V3((.02,.0,.018))),(.05,.05,.008),.001,1)
for i in range(6): p.tube('umbl',[(-.88+.0*i+.17*math.cos(a),.86,.10+.02*i*0+.17*math.sin(a)) if False else (-.92+.20*math.cos(a)*(1-.04*i),.62+.03*i,.05+.20*math.sin(a)*(1-.04*i)) for a in L_(0,2*pi,36)],.022,10,False)
p.lathe('tlmp',[(0,-.02),(.11,-.015),(.11,0)],28,Matrix.Translation((0,.25,1.27))); ob(p.make('bfit')); HD=empty((0,.44,FL9+.02)); g=P_(); g.lathe('bout',[(0,-.03),(.40,-.03),(.43,-.01),(.43,.02),(0,.05)],48,Matrix.Translation((.44,0,0))); g.tube('sred',[(.44+.13*math.cos(a),.13*math.sin(a),.11) for a in L_(0,2*pi,30)],.014,8,False); [g.tube('sred',[(.44,0,.10),(.44+.13*math.cos(a),.13*math.sin(a),.11)],.010,8) for a in(.4,2.5,4.6)]; g.tube('spst',[(.44,0,.04),(.44,0,.11)],.02,10); ob(g.make('hat'),(0,0,0),(0,0,-pi/2),HD)
WS=ob(bpy.data.meshes.new('ws')); gr=[(r,a) for r in L_(0,.398,12) for a in L_(0,2*pi,41)[:40]]
ob(P_().tube('belo',[(1.62,.0,-2.1),(1.62,.0,1.4)],.05,12).tube('belo',[(-1.62,.0,-2.1),(-1.62,.0,1.4)],.05,12).tube('belo',[(-1.62,0,-2.05),(-1.2,1.1,-2.05),(0,1.62,-2.05),(1.2,1.1,-2.05),(1.62,0,-2.05)],.05,12).make('cage')); SN=Dots('bub',.008,420,1); nq=np.random.default_rng(9).uniform(-1,1,(420,4)); area((-1.6,-4.,2.0),(0,.3,0),1.8,120,(1,.94,.86)); area((2.4,-3.2,-.6),(0,.3,-.5),1.5,42,(.5,.75,1)); point((0,.3,1.12),14,(1,.88,.70),.07); area((0,3.4,1.5),(0,0,0),2.4,60,(.35,.7,1.)); UPA=[arrow_(.42,.055,'ablu') for _ in range(5)]; DNA=[arrow_(.34,.050) for _ in range(5)]
DVR=[]
def need_(i,nm):
    while len(DVR)<=i: DVR.append(None)
    if DVR[i] is None: DVR[i]=Diver(nm)
for j in JOBS:
    if j[0] in('e4','e6','e7'): need_(0,'pil'); need_(1,'afm'); need_(2,'teen')
    else: need_(0,'pil'); need_(1,'afm'); need_(2,'teen')
def sea(t,lev=-1.30):
    z=[lev+.012*math.sin(9*r+t*3)*(r<.39)+.010*math.sin(7*r*math.cos(a)+t*2.2) for r,a in gr]; p=P_(); V=[(r*math.cos(a),r*math.sin(a),h) for (r,a),h in zip(gr,z)]; p.add(V,[(i*40+k,(i+1)*40+k,(i+1)*40+(k+1)%40,i*40+(k+1)%40) for i in range(11) for k in range(40)],'seaw'); p.lathe('seaw',[(.398,-2.6),(.398,lev-.004)],48); old=WS.data; WS.data=p.make('ws'); bpy.data.meshes.remove(old)
def base(t,hatch=0.,up=0.,dn=0.):
    HD.rotation_euler=(-1.78*hatch,0,0); sea(t); q=nq; SN.set(np.stack([np.where(q[:,0]>0,1,-1)*(1.75+2.4*np.abs(q[:,0])),.1+2.2*np.abs(q[:,1]),2.6*(((q[:,2]+.03*t)+1)%2-1)],1))
    for i,(a,b) in enumerate(zip(UPA,DNA)): s=max(0,min(1.12,up(i))) if callable(up) else up; hide([a],s<.03); a.scale=(max(.02,s),)*3; a.location=((i-2)*.15,-.10,-1.78+.03*math.sin(t*5+i)); s=max(0,min(1.12,dn(i))) if callable(dn) else dn; hide([b],s<.03); b.scale=(max(.02,s),)*3; b.rotation_euler=(pi,0,0); b.location=((i-2)*.15,-.10,-.84+.03*math.sin(t*5+i))
    for D in DVR: D is not None and D.show(False)
def cu(a,b,lens,t,amp=2.): view(V3(a)+hand(t,amp),V3(b),lens)
def seat(i,t,sx,helm=False,**k): D=DVR[i]; D.show(True,helm); D.P.sit(t,(sx*.84,.42,-.55-.468),sx*-.75*-1 if False else -sx*.95,seat=.468,legs=None,**k); D.set()
def e4(t,x,u): base(t); k=smooth(x/1.6); D=DVR[0]; D.show(True,False); act(D.P.a,t,(-.15+.0*x,.55,FL9-.0),-.4+.5*k,crouch=.30-.05*k,lean=.55-.25*k,L=np.array([.45,.30,-.25]),R=np.array([-.50,.35,-.15]),lk=(.1,-.25),seed=2,feet=((.20,-.1),(-.20,.05))); D.set(); seat(1,t,1,lk=(-.2,.0)); q=smooth(u); cu((1.0-.5*q,-5.3+.3*q,.55),(0,.3,-.08),33,t)
ANIM['e4']=e4
def e6(t,x,u): base(t,smooth((t-126.9)/1.1)); seat(0,t,-1,True,lk=(.1,.35)); seat(1,t,1,False,lk=(-.1,.35)); q=smooth(u); cu((-.9+.7*q,-4.3-.5*q,1.0-.3*q),(0,.2,-.55),32,t)
ANIM['e6']=e6
def e7(t,x,u): base(t,1.,lambda i:bump(t,133.1+.07*i,11,8),lambda i:bump(t,133.9+.07*i,11,8)); seat(0,t,-1,True,lk=(.1,.35)); seat(1,t,1,False,lk=(-.1,.3)); q=smooth(u); cu((.7-.6*q,-3.6-.7*q,-.10-.05*q),(0,.1,-1.12+.1*q),33,t)
ANIM['e7']=e7
def slump(t,helm,mor,lk=(.15,.55)): D=DVR[0]; D.show(True,helm); D.P.sit(t,(-.80,.38,-1.02),.95,seat=.468,lk=lk,lean=-.02,mor=mor); D.set()
def partner(t,i,x,y,rz,L,R,lean=.35,crouch=.34,lk=(0,.15)): D=DVR[i]; D.show(True,False); act(D.P.a,t,(x,y,FL9),rz,L=np.array(L),R=np.array(R),lean=lean,crouch=crouch,lk=lk,seed=4,feet=((.16,-.12),(-.16,.14))); D.set()
BLU=[p[0].data.materials[0] for n,p in DVR[0].P.a.parts.items() if n=='body'][0]; BLU=BLU.copy(); DVR[0].P.a.parts['body'][0].data.materials[0]=BLU; _b=[n for n in BLU.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]; _l=_b.inputs['Base Color'].links; _mx=None
if _l: nt=BLU.node_tree; _mx=nt.nodes.new('ShaderNodeMix'); _mx.data_type='RGBA'; _mx.inputs[0].default_value=0; src=_l[0].from_socket; nt.links.new(src,_mx.inputs[6]); _mx.inputs[7].default_value=(.10,.17,.34,1); nt.links.new(_mx.outputs[2],_b.inputs['Base Color'])
def blue(k): _mx and setattr(_mx.inputs[0],'default_value',k)
HX=empty(); 
def helm_free(M=None): D=DVR[0]; hide([D.H],M is None); M is not None and setattr(D.H,'matrix_world',M)
def i5(t,x,u):
    base(t,1.); blue(.62); on=t<229.35; slump(t,on,{'blink':1.}); k=smooth((t-228.7)/.8); hd=np.array(DVR[0].hd); hp=hd+np.array([.30*k,-.12*k,.55*k]); M0=DVR[0].H.matrix_world.copy(); partner(t,1,.12,.55,-pi/2-.25+pi*0,(hp+[.06,.16,-.02]).tolist(),(hp+[.04,-.20,-.02]).tolist(),.22,.30)
    hide([DVR[0].H],False); hide(DVR[0].hair,False); DVR[0].H.matrix_world=Matrix.Translation(Vector(hp-hd))@M0; q=smooth(u); cu((.75-.35*q,-2.5+.4*q,.30),(-.45,.35,-.10),33,t)
ANIM['i5']=i5
def i6(t,x,u):
    base(t,1.); bl=.62*(1-smooth((t-234.2)/1.6)); blue(bl); c=smooth((t-234.0)/.5); slump(t,False,{'blink':1-smooth((t-234.6)/.4),'open':.35*c*(.5+.5*math.sin((t-234)*4))+.1},(.15,.40-.45*c)); hd=np.array(DVR[0].hd); br=smooth((math.sin((t-231.5)*2.4)-.1)/.5) if t<234 else 0; partner(t,1,.10-.0*br,.50,-pi/2-.25,(hd+[.12,.10,-.02]).tolist(),(hd+[.14,-.14,-.06]).tolist(),.34+.24*br,.34,(0,.10+.05*br)); q=smooth(u); cu((.55-.3*q,-2.05+.25*q,.18),(-.42,.35,-.08),34,t)
ANIM['i6']=i6
def j1(t,x,u): base(t,1-smooth((t-241.5)/1.)); blue(.0); slump(t,False,{'smile':.25,'open':.05},(.25+.1*math.sin(t*.8),.10)); partner(t,1,.55,.62,-pi/2+.2,(.10,.45,-.35),(.12,.25,-.40),.15,.28); q=smooth(u); cu((.4-.4*q,-3.1-1.9*q,.45),(-.25+.25*q,.3,-.12),33,t)
ANIM['j1']=j1
