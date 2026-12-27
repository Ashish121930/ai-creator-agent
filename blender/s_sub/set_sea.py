"""the wreck on the bottom, and the long way up"""
TOP=(.010,.125,.235); env('studio_small_03_1k',.10,1.0,TOP,(.001,.010,.030)); EXPO=.6; FC=(.004,.045,.095); SUN=bpy.data.lights.new('sun','SUN'); SUN.energy=2.6; SUN.color=(.32,.68,1.); SUN.angle=.4; so=ob(SUN); so.rotation_euler=(.35,.25,0)
sm('sskn',(.030,.034,.040),.55,grime=.3,gs=.12,coat=.15); sm('sred',(.16,.022,.016),.6,grime=.3,gs=.2); sm('sand',(.20,.18,.14),1.,grime=.4,gs=.05); sm('rock',(.10,.10,.10),1.); em('slit',(1,.75,.38),7.); sm('swht',(.55,.56,.56),.5)
import cv2; _r=np.random.default_rng(8); NG=120; GS=260.; hz=np.zeros((NG,NG),np.float32)
for k,w in((6,3.),(14,1.4),(40,.35)): hz+=w*cv2.resize(_r.uniform(-1,1,(k,k)).astype(np.float32),(NG,NG),interpolation=cv2.INTER_CUBIC)
ax=np.linspace(-GS,GS,NG); XX,YY=np.meshgrid(ax,ax); p=P_(); p.add([(float(a),float(b),float(c)) for a,b,c in zip(XX.ravel(),YY.ravel(),hz.ravel())],[(j*NG+i,j*NG+i+1,(j+1)*NG+i+1,(j+1)*NG+i) for j in range(NG-1) for i in range(NG-1)],'sand')
for i in range(90): x,y=_r.uniform(-90,90,2); w=_r.uniform(.6,3.4); p.cushion('rock',(x,y,w*.1),(w*1.3,w,w*.8),w*.3,None,0,4)
ob(p.make('bed')); SB=empty((0,0,3.4),(.05,.10,0)); p=P_(); u=np.linspace(0,1,70); R=4.6*np.where(u<.22,np.sqrt(np.clip(1-((.22-u)/.22)**2,0,1)),np.where(u>.68,np.clip(1-((u-.68)/.32)**1.9,0,1)*.98+.02,1.)); p.lathe('sskn',[(float(r),float(-36+72*q)) for q,r in zip(u,R)],64,Matrix.Rotation(-pi/2,4,'X'))
V=[];F=[]; n=22
for i,(z,sc) in enumerate(((3.6,1.05),(4.6,1.),(9.4,.94),(9.7,.86))): V+=[(1.05*sc*math.sin(a)*(1. if math.cos(a)<0 else .9),-13+5.2*sc*-math.cos(a)*(1 if math.cos(a)>0 else 1.35),z) for a in np.linspace(0,2*pi,n,endpoint=False)]
F=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(3) for k in range(n)]+[tuple(3*n+k for k in range(n))]; p.add(V,F,'sskn')
for s in(-1,1):
    p.rbox('sskn',(s*2.6,-13.,7.6),(4.4,1.9,.24),.08,2); W=[(s*.3,30,0),(s*.3,33.6,0),(s*4.7,33.4,0),(s*4.7,31.6,0)]; q=[(x,y,z+d) for d in(-.14,.14) for x,y,z in W]; f=[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]; p.add(q,f,'sskn',False); p.add([(z,y,x) for x,y,z in q],f,'sskn',False)
for z,h in((9.6,3.2),(9.6,2.3)): p.tube('spst',[(.2 if h>3 else -.3,-12.6,z),(.2 if h>3 else -.3,-12.6,z+h)],.11,12)
p.lathe('swht',[(.62,4.60),(.70,4.62),(.70,4.60)],32,Matrix.Translation((0,3,0))); p.lathe('sskn',[(0,4.70),(.56,4.68),(.60,4.58)],32,Matrix.Translation((0,3,0))); [p.cushion('slit',(s*1.03,-13.6,8.5),(.06,.42,.30),.03,None,0,4) for s in(-1,1)]; [p.rbox('swht',(s*4.62*math.cos(.5),-20+.0*i,4.62*math.sin(.5)),(.05,3.2,.10),.01,1) for s in(-1,1) for i in(0,)]
for i in range(7):
    a=2*pi*i/7; T=Matrix.Translation((0,36.0,0))@Matrix.Rotation(a,4,'Y'); q=[T@V3(v) for v in((.25,-.35,-.12),(.25,.35,.12),(2.2,.55,.42),(2.35,-.10,.18),(1.3,-.62,-.05))]; p.add([tuple(v) for v in q]+[tuple(v+V3((0,.08,0))) for v in q],[(0,1,2,3,4),(9,8,7,6,5)]+[(k,5+k,5+(k+1)%5,(k+1)%5) for k in range(5)],'swht',False)
