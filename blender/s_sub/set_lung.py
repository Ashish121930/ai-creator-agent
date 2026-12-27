env('studio_small_03_1k',.6,1.0,(.030,.110,.34),(.006,.018,.075)); EXPO=-.15; area((1.6,-2.6,2.6),(0,0,1.3),1.1,60,(1,.95,.88)); area((-2.0,-1.8,1.6),(0,0,1.3),1.1,45,(.5,.72,1)); area((.6,2.2,2.2),(0,0,1.3),1.,45,(1,.8,.6))
sm('xbod',(.20,.50,.95),.35,emit=(.05,.22,.7,.35)); XF=mix_fade(MT['xbod']); sm('lung9',(.86,.30,.28),.42,nor='leather_n',ns=5,nst=.35,coat=.35); sm('trac',(.88,.74,.62),.45,coat=.2); em('aird',(.45,.88,1.),1.7); sm('bubl',(.45,.80,1.),.02,alpha=.22,coat=1.,emit=(.15,.5,.9,.20)); em('crk',(1,.10,.03),3.)
M=Pax('dad'); a_=M.a; hide(a_.objs); B9=a_.parts['body'][0]; B9.hide_render=False; B9.data.materials.clear(); B9.data.materials.append(MT['xbod']); XF.default_value=.10
for n_,p_ in a_.parts.items():
    if 'suit' in n_: p_[0].hide_render=False; p_[0].data.materials.clear(); p_[0].data.materials.append(MT['xbod']); CLO=p_[0]
act(a_,0.,(0,0,0),0.,L=np.array([.52,-.05,.95]),R=np.array([-.52,-.05,.95]),lk=(0,-.05),seed=2); C=np.array(a_.Pw[a_.I['Spine1']])+np.array([0,-.035,.085])
LG=[]
for s in(-1,1):
    p=P_(); sp=lambda c,r:p.lathe('lung9',[(math.sin(q),-math.cos(q)) for q in np.linspace(0,pi,18)],24,Matrix.Translation(c)@Matrix.Diagonal((*r,1))); sp((0,0,-.03),(.060,.066,.108)); sp((-s*.012,0,.065),(.044,.050,.070)); sp((s*.012,.005,-.095),(.056,.060,.052)); o=ob(p.make('lung')); m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=.006; m.use_smooth_shade=True; q=o.modifiers.new('s','SMOOTH'); q.factor=.6; q.iterations=8; o.location=C+np.array([s*.070,0,0]); LG.append(o)
p=P_(); T0=C+[0,.0,.20]; T1=C+[0,.01,.075]; p.tube('trac',resample([T0,T0*.4+T1*.6,T1],[1]*3,14)[0],.0125,16); [p.tube('trac',[tuple(T0+(T1-T0)*(i/14)+np.array([.0145*math.cos(k),.0145*math.sin(k),0])) for k in np.linspace(0,2*pi,20)],.0026,6,False) for i in range(1,14)]; [p.tube('trac',resample([T1,T1+[s*.03,0,-.02],C+[s*.066,-.0,.0]],[1]*3,10)[0],[.011]*5+[.008]*5,12) for s in(-1,1)]; TR=ob(p.make('tr'))
AD=Dots('aird',.0045,420,2); aq=np.random.default_rng(3).normal(0,1,(420,3)); aq/=np.linalg.norm(aq,axis=1)[:,None]; ar=np.random.default_rng(4).uniform(0,1,420)**.4; L5=MT['lung9'].node_tree; LB=[q for q in L5.nodes if q.type=='BSDF_PRINCIPLED'][0]; LB.inputs['Emission Color'].default_value=(1,.05,.02,1); LF=mix_fade(MT['lung9']); LF.default_value=1.
BU=ob(P_().lathe('bubl',[(math.sin(q),-math.cos(q)) for q in np.linspace(0,pi,48)],72).make('bub')); BD=Dots('aird',.026,240,2); bq=np.random.default_rng(6).normal(0,1,(240,3)); bq/=np.linalg.norm(bq,axis=1)[:,None]; br=np.random.default_rng(7).uniform(0,1,240)**.38; RB=Dots('aird',.012,120,2); rq=np.random.default_rng(8).uniform(-1,1,(120,4)); GLW=point(tuple(C+[0,-.25,0]),0,(1,.1,.04),.1)
def lungs(t,s,red=0.,j=0.,see=.88):
    for i,o in enumerate(LG): o.scale=(s*(1+j*math.sin(t*47+i)),s*(1+j*math.sin(t*41+i)),s**.7*(1+j*math.sin(t*37))); 
    LF.default_value=see; LB.inputs['Emission Strength'].default_value=red
    i=np.arange(420)%2; c=np.where(i[:,None]==0,C+np.array([-.070,0,-.02]),C+np.array([.070,0,-.02])); w=.0025*np.sin(t*9+np.arange(420)); AD.set(c+aq*ar[:,None]*np.array([.050,.052,.098])*np.array([s,s,s**.7])+w[:,None])
def top(v): hide([BU,BD.o,RB.o],v); hide([B9,CLO,TR,AD.o]+LG,not v)
def c2(t,x,u): top(True); GLW.data.energy=0; s=1.-.38*smooth((t-37.9)/1.0); lungs(t,s); q=smooth(u); view(V3(tuple(C))+V3((.45-.35*q,-1.75+.45*q,.10))+hand(t,1.),V3(tuple(C))+V3((0,0,.03)),41)
ANIM['c2']=c2
def c3(t,x,u):
    top(False); k=smooth((t-40.2)/2.1); r=.105*(1+1.714*k); w=.02*math.sin(t*9)*(1-k*.5); BU.scale=(r*(1+w),r*(1+w),r*(1-w)); c=np.array([0,0,1.3+.03*math.sin(t*2)]); BU.location=c; BD.set(c+bq*(br*r*.88)[:,None]*(1+.03*np.sin(t*8+np.arange(240)))[:,None]); q=rq; RB.set(np.stack([q[:,0]*.75,.35+.5*q[:,1],1.3+1.1*(((q[:,2]+1)/2-t*.45*(1+.4*q[:,3]))%1*2-1)],1)); view(V3((.15*math.sin(t*.5),-2.6,1.3))+hand(t,1.),V3((0,0,1.3)),45)
ANIM['c3']=c3
def c4(t,x,u): top(True); k=smooth((t-43.3)/1.1); s=.62+.56*k; h=smooth((t-44.5)/.3); lungs(t,s,1.6*h*(.7+.3*math.sin(t*22)),.012*h,.92); GLW.data.energy=3.*h; q=smooth(u); view(V3(tuple(C))+V3((-.30+.25*q,-1.5+.35*q,.06))+hand(t,1.+3*h),V3(tuple(C))+V3((0,0,.02)),41)
ANIM['c4']=c4
