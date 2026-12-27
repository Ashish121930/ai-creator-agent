"""Detroit, 1969, at night"""
env('dikhololo_night_1k',.35,1.0,(.018,.032,.095),(.055,.050,.085)); EXPO=.45; exec(open(DIR9+'/pizza.py').read())
sm('brk',(.24,.085,.055),.85,nor='brick_n',ns=1.2,nst=.8,grime=.35,gs=.4); sm('brk2',(.17,.12,.10),.85,nor='brick_n',ns=1.2,nst=.8,grime=.35,gs=.4); sm('side',(.21,.21,.22),.75,grime=.35,gs=.5); sm('asph',(.028,.030,.036),.32,nor='carpet_n',ns=1.5,nst=.5,grime=.3,gs=.3,coat=.4); em('wlit',(1,.70,.32),2.4); em('wlit2',(.55,.75,1.),1.); em('neon',(1,.10,.16),7.); em('lampb',(1,.78,.45),14.); sm('door9',(.10,.16,.13),.5); sm('trim',(.32,.31,.29),.6); sm('hood',(.035,.037,.045),.85); sm('dark9',(.010,.011,.014),.9)
p=P_(); p.rbox('asph',(0,-4.6,-.08),(60,6.4,.1),0,1); p.rbox('side',(0,.2,-.02),(60,3.2,.14),.02,2); [p.rbox('trim',(-28+1.8*i,.2,.0505),(.012,3.2,.002),0,1) for i in range(32)]; p.rbox('side',(0,-9.4,-.02),(60,3.2,.14),.02,2); RR_=random.Random(5)
for b,(x0,x1,h,mt) in enumerate(((-13,-6.2,8.5,'brk2'),(-6.2,1.3,7.2,'brk'),(3.3,10,9.0,'brk2'),(10,18,7.,'brk'))):
    p.rbox(mt,((x0+x1)/2,3.3,h/2),(x1-x0,3.,h),.02,1); p.rbox('trim',((x0+x1)/2,1.78,h-.1),(x1-x0+.1,.22,.35),.03,2); p.rbox('trim',((x0+x1)/2,1.78,3.1),(x1-x0,.12,.22),.02,1); n=int((x1-x0)/1.7)
    for i in range(n):
        for z in(4.4,6.4):
            if z<h-.8: x=x0+(i+.5)*(x1-x0)/n; p.rbox('wlit' if RR_.random()<.35 else 'dark9',(x,1.795,z),(.8,.02,1.25),0,1); p.rbox('trim',(x,1.78,z-.68),(.95,.10,.08),.01,1); p.rbox('trim',(x,1.78,z),(.04,.05,1.25),0,1)
p.rbox('dark9',(2.3,7.,3.),(2.1,.1,8.),0,1); p.rbox('asph',(2.3,4.2,-.02),(2.0,5.,.13),0,1)
p.rbox('wlit',(-2.9,1.795,1.55),(2.6,.02,1.7),0,1); p.rbox('trim',(-2.9,1.77,.60),(2.8,.12,.18),.01,1); p.rbox('door9',(-.4,1.77,1.05),(1.0,.08,2.1),.02,2); p.rbox('wlit',(-.4,1.72,1.45),(.62,.02,.9),0,1); p.rbox('door9',(6.4,1.77,1.05),(1.0,.08,2.1),.02,2); p.rbox('dark9',(8.2,1.795,1.55),(2.0,.02,1.5),0,1)
for x in(-7.5,4.6): p.tube('hood',[(x,-1.05,.05),(x,-1.05,4.0),(x+.35,-1.05,4.35),(x+.9,-1.05,4.35)],.055,14); p.cushion('lampb',(x+.95,-1.05,4.27),(.34,.20,.10),.04,None,0,6)
ob(p.make('street')); text3('PIZZA','neon',.52,.02,None,(-2.9,1.70,2.72),(pi/2,0,0)); area((-6.5,-1.05,4.2),(-6.5,-.6,0),.35,170,(1,.74,.42)); area((5.55,-1.05,4.2),(5.2,-.3,0),.35,190,(1,.74,.42)); area((-2.9,1.2,1.7),(-2.9,-1.5,.6),1.3,60,(1,.72,.38)); area((.5,-7.,5.),(1.5,0,1),3.,130,(.45,.60,1.)); NG_=point((-2.9,1.2,2.8),14,(1,.15,.2),.2); fogify(['brk','brk2','side','asph','trim'],14,46,(.045,.045,.085),.9)
exec(open(DIR9+'/bug.py').read()) if os.path.exists(DIR9+'/bug.py') else None
M=Pax('pil'); T1=Pax('teen',(.035,.037,.045),'hd1'); T2=Pax('mec',(.045,.040,.040),'hd2'); BXS=[]
for i in range(2): e,L=box_(); BXS.append((e,L))
PZ=pizza_(); hide([PZ])
def hoods(P):
    H=empty(); p=P_(); p.lathe('hood',[(.118*math.sin(q),-.135*math.cos(q)) for q in np.linspace(.5,pi,24)],30); o=ob(p.make('hd'),par=H); o.scale=(1.,1.12,1.); p=P_(); p.rbox('dark9',(0,-.085,-.045),(.15,.07,.09),.03,3); ob(p.make('bandana'),par=H)
    def put(): a=P.a; R=a.R[a.I['Head']].astype(float); c=np.array(a.Pw[a.I['Head']])+R@np.array([0,.012,.085]); H.matrix_world=Matrix.Translation(Vector(c))@Matrix(R.tolist()).to_4x4()
    return put
