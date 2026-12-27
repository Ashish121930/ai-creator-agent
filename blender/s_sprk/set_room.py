"""office hallway with ten sprinklers; camera looks along -y -> +y"""
env('st_fagans_interior_1k',.35,0.)
for k,v in dict(wal=((.62,.64,.63),.7),base=((.10,.11,.12),.5),tile=((.70,.71,.71),.85),grid=((.55,.56,.57),.5),dr=((.30,.17,.09),.42),frm=((.13,.14,.15),.45),plant=((.05,.20,.04),.6),pot=((.75,.74,.71),.5),binm=((.05,.055,.06),.35)).items(): sm(k,v[0],v[1],nor='plastic_n' if k!='tile' else 'carpet_n',ns=3,nst=.2 if k!='tile' else .5)
sm('carp',(.055,.075,.12),.97,nor='carpet_n',ns=5,nst=1.,grime=.2); em('pan',(1,.97,.92),2.6); em('exitg',(.1,1,.25),1.6); em('strobe',(1,1,1),0.); sm('alrm',(.65,.01,.01),.3,coat=.4)
RW,RL_,RH=2.5,13.,2.7; p=P_(); p.rbox('carp',(0,RL_/2-2,-.05),(RW,RL_,.1),0,1); 
for s in(-1,1): p.rbox('wal',(s*(RW/2+.05),RL_/2-2,RH/2),(.1,RL_,RH),0,1); p.rbox('base',(s*(RW/2-.008),RL_/2-2,.06),(.016,RL_,.12),.004,2)
p.rbox('wal',(0,RL_-2+.05,RH/2),(RW,.1,RH),0,1)
nx=4; d=RW/nx
for j in range(int(RL_/d)):
    for i in range(nx):
        x=-RW/2+(i+.5)*d; y=-2+(j+.5)*d; lit=i in(1,2) and j%4==1; p.rbox('pan' if lit else 'tile',(x,y,RH+(.012 if lit else .010)),(d-.02,d-.02,.02),.003,1)
for i in range(nx+1): p.rbox('grid',(-RW/2+i*d,RL_/2-2,RH+.006),(.024,RL_,.012),0,1)
for j in range(int(RL_/d)+1): p.rbox('grid',(0,-2+j*d,RH+.0045),(RW,.024,.012),0,1)
for s in(-1,1):
    for y in(.6,3.6,6.6,9.6):
        y+=.0 if s>0 else 1.4; p.rbox('frm',(s*(RW/2-.012),y,1.06),(.05,1.06,2.16),.006,2); p.rbox('dr',(s*(RW/2-.034),y,1.03),(.03,.94,2.06),.004,2); p.lathe('alu',[(0,.055),(.024,.055),(.028,.045),(.012,.02),(.012,0)],20,Matrix.Translation((s*(RW/2-.05),y-.38,1.0))@Matrix.Rotation(-s*pi/2,4,'Y')); p.rbox('alu',(s*(RW/2-.052),y,1.62),(.004,.22,.07),.002,1)
p.rbox('frm',(0,RL_-2.03,1.06),(1.7,.05,2.2),.01,2); p.rbox('dr',(-.41,RL_-2.06,1.05),(.78,.04,2.06),.005,2); p.rbox('dr',(.41,RL_-2.06,1.05),(.78,.04,2.06),.005,2); p.rbox('binm',(0,RL_-2.1,2.38),(.42,.05,.17),.01,2); p.rbox('exitg',(0,RL_-2.128,2.38),(.34,.006,.10),.002,1)
# alarm on the right wall
p.rbox('alrm',(RW/2-.03,1.15,2.05),(.05,.13,.17),.012,3); p.rbox('strobe',(RW/2-.062,1.15,2.075),(.02,.07,.045),.008,3); ob(p.make('hall'))
sl=point((RW/2-.15,1.15,2.08),0.,(1,1,1),.03)
HP=[(x,y,RH) for y in(.45,2.4,4.35,6.3,8.25) for x in(-.31,.31)]; HP=[(0.,.75,RH),(0.,3.0,RH),(0.,5.25,RH),(0.,7.5,RH),(0.,9.6,RH)]
HS=[Head(False,q,lite=i>1) for i,q in enumerate(HP)]
for h in HS: h.e.scale=(1.7,)*3
for i,q in enumerate(HP): L=point((q[0],q[1],2.45),7.,(1,.96,.9),.25)
WS=[Streaks('watd',9000 if i==0 else (5000 if i<3 else 2600),(.0019+.0006*i)) for i in range(5)]; WQ=[np.random.default_rng(20+i).uniform(0,1,(w.n,4)) for i,w in enumerate(WS)]; SPH=Streaks('watd',2600,.0032); SQ=np.random.default_rng(77).uniform(0,1,(2600,5))
def spray(on,t,t0):
    for i in range(5):
        if i in on: umbrella(WS[i],WQ[i],t,t0,(HP[i][0],HP[i][1],RH-.095),3.6,.02,8.5,.017,.75); HS[i].intact(False); hide([HS[i].cap])
        else: WS[i].off(); HS[i].intact(True); hide([HS[i].cap],False)
    n=SPH.n; q=SQ; pick=np.array(sorted(on))[(q[:,4]*len(on)).astype(int)] if on else None
    if on and t-t0>.7: life=.28; age=((q[:,0]+t/life)%1)*life; cyc=np.floor(q[:,0]+t/life); r=1.25*np.sqrt((q[:,1]+cyc*.618)%1); a=2*pi*((q[:,2]+cyc*.377)%1); c=np.array(HP)[pick]; v=np.stack([np.cos(a*3)*.5,np.sin(a*3)*.5,.9+.8*q[:,3]],1); P=np.stack([c[:,0]+r*np.cos(a),c[:,1]+r*np.sin(a),0*a+.01],1)+v*age[:,None]+np.stack([0*a,0*a,-4.9*age**2],1); SPH.set(P,v,.006,(P[:,2]>0)&(np.abs(P[:,0])<1.24)); SPH.o.hide_render=False
    else: SPH.off()