ob(p.make('sub'),par=SB); L1=point((0,0,0),0,(1,.72,.38),.5); fogify(['sskn','sred','sand','rock','swht'],14,120,FC,.97)
SN=Dots('snow',.018,900,2) if em('snow',(.35,.62,.80),.9) else None; nq=np.random.default_rng(9).uniform(-1,1,(900,4)); M=Pax('dad'); SU=Suit(M); BB=Dots('bub',.030,420,2); bq=np.random.default_rng(5).uniform(0,1,(420,5)); GL=Puffs(26,(.55,.88,1.),1.6); gq=np.random.default_rng(4).uniform(-1,1,(26,3)); KL=area((0,0,0),(0,0,1),1.6,0,(1,.95,.9)); FL=area((0,0,0),(0,0,1),1.6,0,(.4,.75,1.))
SURF=Puffs(60,(.40,.80,1.),1.5); sq=np.random.default_rng(6).uniform(-1,1,(60,3))
def snow(c,t,R=16.):
    P=np.array(c)+np.stack([((nq[:,k]+.012*t*(k==2)*-1+1)%2-1)*R for k in range(3)],1); d=np.linalg.norm(P-np.array(cam.location),axis=1); P[d<R*.30]=(0,0,-99); SN.set(P)
def lit(P,kl=60,fl=40): P=V3(P); hide([KL,FL],False); KL.location=P+V3((1.6,-2.4,2.6)); KL.rotation_mode='QUATERNION'; KL.rotation_quaternion=(P+V3((0,0,1))-KL.location).to_track_quat('-Z','Y'); KL.data.energy=kl; FL.location=P+V3((-2.2,-1.6,.6)); FL.rotation_mode='QUATERNION'; FL.rotation_quaternion=(P+V3((0,0,1))-FL.location).to_track_quat('-Z','Y'); FL.data.energy=fl
def bubs(t,P,k=1.,down=7.):
    q=bq; f=(q[:,0]+t*(.55+.3*q[:,4]))%1; X=np.array(P)+np.stack([(.10+.55*f)*(q[:,1]-.5)*1.6+.10*np.sin(t*5+q[:,3]*9),(.10+.55*f)*(q[:,2]-.5)*1.6,.9-down*f],1); X[int(420*k):]=(0,0,-99); BB.set(X)
def off(): SURF.off(); GL.off(); BB.set(np.full((420,3),-99.)); hide([KL,FL]); SU.show(False); hide(M.a.objs)
def a1(t,x,u): off(); L1.data.energy=900; L1.location=(3.4,-17,9.5); q=smooth(u); view(V3((30-6*q,-44+7*q,9-1.*q))+hand(t,10),V3((1,-5,5.4)),30); snow((22,-32,8),t); pass
ANIM['a1']=a1
def a2(t,x,u): off(); L1.data.energy=900; L1.location=(3.4,-17,9.5); q=smooth(u); view(V3((26,-44,12+20*q))+hand(t,10),V3((1,-4,7+14*q)),25); snow((20,-32,14+10*q),t)
ANIM['a2']=a2
def man(t,P,arms,lk=(0,-.35),mor={},kick=1.): hide(M.a.objs,False); SU.show(True); rise(M,t,P,0.,arms,lk=lk,mor=mor,kick=kick); SU.set(1.06)
def b9(t,x,u): off(); P=(0,3,9.5+9.5*x+2.*x*x); L1.data.energy=300; L1.location=(0,3,10.5); man(t,P,1.); lit(P); bubs(t,P,1.); q=smooth(u); view(V3((2.6,-6.6,12.0+9.8*x))+hand(t,8),V3((0,2.6,10.4+9.9*x)),27); snow((0,-1,12+9*x),t,9)
ANIM['b9']=b9
def c1(t,x,u): off(); P=(0,0,60+3.0*x); L1.data.energy=0; man(t,P,.0,lk=(0,-.05),mor={'worry':.7,'squint':.3},kick=.6); lit(P,46,34); q=smooth(u); bubs(t,P,.35); view(V3((.45-.35*q,-3.0+.65*q,61.62+3.0*x))+hand(t,3),V3((0,0,61.40+3.0*x)),35); snow((0,1,61+3*x),t*1.+x*0,7)
ANIM['c1']=c1
def d1(t,x,u): off(); P=(0,0,130+5.*x); L1.data.energy=0; man(t,P,1.,lk=(0,-.5)); lit(P,40,40); bubs(t,P,1.,5.); q=smooth(u); view(V3((1.2-.4*q,-3.3+.5*q,127.4+5.*x))+hand(t,6),V3((0,.35,132.1+5.*x)),25); snow((0,1,132+5*x),t,8); SURF.set(sq*np.array([26,26,3])+np.array([0,14,196-8*x]),16+7*np.abs(sq[:,0]),.10+.10*smooth(u),t*.4)
ANIM['d1']=d1