U1,U2=hoods(T1),hoods(T2)
def carry(a,G,root): pass
def boxat(c,rz,k=0): 
    for i,(e,L) in enumerate(BXS): e.location=(c[0],c[1],c[2]+.050*i); e.rotation_euler=(0,0,rz); L.rotation_euler=(0,0,0)
def walkto(t,x0,v,y,rz): 
    s=t*1.85; x=x0+v*t; f=math.sin(s*pi); c=math.cos(s*pi); F=np.array([math.sin(rz),-math.cos(rz),0]); S_=np.array([math.cos(rz),math.sin(rz),0]); loc=(x,y,.05); C=np.array(loc)+F*.36+np.array([0,0,1.02+.008*math.cos(2*s*pi)]); act(M.a,t,loc,rz,L=C+S_*.20+[0,0,-.03]-F*.02,R=C-S_*.20+[0,0,-.03]-F*.02,lean=.03,feet=((.10,-.02+.27*f),(-.10,-.02-.27*f)),lift=(.08*max(0,-c),.08*max(0,c)),lk=(.05*math.sin(t),.0),seed=2,mor={'smile':.4},lp=(.7,.8,-.6),rp=(-.7,.8,-.6)); boxat(C,rz); return loc
def b1(t,x,u): hide(T1.a.objs+T2.a.objs); hide([o for o in S.objects if o.name.startswith(('hd','bandana'))]); l=walkto(x,-4.8,1.05,-.15,pi/2); q=smooth(u); view(V3((l[0]+2.7-.9*q,-4.3+.4*q,1.5))+hand(t,5),V3((l[0]+.35,.2,1.25)),30)
ANIM['b1']=b1
def rob(t,k):
    hide(T1.a.objs+T2.a.objs,False); act(T1.a,t,(4.15-.5*k,-.35,.05),-pi/2-.05,L=None,R=None,lean=.05,feet=((.14,-.10),(-.14,.10)),lk=(0,.05),seed=5); act(T2.a,t+2,(4.75-.4*k,.45,.05),-pi/2+.12,lean=.03,feet=((.13,-.08),(-.13,.10)),lk=(0,.05),seed=6); U1(); U2(); [o.__setattr__('hide_render',False) for o in S.objects if o.name.startswith(('hd','bandana'))]
def b2(t,x,u):
    l=walkto(min(x,1.0),.35,1.0,-.15,pi/2) if x<1. else None
    if x>=1.: s=smooth((x-1.)/.35); loc=(1.35,-.15,.05); C=np.array([1.35+.36-.10*s,-.15,1.07]); act(M.a,t,loc,pi/2,L=C+[-.02,.20,-.03],R=C+[-.02,-.20,-.03],lean=.03-.10*s,feet=((.10,-.12),(-.10,.12)),lk=(0,0),seed=2,mor={'worry':s,'open':.4*s},lp=(.7,.8,-.6),rp=(-.7,.8,-.6)); boxat(C,pi/2)
    rob(t,smooth((x-.6)/1.2)); q=smooth(u); view(V3((-.35+.2*q,-2.1+.1*q,1.72))+hand(t,5),V3((2.3,-.05,1.18)),27)
ANIM['b2']=b2
def b3(t,x,u):
    hide(T1.a.objs+T2.a.objs+M.a.objs); hide([o for o in S.objects if o.name.startswith(('hd','bandana'))]); hide([PZ],False); f=lambda t0,h:max(0,h-.5*9.8*max(0,t-t0)**2) if t>t0 else h; z=f(14.55,1.0); y=t-14.55-.45; k=smooth(y/.5) if y>0 else 0; e,L=BXS[0]; e.location=(1.6,-.2,.055+z); e.rotation_euler=(0,.25*(z>0)*math.sin(t*9),.4); L.rotation_euler=(-2.3*k,0,0); e2,L2=BXS[1]; z2=f(14.62,1.1); e2.location=(2.15,-.62,.055+z2); e2.rotation_euler=(.2*(z2>0),0,-.5); PZ.location=(1.6+.10*k,-.2-.30*k,.055+z+.012+(.05*math.sin(pi*min(1,k))-.010*k)); PZ.rotation_euler=(-.10*math.sin(pi*k),0,.4+.6*k); q=smooth(u); view(V3((1.75-.1*q,-2.05+.25*q,1.15))+hand(t,4+14*math.exp(-8*max(0,y))*(y>0)),V3((1.78,-.32,.12)),33)
ANIM['b3']=b3
