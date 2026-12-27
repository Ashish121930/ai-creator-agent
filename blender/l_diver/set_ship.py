ST=SET=='storm'
env('spruit_sunrise_1k',.9 if not ST else .30,2.4,(.055,.20,.58) if not ST else (.030,.040,.055),(.78,.85,.90) if not ST else (.12,.145,.165)); EXPO=-.3 if not ST else .35; SUN=bpy.data.lights.new('sun','SUN'); SUN.energy=3.2 if not ST else .55; SUN.color=(1,.92,.80) if not ST else(.6,.75,1.); SUN.angle=.015 if not ST else .6; so=ob(SUN); so.rotation_euler=(.85,.15,.5); FC=(.68,.78,.86) if not ST else (.105,.128,.148); os.environ['TMB']='24'
sm('oce',(.008,.075,.125) if not ST else(.012,.036,.048),.12 if not ST else .2,coat=.5); exec(open(DIR9+'/shipmdl.py').read()); gx=np.concatenate([-np.geomspace(5000,130,70),L_(-128,128,190),np.geomspace(130,5000,70)]); N1=len(gx); X,Y=np.meshgrid(gx,gx); me=bpy.data.meshes.new('sea'); me.from_pydata([(float(a),float(b),0.) for a,b in zip(X.ravel(),Y.ravel())],[],[(j*N1+i,j*N1+i+1,(j+1)*N1+i+1,(j+1)*N1+i) for j in range(N1-1) for i in range(N1-1)]); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(MT['oce']); SEA=ob(me); fogify(['oce'],150 if ST else 300,1500 if ST else 3400,FC,.97)
A0=5.2 if ST else 1.; WVS=[(.42*A0,.060,.3,.75),(.30*A0,.105,1.0,1.0),(.16*A0**.8,.21,-.6,1.4),(.10*A0**.6,.42,2.2,2.0),(.06*A0**.4,.85,.9,2.8),(.035*A0**.3,1.5,1.7,3.6)]
def hgt(x,y,t):
    z=0*x; d=np.hypot(x,y)
    for a,k,th,w in WVS: ph=k*(x*math.cos(th)+y*math.sin(th))+w*t; s=np.sin(ph); z=z+a*((1-np.abs(s))*1.6-.8 if ST and k<.3 else s)*np.exp(-(d*k/260)**2)
    return z
def sea(t): SEA.data.vertices.foreach_set('co',np.stack([X.ravel(),Y.ravel(),hgt(X,Y,t).ravel()],1).astype(np.float32).ravel()); SEA.data.update()
SHP=ship_(); GU=[ob(P_().add([(-.9,.0,.12),(-.45,-.08,.22),(0,-.12,0),(.45,-.08,.22),(.9,0,.12),(0,.22,0)],[(0,1,5),(1,2,5),(2,3,5),(3,4,5)],'swh',False).make('g')) for _ in range(6)] if not ST else []
RN9=Streaks('rain',1100,.022) if ST and em('rain',(.55,.68,.78),.5) else None; rq=np.random.default_rng(3).uniform(-1,1,(1100,4)); FO=Puffs(90,(.80,.86,.90),.5); fq=np.random.default_rng(5).uniform(-1,1,(90,4)); em('wlit',(1,.80,.45),9.); W9=[ob(P_().rbox('wlit',(x,-w/2-.05,z),(.85,.03,.85),0,1).make('wl'),par=SHP) for z,xs,w in((10.2,(16.9,21.7,28.9,33.7),17.05),(13.8,(18.9,26.1,30.9),16.05),(17.1,(24.3,31.5),15.05))for x in xs] if ST else []; JT=Puffs(60,(.75,.90,.95),.6); LG_=bpy.data.lights.new('lt','SUN'); LG_.energy=0; LG_.color=(.7,.82,1.); lgo=ob(LG_); lgo.rotation_euler=(.6,.5,0)
def place(t,x=0.,y=0.,yaw=0.,amp=None):
    a=(1. if not ST else 1.) if amp is None else amp; z=float(np.mean([hgt(np.array(q),np.array(0.),t) for q in(-34,-12,12,34)]))*.75; pi_=(float(hgt(np.array(34.),np.array(0.),t))-float(hgt(np.array(-34.),np.array(0.),t)))/68*.85; ro=(float(hgt(np.array(0.),np.array(9.),t))-float(hgt(np.array(0.),np.array(-9.),t)))/18*.75; SHP.location=(x,y,z-.5); SHP.rotation_euler=(ro,-pi_,yaw)