# waste basket fire for one-sprinkler scene
p=P_(); p.lathe('binm',[(.0,.01),(.13,.01),(.17,.34),(.178,.345),(.178,.335),(.165,.33),(.125,.02),(0,.02)],40); BIN=ob(p.make('bin'),(0,.95,0)); r=random.Random(6); PAP=ob((lambda p:[p.cushion('paper',(r.uniform(-.09,.09),.95+r.uniform(-.09,.09),.30+r.uniform(0,.05)),(.10,.09,.08),.03,Euler((r.random()*3,r.random()*3,0)).to_matrix(),.01,6) for _ in range(9)] and p)(P_()).make('paper'))
flamemat('fbg',2.4,False); FL=[Flame('fbg',.26+.40*r.random(),.050+.028*r.random(),r.random()*6,None,1.25) for _ in range(9)]; FPOS=[(.105*math.cos(2.4*i)*(i/8)**.5,.95+.105*math.sin(2.4*i)*(i/8)**.5,.30) for i in range(9)]; FLt=point((0,.9,.75),0.,(1,.5,.16),.12)
def fire(t,k):
    hide([BIN,PAP],k is None); 
    for f,q in zip(FL,FPOS): f.o.location=q; hide([f.o],not k); k and f.set(t,k,(-q[0]*.5,-(q[1]-.95)*.5))
    FLt.data.energy=0 if not k else 26*k*(1+.15*math.sin(t*17)+.1*math.sin(t*29))
def strobe_(v): setem(MT['strobe'],v*14); sl.data.energy=v*60
def a3(t,x,u): fire(t,None); strobe_(0); spray({0,1,2,3,4},t,4.15); view(V3((-.55+.12*u,-1.75+.55*smooth(u),1.42-.10*u))+hand(t,2.),V3((.02,2.6,1.50)),23)
ANIM['a3']=a3
def a4(t,x,u):
    fire(t,None); strobe_(0); spray({0},t,4.15); 
    if t<7.35:   # the others switch off one by one, far to near
        on={0}|{i for i in range(1,5) if t<6.86+.11*(4-i)}; spray(on,t,4.15)
    view(V3((-.43+.10*u,-1.20-.25*smooth(u),1.32))+hand(t,2.),V3((.02,2.6,1.52)),23)
ANIM['a4']=a4
def d2(t,x,u): fire(t,None); spray(set(),t,0); ph=(t*2.4)%1; strobe_(math.exp(-ph*9)); view(V3((-.55+.10*u,-.62,1.78))+hand(t,1.2),V3((.66-.1*u,1.13,2.24)),34)
ANIM['d2']=d2
def e1(t,x,u): k=smooth((t-43.6)/.5)*(1-.86*smooth((t-46.2)/1.7)); fire(t,max(.12,k)); strobe_(0); spray({0} if t>45.25 else set(),t,45.25); view(V3((-.62+.22*u,-1.75+.25*smooth(u),1.55))+hand(t,2.),V3((.02,1.6,1.32)),22)
ANIM['e1']=e1
