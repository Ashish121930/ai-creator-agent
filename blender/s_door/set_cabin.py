"""the cabin, with a door beside one row"""
env('blouberg_sunrise_2_1k',.9,2.2); C=Cabin(0,6,(1,-1),hole=2); LG=lights(6,2.6,1.25); EY=3*PIT; HY=C.hy; print('HYPIT',HY,PIT,WP); hide([C.seat[1,2]]); EXPO=.5
P1=Pax('asm'); P2=Pax('ais'); P3=Pax('old'); P4=Pax('asf'); P5=Pax('teen'); P6=Pax('aff'); ALL=[P1,P2,P3,P4,P5,P6]
for d in C.door.values(): pass
CL_=[]
def seatx(i): return (.53,1.01,1.49)[i]
def frz(P,places):
    for me,o in P.frozen():
        for dx,dy in places: q=ob(me); q.matrix_world=Matrix.Translation((dx,dy,0))@o.matrix_world; CL_.append(q)
# door panel that sits in the hole
hide(C.plug); DR,HA=door_in(); DR.rotation_euler=(0,0,-pi/2); DR.scale=(1.08,)*3; p=P_(); frame_in(p); FRM=ob(p.make('frame'),(1.70,HY+.25,.12),(0,0,-pi/2),sc=(1.08,)*3); p=P_()
for a,b in((-2.2,-.62),(.62,2.2)): p.rbox('wall',(1.70+.05,HY+.25+(a+b)/2,1.05),(.04,b-a,2.1),.01,1)
FIX=ob(p.make('fill')) if False else None
SUNA=area((3.4,HY+.25,1.6),(0,HY,1.0),1.4,0.,(1,.95,.86)); BK=ob(P_().rbox('skyw',(6,HY,1.2),(.1,14,8),0,1).make('b')) if em('skyw',(.62,.78,1.),2.4) else None; BK.visible_diffuse=False
SEATS=[(P1,3,2),(P2,1,1),(P3,4,1),(P4,3,0),(P5,5,2),(P6,4,2)]
for n,(P,rw,i) in enumerate(SEATS): P.sit(1.+n,(-seatx(i),rw*PIT,0),lk=(.2*math.sin(n),-.05),seed=n); bpy.context.view_layer.update(); frz(P,[(0,0),(0,2*PIT)] if rw+2<=6 else [(0,0)])
for n,(P,rw,i) in enumerate([(P5,5,1),(P3,5,2),(P6,4,0),(P2,6,1)]): P.sit(3.+n,(seatx(i),rw*PIT,0),lk=(.2*math.sin(n),-.05),seed=n); bpy.context.view_layer.update(); frz(P,[(0,0)])
PAP=[ob(P_().add([(.07*a,.10*b,.012*math.sin(3*a+2*b)) for b in np.linspace(-1,1,7) for a in np.linspace(-1,1,6)],[(j*6+i,j*6+i+1,j*6+i+7,j*6+i+6) for j in range(6) for i in range(5)],'paper').make('pp')) for _ in range(26)]; pq=np.random.default_rng(5).uniform(0,1,(26,6)); em('windl',(.9,.95,1.),.9); ST=Streaks('windl',90,.0022); wq=np.random.default_rng(7).uniform(0,1,(90,4))
MSK=None
def wind(t,k):
    if k<=0: hide(PAP); ST.off(); return
    for i,o in enumerate(PAP): q=pq[i]; f=(q[0]+t*(.55+.35*q[1]))%1; hide([o],False); f=.0+f*.999; o.location=(1.55-3.0*f+.25*math.sin(t*5+i),EY-.35+3.0*q[2]+.5*math.sin(t*3+i*2),.75+1.15*q[3]+.22*math.sin(t*7+i)); o.rotation_euler=(t*9*q[4]+i,t*7*q[5],t*5+i)
    q=wq; f=(q[:,0]+t*1.6)%1; P=np.stack([1.6-3.1*f,HY-1.4+3.2*q[:,1]+.25*np.sin(f*6+q[:,3]*9),.6+1.4*q[:,2]],1); ST.set(P,np.stack([-6+0*f,1.6*np.cos(f*6+q[:,3]*9),0*f],1),.05)
def dset(op): 
    DR.location=(1.70+1.2*op,HY+.25-.9*op,.12); hide([DR],op>.97)
    SUNA.data.energy=60*op; BK.hide_render=False
def row(t,k=0.,grab=0.,scared=0.):
    """the man at the door (window seat) and his neighbour"""
    X=seatx(2); g=np.array(HA.matrix_world.translation) if True else 0; h=V3((1.70-.17,HY+.25,.12+.98*1.08)); R_=np.array(h)+[-.05,.02,-.02]; lap=np.array([X-.10,EY-.32,.72]); P1.sit(t,(X-.02,EY,0),L=lap*(1-grab)+R_*grab+[0,-.0,0],R=None if grab<.5 else np.array(h)+[-.05,-.14,-.02],lk=(.55*grab,-.05),lean=-.16+.14*grab,seed=1,mor={'worry':.5,'open':.5*scared,'squint':.7*k},yaw=.30*grab); sh=.10*math.sin(t*11)*k
    P2.sit(t,(seatx(1),EY,0),lk=(.45*scared+.05*sh,-.05),lean=-.16-.05*scared,seed=2,mor={'worry':1.*scared,'open':.7*scared,'squint':.7*k},shake=k); P4.sit(t+3,(seatx(0),EY,0),lk=(.40*scared,-.05),seed=3,mor={'worry':1.*scared,'open':.5*scared,'squint':.7*k},shake=k)
def e4(t,x,u): dset(0); wind(t,0); row(t,0,smooth((t-40.35)/.8),.0); q=smooth(u); view(V3((.26+.06*q,EY-1.34+.10*q,1.52))+hand(t,1.5),V3((1.26,EY-.02,.98)),25)
ANIM['e4']=e4
def e6(t,x,u): o=min(1,max(0,(t-44.28)/.16)); dset(o**2); wind(t,o); row(t,o,1-.9*smooth((t-44.4)/.25),smooth((t-44.35)/.3)); j=.012*math.sin(t*57)*o; view(V3((.22,EY-1.34,1.52+j))+hand(t,1.5+4*o),V3((1.26,EY-.02,1.0)),24.5)
ANIM['e6']=e6
def e7(t,x,u): dset(1.); wind(t,1.); row(t,1.,.0,1.); q=smooth(u); j=.010*math.sin(t*53); view(V3((-.10,EY-2.7+.25*q,1.66+j))+hand(t,5),V3((.62,EY+.4,1.05)),23)
ANIM['e7']=e7
def f1(t,x,u): dset(1.); wind(t,.0); row(t,.0,.0,.25); q=smooth(u); view(V3((.16,EY-1.36+.1*q,1.50))+hand(t,2),V3((1.05,EY,1.0)),24)
ANIM['f1']=f1