def wake(t,k,x=0.,y=0.):
    if k<=0: FO.off(); return
    f=((fq[:,0]+1)/2+t*.35)%1; s=np.where(fq[:,3]>0,1,-1); P=np.stack([x+fq[:,1]*48,y+s*(10.5+3*f),.6+2.2*np.sin(f*pi)+0*f],1); P[:,2]+=hgt(P[:,0]-x,P[:,1]-y,t)*.8; FO.set(P,1.6+2.6*f,.34*k*np.sin(f*pi),t)
def rain(t,c,v=(-26,8,-46)):
    if RN9 is None: return
    R=26.; L=np.array(v,float); P=np.array(c)+np.stack([((rq[:,k]+L[k]*t/R/2+1)%2-1)*R for k in range(3)],1); RN9.set(P,np.tile(L,(1100,1)),.032)
def cu(a,b,lens,t,amp=40.): view(V3(a)+hand(t,amp),V3(b),lens)
def gulls(t):
    for i,o in enumerate(GU): a=t*.32+i*1.05; o.location=(30*math.cos(a)+6*i-10,-22+16*math.sin(a),26+3*math.sin(a*2+i)); o.rotation_euler=(.25*math.sin(t*5+i),0,a+pi); o.scale=(1.3,)*3
def a3(t,x,u): sea(t); place(t); wake(t,.7); gulls(t); q=smooth(u); cu((-52+22*q,-118+8*q,15+3*q),(3,0,10),31,t)
ANIM['a3']=a3
def d1(t,x,u): sea(t); place(t); wake(t,.7); gulls(t); q=smooth(u); cu((-58+10*q,-70+22*q,52-13*q),(-12-3*q,-1,9),30,t)
ANIM['d1']=d1
def k1(t,x,u): sea(t); place(t,0,0,.25); wake(t,.7); gulls(t); q=smooth(u); cu((95-20*q,-90,26-4*q),(8,0,11),31,t)
ANIM['k1']=k1
def k7(t,x,u): sea(t); place(t,0,0,-.2); wake(t,.7); gulls(t); q=smooth(u); cu((-100+16*q,-60,12+2*q),(-6,0,12),30,t)
ANIM['k7']=k7
def m1(t,x,u): sea(t); place(t,4*u,0,0); wake(t,.8); gulls(t); q=smooth(u); cu((70+30*q,-125-20*q,30+16*q),(2,0,10),32,t)
ANIM['m1']=m1
def stm(t,x,y,yaw,k=1.): sea(t); place(t,x,y,yaw); wake(t,1.,x,y); f=t%2.9; LG_.energy=5*math.exp(-f*16)+(3.5*math.exp(-(f-.16)*18) if f>.16 else 0)
def g2(t,x,u): stm(t,0,0,.12); q=smooth(u); c=(-70+12*q,-105,17); cu(c,(4,0,10),32,t,120); rain(t,(-55,-88,15))
ANIM['g2']=g2
def thr(t,k):
    if k<=0: JT.off(); return
    f=((np.arange(60)*.618)+t*.9)%1; i=np.arange(60)%3; xs=np.array([-40.,-34.,38.])[i]; P=np.stack([xs+fq[:60,1]*1.5*(1+f*2),-9-16*f,-2.5+3.*f+fq[:60,2]*1.2],1); JT.set(P,1.4+3*f,.55*k*(1-f),t)
def g3(t,x,u): stm(t,0,0,0); thr(t,1.); q=smooth(u); cu((-22+18*q,-74,30-6*q),(0,0,6),30,t,90); rain(t,(-16,-58,24))
ANIM['g3']=g3
def g5(t,x,u): JT.off(); stm(t,2.8*x*0+4.*x,2.5*x,.10*x*.6); q=smooth(u); cu((-86,-92,24+3*q),(4.*x-4,0,9),31,t,120); rain(t,(-68,-74,20))
ANIM['g5']=g5
