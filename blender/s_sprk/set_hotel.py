"""hotel room corner: a shirt on a hanger, hung on the sprinkler"""
env('st_fagans_interior_1k',.55,1.2)
for k,v in dict(wal=((.58,.50,.40),.75),ceil2=((.74,.72,.68),.85),head_=((.07,.10,.13),.7),shee=((.80,.79,.76),.85),lampw=((.85,.78,.62),.8),wdk=((.20,.11,.055),.4),carp2=((.20,.13,.09),.97),hng=((.28,.15,.07),.35),pil2=((.10,.24,.28),.85)).items(): sm(k,v[0],v[1],nor='weave_n' if k in('head_','shee','pil2') else ('carpet_n' if k=='carp2' else 'plastic_n'),ns=8,nst=.4)
sm('shirt',(.62,.74,.88),.85,nor='weave_n',ns=26,nst=.5,sheen=.3); em('shade',(1,.72,.40),1.7)
RH=2.55; p=P_(); p.rbox('carp2',(0,1,-.05),(5,6,.1),0,1); p.rbox('ceil2',(0,1,RH+.05),(5,6,.1),0,1); p.rbox('wal',(0,3.05,1.3),(5,.1,2.7),0,1); p.rbox('wal',(-2.3,1,1.3),(.1,6,2.7),0,1); p.rbox('base',(0,2.99,.06),(5,.02,.12),.004,2) if 'base' in MT else None
p.cushion('head_',(.3,2.94,.80),(2.0,.12,1.0),.05,None,.01,14); p.cushion('shee',(.3,1.95,.42),(1.9,2.0,.34),.09,None,.03,18); p.rbox('wdk',(.3,1.95,.16),(1.86,1.96,.24),.02,2); p.cushion('pil2',(.3,1.35,.605),(1.96,.62,.05),.02,None,.01,12)
for x in(-.16,.76): p.cushion('shee',(x,2.62,.70),(.74,.42,.17),.075,Matrix.Rotation(-.35,3,'X'),.05,14)
p.rbox('wdk',(-1.12,2.70,.30),(.52,.45,.58),.02,3); p.lathe('brass',[(.09,.60),(.09,.62),(.015,.64),(.015,.86),(0,.86)],32,Matrix.Translation((-1.12,2.70,0))); p.lathe('shade',[(.19,.84),(.13,1.12)],40,Matrix.Translation((-1.12,2.70,0)))
p.rbox('frm2',(.3,2.99,1.82),(1.15,.03,.72),.012,2) if 'frm2' in MT else p.rbox('wdk',(.3,2.99,1.82),(1.15,.03,.72),.012,2); p.rbox('paper',(.3,2.972,1.82),(1.03,.01,.60),.002,1); p.rbox('pil2',(.12,2.966,1.76),(.40,.006,.36),.002,1); p.rbox('brass',(.55,2.965,1.93),(.22,.006,.22),.002,1); ob(p.make('room'))
point((-1.12,2.6,1.05),18,(1,.70,.40),.12); area((1.6,-1.4,2.2),(0,1,1.4),1.6,60,(1,.93,.85)); area((-1.8,-.6,1.7),(0,.6,1.9),1.,16,(.65,.8,1.))
HX=V3((0,.55,RH)); K_=1.8; HQ=Head(False,tuple(HX)); HQ.e.scale=(K_,)*3
# hanger pivots on the sprinkler frame
PV=HX+V3((0,0,-.0520*K_)); HG=empty(tuple(PV)); p=P_(); a=np.linspace(-2.6,1.45,30); R_=.026; p.tube('steel',[(R_*math.cos(q),0,-.004+R_*math.sin(q)-R_*.0) for q in a]+[(0,0,-R_-.030),(0,0,-R_-.062)],.0022,10)
sh,_=resample([(-.205,0,-.150),(-.12,0,-.112),(-.03,0,-.088),(0,0,-.084),(.03,0,-.088),(.12,0,-.112),(.205,0,-.150)],[1]*7,40); p.tube('hng',sh,[.009+.004*math.sin(pi*i/39) for i in range(40)],14); ob(p.make('hanger'),par=HG)
def shirt_mesh():
    """a shirt hanging from a hanger: front and back sheets with sleeves and folds"""
    nu,nv=60,64; V=[];F=[];
    top=lambda x:-.080-.36*abs(x)**1.35-.012
    for sd in(1,-1):
        o=len(V)
        for j in range(nv+1):
            v=j/nv
            for i in range(nu+1):
                u=2*i/nu-1; w=.215+.020*v; x=u*w; zt=top(min(abs(x),.215))-(.030*math.exp(-(x/.055)**2) if sd>0 else .004*math.exp(-(x/.055)**2)); z=zt+(-.80-zt)*v; f=.013*v**.8*math.sin(u*7.5+1.3*sd+2.2*v)+.006*v*math.sin(u*17+.7+3*v)+.006*math.sin(5*v+u*4); th=(.016+.030*math.sqrt(max(0,1-u*u))*min(1,.35+v)); V.append((x,-sd*th+f,z))
        F+=[(o+j*(nu+1)+i,o+j*(nu+1)+i+1,o+(j+1)*(nu+1)+i+1,o+(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]
    p=P_().add(V,F,'shirt')
    for s in(-1,1):   # sleeves hang straight down
        c,_=resample([(s*.168,0,-.172),(s*.236,.0,-.235),(s*.268,-.006,-.40),(s*.262,-.012,-.62)],[1]*4,40); V=[];F=[]; m=28
        for i,q in enumerate(c):
            r=.060-.024*(i/39)
            for k in range(m): a=2*pi*k/m; f=1+.10*math.sin(3*a+i*.35)*min(1,i/8)+.05*math.sin(7*a-i*.2); V.append((q[0]+r*.72*f*math.cos(a),q[1]+r*.62*f*math.sin(a),q[2]+.030*max(0,s*math.cos(a)*-1)*math.exp(-i/6)))
        F=[(i*m+k,i*m+(k+1)%m,(i+1)*m+(k+1)%m,(i+1)*m+k) for i in range(39) for k in range(m)]; p.add(V,F,'shirt')
    cz=[(.062*math.cos(a),-.036*math.sin(a)-.002,-.088-.022*max(0,math.sin(a))) for a in np.linspace(0,2*pi,41)]; V=[];F=[]    # collar
    for i,q in enumerate(cz): V+=[q,(q[0]*.93,q[1]*.9,q[2]+.030),(q[0]*1.12,q[1]*1.25-.002,q[2]-.010-.022*max(0,math.sin(i/40*2*pi)))]
    F=[(3*i,3*i+3,3*i+4,3*i+1) for i in range(40)]+[(3*i+1,3*i+4,3*i+5,3*i+2) for i in range(40)]; p.add(V,F,'shirt')
    for k in range(7): p.lathe('shee',[(0,.0022),(.0055,.0018),(.006,0)],14,Matrix.Translation((.0,-.052,-.17-.09*k))@Matrix.Rotation(pi/2,4,'X'))
    return p.make('shirt',False)
SM=shirt_mesh(); SHO=ob(SM,par=HG); so=SHO.modifiers.new('s','SOLIDIFY'); so.thickness=.0022; V0=np.array([v.co for v in SM.vertices])
def cloth(a,t):
    """folds lag behind the swing"""
    P=V0.copy(); d=np.clip((-P[:,2]-.1)/.7,0,1); P[:,0]+=-.16*a*d**1.7; P[:,1]+=.006*np.sin(t*2.1+P[:,0]*9+P[:,2]*7)*d; SM.vertices.foreach_set('co',P.astype(np.float32).ravel()); SM.update()
WR=Streaks('watd',11000,.0019); wq=np.random.default_rng(8).uniform(0,1,(11000,4))
def swing(t,t0,A0): x=max(0,t-t0); return A0*math.exp(-.75*x)*math.cos(5.0*x)
BK=52.55
def e2(t,x,u): a=swing(t,48.55,.34)+.012*math.sin(t*1.7); HG.rotation_euler=(0,a,0); hide([HG],False); cloth(swing(t-.10,48.55,.34)*2.2,t); HQ.intact(True); HQ.bubble(1); WR.off(); k=smooth(u); view(V3((-.42+.30*k,-1.75+.42*k,1.62+.14*k))+hand(t,2.),V3((0,.6,2.02+.12*k)),29,5.6)
ANIM['e2']=e2
def e3(t,x,u):
    x_=t-BK; a=.25*math.sin(max(0,t-51.75)*6.4)*min(1,max(0,(t-51.75)*3)) if x_<0 else .25*math.sin(.8*6.4)*math.cos(5*x_)*math.exp(-.9*x_); HG.rotation_euler=(0,a,0); HG.location=PV+V3((.18*max(0,x_-.10),-.05*max(0,x_-.10),-4.4*max(0,x_-.10)**2)); cloth(a*1.6,t); hide([HG],x_>.75)
    if x_<0: HQ.intact(True); HQ.bubble(1); WR.off(); HQ.shatter(-1); k=smooth(x/.7); view(V3((-.10,-1.33+.75*k,1.76+.30*k))+hand(t,1.6),V3((0,.58,2.14+.22*k)),29+9*k,5.6)
    else: HQ.intact(False); hide([HQ.cap]); HQ.shatter(x_*.9); umbrella(WR,wq,t,BK+.10,tuple(HX+V3((0,0,-.100))),3.4,.55,8.,.016,.7); k=smooth((x_-.05)/1.3); view(V3((-.10-.25*k,-.58-1.25*k,2.06-.45*k))+hand(t,1.8),V3((0,.6,2.36-.55*k)),38-12*k,None)
ANIM['e3']=e3
