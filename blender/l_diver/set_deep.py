"""the bottom of the North Sea, 300 feet down"""
D8=SET=='sink'; BR8=SET=='reef'
if BR8: env('studio_small_03_1k',.35,1.0,(.10,.52,.66),(.015,.16,.27)); EXPO=-.45; FC=(.05,.33,.44)
else: env('studio_small_03_1k',.05,1.0,(.006,.045,.085) if not D8 else (.010,.085,.150),(.0015,.012,.026)); EXPO=.35; FC=(.0035,.026,.050) if not D8 else (.006,.05,.09)
SUN=bpy.data.lights.new('sun','SUN'); SUN.energy=3.2 if BR8 else(.9 if D8 else .35); SUN.color=(.85,.97,1.) if BR8 else(.30,.62,1.); SUN.angle=.3; so=ob(SUN); so.rotation_euler=(.35,.25,0)
sm('sand',(.62,.55,.42) if BR8 else(.19,.17,.14),1.,grime=.35,gs=.15); sm('rock',(.30,.22,.20) if BR8 else(.10,.10,.10),1.,grime=.4,gs=.6); sm('stel',(.62,.42,.04),.55,grime=.45,gs=.9); sm('pipg',(.16,.18,.18),.6,grime=.45,gs=.7); sm('flng',(.40,.42,.42),.4,.6,grime=.3,gs=1.); sm('belw',(.72,.73,.70),.4,coat=.2,grime=.15,gs=1.); sm('belo',(.75,.20,.02),.45,grime=.2,gs=1.); em('blmp',(1,.93,.78),26.); em('dim',(1,.8,.5),2.); sm('rovy',(.92,.55,.02),.35,coat=.4); sm('rovb',(.05,.055,.06),.5); sm('cor1',(.85,.24,.20),.8); sm('cor2',(.80,.48,.10),.8); sm('fish',(.95,.70,.05),.35,coat=.3)
import cv2; _r=np.random.default_rng(8); NG=110; GS=70.; hz=np.zeros((NG,NG),np.float32)
for k,w in((6,.55),(16,.22),(45,.07)): hz+=w*cv2.resize(_r.uniform(-1,1,(k,k)).astype(np.float32),(NG,NG),interpolation=cv2.INTER_CUBIC)
ax=L_(-GS,GS,NG); XX,YY=np.meshgrid(ax,ax); hz*=np.clip(np.hypot(XX,YY)/12-.35,0,1) if not BR8 else 1; p=P_(); p.add([(float(a),float(b),float(c)) for a,b,c in zip(XX.ravel(),YY.ravel(),hz.ravel())],[(j*NG+i,j*NG+i+1,(j+1)*NG+i+1,(j+1)*NG+i) for j in range(NG-1) for i in range(NG-1)],'sand')
for i in range(70): x,y=_r.uniform(-40,40,2); w=_r.uniform(.2,.9); np.hypot(x,y)>7 and p.cushion('rock',(x,y,w*.1),(w*1.3,w,w*.7),w*.3,None,0,4)
if BR8:
    for i in range(46): x,y=_r.uniform(-9,9),_r.uniform(1.5,14); h=_r.uniform(.3,1.1); k=i%3; [p.tube(('cor1','cor2','rock')[k],[(x,y,0),(x+.2*math.cos(a),y+.2*math.sin(a),h*.6),(x+.42*math.cos(a),y+.42*math.sin(a),h)],[.07,.05,.03],8) for a in L_(0,2*pi,6)[:5]]
ob(p.make('bed')); TPL=(0,2.2)  # the frame
if not BR8:
    p=P_(); X0,X1,Y0,Y1,ZT=-2.6,2.6,.9,4.3,2.15
    for x in(X0,0,X1):
        for y in(Y0,Y1): p.tube('stel',[(x,y,-.1),(x,y,ZT)],.11,16); p.lathe('pipg',[(0,0),(.42,0),(.42,.10),(0,.12)],20,Matrix.Translation((x,y,0)))
        p.tube('stel',[(x,Y0,ZT),(x,Y1,ZT)],.09,14)
    for y in(Y0,Y1): [p.tube('stel',[(X0,y,z),(X1,y,z)],.09,14) for z in(ZT,.55)]; p.tube('stel',[(X0,y,.55),(0,y,ZT)],.06,12); p.tube('stel',[(X1,y,.55),(0,y,ZT)],.06,12)
    for i in range(27): p.rbox('pipg',(X0+.2*i,(Y0+Y1)/2,ZT+.10),(.03,Y1-Y0,.05),0,1)
    for i in range(9): p.rbox('pipg',(0,Y0+.42*i,ZT+.10),(X1-X0,.03,.05),0,1)
    p.tube('pipg',[(-34,2.6,.62),(34,2.6,.62)],.36,28)
    for x in(-9,-5,-1.0,-.72,3.6,8): p.lathe('flng',[(.36,-.09),(.56,-.09),(.56,.09),(.36,.09)],32,Matrix.Translation((x,2.6,.62))@Matrix.Rotation(pi/2,4,'Y'))
    for x in(-1.0,-.72): [p.lathe('flng',[(0,-.13),(.030,-.13),(.030,.13),(0,.13)],6,Matrix.Translation((x,2.6+.47*math.cos(a),.62+.47*math.sin(a)))@Matrix.Rotation(pi/2,4,'Y')) for a in L_(0,2*pi,13)[:12]]
    p.tube('flng',[(1.6,2.6,.95),(1.6,2.6,1.55)],.16,18); p.tube('sred',[(1.6+.30*math.cos(a),2.6+.30*math.sin(a),1.60) for a in L_(0,2*pi,30)],.03,10,False); [p.tube('sred',[(1.6,2.6,1.6),(1.6+.3*math.cos(a),2.6+.3*math.sin(a),1.6)],.02,8) for a in(0,2.1,4.2)]
    ob(p.make('frame'))
def bell_out(par):
    p=P_(); p.lathe('belw',[(.42,-1.22)]+[(1.15*math.sin(a),-1.15*math.cos(a)) for a in L_(.40,pi-.02,30)]+[(0,1.15)],56); p.lathe('belo',[(.42,-1.20),(.50,-1.20),(.50,-1.62),(.42,-1.62)],40)
    for a in L_(0,2*pi,7)[:6]:
        c,s_=math.cos(a),math.sin(a); p.tube('belo',[(1.45*c,1.45*s_,-1.75),(1.45*c,1.45*s_,1.15),(.5*c,.5*s_,1.75)],.055,12); p.lathe('hyel' if int(a*3)%2 else 'spst',[(0,-.95),(.10,-.92),(.14,-.8),(.14,.6),(.07,.8),(0,.85)],20,Matrix.Translation((1.30*math.cos(a+.5),1.30*math.sin(a+.5),-.1)))
    for z in(-1.72,-.4,.95): p.tube('belo',[(1.45*math.cos(a),1.45*math.sin(a),z) for a in L_(0,2*pi,50)],.05,10,False)
    p.lathe('blk',[(0,1.12),(.18,1.15),(.18,1.8),(.06,1.95),(0,1.95)],20); 
    for a in(-pi/2,.6): p.lathe('dim',[(0,.0),(.13,.0)],24,Matrix.Rotation(a,4,'Z')@Matrix.Translation((1.135,0,.15))@Matrix.Rotation(pi/2,4,'Y')); p.lathe('spst',[(.13,-.03),(.18,-.03),(.18,.03),(.13,.03)],24,Matrix.Rotation(a,4,'Z')@Matrix.Translation((1.125,0,.15))@Matrix.Rotation(pi/2,4,'Y'))
    for a in(-pi/2-.5,-pi/2+.5,pi/2): p.lathe('blmp',[(0,.03),(.075,.03)],18,Matrix.Rotation(a,4,'Z')@Matrix.Translation((1.50,0,-1.55))@Matrix.Rotation(pi/2+.7,4,'Y')); p.lathe('blk',[(.0,-.08),(.06,-.08),(.09,.03),(.075,.03)],18,Matrix.Rotation(a,4,'Z')@Matrix.Translation((1.50,0,-1.55))@Matrix.Rotation(pi/2+.7,4,'Y'))
    return ob(p.make('bellx'),par=par)
BE=empty(); BLO=bell_out(BE); BCB=Tube('blk',.05,12); BU2=Tube('umbl',.04,12); LB=[point((0,0,0),0,(1,.90,.72),.25) for _ in range(2)]
def spot_(c=(1,.96,.88),ang=.9): l=bpy.data.lights.new('sp','SPOT'); l.color=c; l.spot_size=ang; l.spot_blend=.6; l.shadow_soft_size=.05; return ob(l)
DV=[]; HL9=[]
def get(n):
    while len(DV)<n: i=len(DV); DV.append(Diver(('pil','afm','teen')[i],'dsut' if not BR8 else 'wsut',True,BR8)); HL9.append(spot_())
get(2 if any(j[0] in('b6','b7','f1','f2','f5','f6','g1','i4') for j in JOBS) else 1); UM=[Tube('umbl',.024,110) for _ in range(2)]; UM2=[Tube('umb2',.012,110) for _ in range(2)]
SN=Dots('snow',.010,1100,1) if em('snow',(.40,.62,.75),.5 if not BR8 else 1.) else None; nq=np.random.default_rng(9).uniform(-1,1,(1100,4)); BB=Dots('bub',.022,260,2); bq=np.random.default_rng(5).uniform(0,1,(260,5)); KL=area((0,0,0),(0,0,1),1.6,0,(1,.95,.9)); FL=area((0,0,0),(0,0,1),1.8,0,(.35,.70,1.)); AW=[arrow_(.42,.06) for _ in range(10)]; fogify([k for k in('sand','rock','stel','pipg','flng','cor1','cor2','fish') if k in MT],7 if not BR8 else 6,42 if not BR8 else 34,FC,.97); fogify(['belw','belo','hyel','rovy'],14,70,FC,.85)
if not BR8:
    RV=empty(); p=P_(); p.cushion('rovy',(0,0,.42),(1.0,1.5,.40),.08,None,.01,8); [p.tube('rovb',[(sx*.46,-.72,-.30),(sx*.46,.72,-.30)],.04,10) for sx in(-1,1)]; [p.tube('rovb',[(sx*.46,y,-.30),(sx*.46,y,.25)],.035,10) for sx in(-1,1) for y in(-.68,.68)]; p.rbox('rovb',(0,.1,.02),(.72,1.1,.40),.04,3); p.lathe('rovb',[(0,0),(.09,0),(.09,.16),(0,.16)],20,Matrix.Translation((0,-.66,.05))@Matrix.Rotation(pi/2,4,'X')); p.lathe('visr',[(0,.17),(.07,.165)],20,Matrix.Translation((0,-.66,.05))@Matrix.Rotation(pi/2,4,'X')); [p.lathe('blmp',[(0,.09),(.055,.09)],18,Matrix.Translation((sx*.34,-.72,.10))@Matrix.Rotation(pi/2,4,'X')) for sx in(-1,1)]; [p.lathe('rovb',[(0,0),(.05,0),(.07,.09),(.055,.09)],18,Matrix.Translation((sx*.34,-.72,.10))@Matrix.Rotation(pi/2,4,'X')) for sx in(-1,1)]; [p.lathe('rovb',[(.13,-.05),(.16,-.05),(.16,.05),(.13,.05)],24,Matrix.Translation((sx*.52,.45,.05))@Matrix.Rotation(pi/2,4,'X')) for sx in(-1,1)]; p.tube('rovb',resample([(.30,-.65,-.15),(.42,-.95,-.10),(.32,-1.15,-.22)],[1]*3,14)[0],.03,10); ob(p.make('rov'),par=RV); RL=spot_(ang=1.0); RVC=Tube('hyel',.012,60)
def lit(P,k=1.,f=1.): P=V3(P); hide([KL,FL],False); KL.location=P+V3((1.5,-2.2,2.0)); KL.rotation_mode='QUATERNION'; KL.rotation_quaternion=(P-KL.location).to_track_quat('-Z','Y'); KL.data.energy=30*k; FL.location=P+V3((-2.3,1.0,1.2)); FL.rotation_mode='QUATERNION'; FL.rotation_quaternion=(P-FL.location).to_track_quat('-Z','Y'); FL.data.energy=42*f
def snow(c,t,R=7.,dr=.03): 
    P=np.array(c,float)+np.stack([((nq[:,k]+dr*t*((k==0)*1.+(k==2)*-.5)+1)%2-1)*R for k in range(3)],1); d=np.linalg.norm(P-np.array(cam.location),axis=1); P[(d<R*.16)|(P[:,2]<.05)]=(0,0,-99); SN.set(P)
def bubs(t,P,k=1.,h=3.):
    if k<=0: BB.set(np.full((260,3),-99.)); return
    q=bq; f=(q[:,0]+t*(.35+.2*q[:,4]))%1; b=np.sin(t*2.0+0)>-.3; X=np.array(P,float)+np.stack([(.04+.30*f)*(q[:,1]-.5)*1.6+.06*np.sin(t*5+q[:,3]*9),(.04+.30*f)*(q[:,2]-.5)*1.6,h*f],1); X[int(260*k):]=(0,0,-99); BB.set(X)
def headlamp(i,on=1.,e=260):
    D=DV[i]; s=HL9[i]; R=np.array(D.H.matrix_world.to_3x3()); p=np.array(D.H.matrix_world@V3((.115,-.16,.135))); d=V3(R@np.array([0,-1.,-.22])); s.location=p; s.rotation_mode='QUATERNION'; s.rotation_quaternion=d.to_track_quat('-Z','Y'); s.data.energy=e*on; hide([s],on<=.01)
def bell(P,on=1.,rz=0.,show=True,cable=True,tilt=0.):
    hide([BE,BCB.o],not show); hide(LB,not(show and on>0))
    if not show: return
    BE.location=P; BE.rotation_euler=(tilt,0,rz); P=np.array(P,float); cable and curve_(BCB,[P+[0,0,1.9],P+[0,0,10],P+[0,0,20],P+[0,0,34]],12); hide([BCB.o],not cable)
    for i,l in enumerate(LB): l.location=P+[(-.75,.75)[i],-1.7,-1.75]; l.data.energy=150*on
def umb(i,a,b,sag=.8,side=(0,0,0),t=0.,show=True):
    hide([UM[i].o,UM2[i].o],not show)
    if not show: return
    a=np.array(a,float); b=np.array(b,float); u=L_(0,1,110)[:,None]; W=np.array(side,float); P=a*(1-u)+b*u+np.array([0,0,-1.])*sag*4*u*(1-u)+W*np.sin(u*pi)+np.stack([.06*np.sin(u[:,0]*9+t*.8),.06*np.sin(u[:,0]*7+t*.7+1),.05*np.sin(u[:,0]*11+t)],1)*np.minimum(1,np.minimum(u,1-u)*8); P[:,2]=np.maximum(P[:,2],.05); UM[i].set(P); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; n=np.cross(T,[.3,.8,.5]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; m=np.cross(T,n); th=np.arange(110)*.55; UM2[i].set(P+.026*(n*np.cos(th)[:,None]+m*np.sin(th)[:,None]))
def clear(): 
    for i,D in enumerate(DV): D.show(False); hide([HL9[i]])
    [hide([UM[i].o,UM2[i].o]) for i in(0,1)]; hide([KL,FL]+AW); bell((0,0,0),0,0,False); bubs(0,(0,0,0),0)
    if not BR8: hide([RV,RVC.o,RL])
def cu(a,b,lens,t,amp=3.,fs=None): view(V3(a)+hand(t,amp),V3(b),lens,fs)
def div(i,helmet=True,lamp=1.,e=260,puff=1.): D=DV[i]; D.show(True,helmet); D.set(puff); headlamp(i,lamp,e)
BP=(-5.2,1.2,6.6); SK9=lambda:np.array(BP)+[.0,-.25,-1.75]
def work(t,i=0,loc=(-.86,1.62,0.),rz=pi+.0,seed=2,ph=0.):
    """kneeling at the flange with a wrench"""
    s=.5+.5*math.sin(t*2.4+ph); act(DV[i].P.a,t,loc,rz,L=np.array(loc)+[-.14,.60,.98+.16*s],R=np.array(loc)+[.14,.62,.78-.06*s],lean=.30,crouch=.22,feet=((.20,-.26),(-.18,.30)),lk=(.05*math.sin(t),.10),seed=seed); div(i)
WR=ob(P_().rbox('spst',(0,0,0),(.05,.03,.50),.01,2).lathe('spst',[(.04,-.02),(.085,-.02),(.085,.02),(.04,.02)],20,Matrix.Translation((0,0,-.28))@Matrix.Rotation(pi/2,4,'X')).make('wrench')) if not BR8 else None
def wrench(t,on,ph=0.): hide([WR],not on); s=.5+.5*math.sin(t*2.4+ph); WR.location=(-.86,2.12,1.10+.08*s); WR.rotation_euler=(0,.5-.9*s,0)
def b6(t,x,u): clear(); bell(BP,1.); work(t); wrench(t,True); lit((-.8,1.8,1.0),.8,.8); umb(0,DV[0].sock,SK9(),1.4,(-.6,-.9,0),t); bubs(t,DV[0].hd+[0,-.1,.1],.5); q=smooth(u); cu((1.05-.15*q,.98,1.62),(-.70,1.95,1.02),28,t); snow((0,1,2),t)
ANIM['b6']=b6
def b7(t,x,u):
    clear(); bell(BP,1.); act(DV[0].P.a,t,(-3.6,-1.2,0),.3,lk=(.1*math.sin(t),-.05),seed=2,lean=.04); div(0); wrench(t,False); lit((-3.6,-1.2,1.1),1.,1.); umb(0,DV[0].sock,SK9(),.9,(-.3,-.2,0),t); bubs(t,DV[0].hd+[0,-.1,.1],.5)
    for i,a in enumerate(AW): s=max(0,min(1.12,bump(t,36.95+.06*i,11,8))); hide([a],s<.03); an=2*pi*i/10; d=np.array([math.sin(an),0,math.cos(an)]); c=np.array([-3.6,-1.45,1.0]); p=c+d*np.array([.85,1,1.35])*(1.02+.05*math.sin(t*5)); a.location=p; a.rotation_mode='QUATERNION'; a.rotation_quaternion=V3(-d).to_track_quat('Z','Y'); a.scale=(s,)*3
    q=smooth(u); cu((-3.4+.2*q,-6.6+.5*q,1.55),(-3.6,-1.2,1.0),36,t); snow((-3.6,-2,2),t)
ANIM['b7']=b7
def f1(t,x,u): clear(); wrench(t,False); bell((0,-3.,4.4),1.); z=2.3-1.75*smooth(x/2.6); rise(DV[0].P,t,(0,-3.,z-.35),0,.45*(1-smooth(x/2)),lk=(.1,.25),kick=.7); div(0); lit((0,-3,z+.8),.7,.8); umb(0,DV[0].sock,(0,-3.,3.1),-.1,(.25,.2,0),t); bubs(t,DV[0].hd,.4); q=smooth(u); cu((2.6-.5*q,-8.2+.5*q,1.7),(0,-3,2.1-.3*q),32,t); snow((0,-4,2.5),t)
ANIM['f1']=f1
def f2(t,x,u): clear(); wrench(t,False); bell(BP,.8); s=x*.5; act(DV[0].P.a,t,(-3.7+.30*x,-.4,0),pi/2-.5,lean=.16,feet=((.10,.22*math.sin(s*2*pi)),(-.10,-.22*math.sin(s*2*pi))),lift=(.06*max(0,-math.cos(s*2*pi)),.06*max(0,math.cos(s*2*pi))),lk=(.1,.05),seed=2); div(0); lit(DV[0].c,.8,.9); umb(0,DV[0].sock,SK9(),1.0,(-.4,-.3,0),t); bubs(t,DV[0].hd,.4); q=smooth(u); cu((-6.2+1.*q,-2.9,2.1-.2*q),(-3.4+.2*q,-.3,1.35),31,t); snow((-4,-1,2),t)
ANIM['f2']=f2
def f5(t,x,u): clear(); bell(BP,1.); work(t); wrench(t,True); lit((-.8,1.8,1.0),.9,.9); umb(0,DV[0].sock,SK9(),1.4,(-.6,-.9,0),t); bubs(t,DV[0].hd+[0,-.1,.1],.5); q=smooth(u); cu((-2.38+.12*q,1.02,1.66),(-.80,1.90,1.08),29,t); snow((0,1,2),t)
ANIM['f5']=f5
def f6(t,x,u): clear(); wrench(t,False); bell((0,1.,8.6),1.); swim(DV[0].P,t,(1.2,-.6,3.3+.08*math.sin(t*.9)),.4,.5,legs=.35,lk=(.1,-.1)); div(0); lit(DV[0].c,1.,1.); umb(0,DV[0].sock,(0,.8,6.9),.2,(-1.6,-.6,.0),t); bubs(t,DV[0].hd,.4,4.); q=smooth(u); cu((1.6-1.*q,-9.2+.5*q,4.4),(.6,.2,5.0),30,t); snow((0,-2,5),t,9)
ANIM['f6']=f6
def g1(t,x,u): clear(); bell(BP,1.); work(t,0); wrench(t,True); lit((-.8,1.8,1.2),.9,.9); act(DV[1].P.a,t+1,(1.35,1.55,0),pi-.25,L=np.array([1.15,2.25,1.55]),R=np.array([1.62,2.22,1.55]),lean=.12,lk=(.1,.1),seed=4); div(1); umb(0,DV[0].sock,SK9(),1.4,(-.6,-.9,0),t); umb(1,DV[1].sock,SK9()+[.1,.1,0],1.2,(-.2,-1.9,0),t); bubs(t,DV[0].hd,.5); q=smooth(u); cu((1.2+1.4*q,-3.2-3.0*q,2.0+1.1*q),(-.3-.6*q,1.8,1.3+.6*q),32,t); snow((0,0,2.5),t)
ANIM['g1']=g1
def e5(t,x,u): clear(); wrench(t,False); z=19-4.2*x; bell((0,0,z),1.); q=smooth(u); cu((3.8,-8.4,z+1.6-1.4*q),(0,0,z-.2),31,t,5); snow((0,-2,z),t+x*0,9,.0); lit((0,0,z),1.3,1.4)
ANIM['e5']=e5
def g6(t,x,u): clear(); wrench(t,False); p=(-5+2.6*x,1.2,6.6+.25*math.sin(t*2)); bell(p,1.,0,True,True,.10*math.sin(t*2.2)); BE.rotation_euler=(.05,-.16+.04*math.sin(t*3),0); lit(p,1.4,1.4); umb(0,(4.6,1.6,1.5),np.array(p)+[0,-.25,-1.7],1.2,(0,-.6,0),t); q=smooth(u); cu((-.5+2.*q,-11.5,5.4),(-2.+2.2*q,1.,5.0),31,t,8); snow((-1,-3,5),t*4,9)
ANIM['g6']=g6
ANC=np.array([-2.62,.86,2.24])
def caught(t,pull,x,brk=False,cl=0.):
    clear(); wrench(t,False); bell((-9.5,.4,8.2),.8 if not brk else .5); s=pull; lp=np.array([-2.1+.0*s,-.4,1.6]); act(DV[0].P.a,t,(-1.35-.10*s,-.55,0),-pi/2-.2 if s>.2 else -pi/2-.2,L=ANC+[.42,-.35,-.30],R=ANC+[.55,-.55,-.50],lean=.10-.22*s,feet=((.16,-.10),(-.16,.12)),lk=(.0,-.10),seed=2,mor={}); div(0); lit(DV[0].c+[-.3,0,.2],1.,1.)
def g7(t,x,u): s=smooth(x/1.6); caught(t,s*.5,x); umb(0,ANC,SK9()*0+np.array([-9.2,.2,6.5]),1.0*(1-s)+.12,(0,-.2,0),t); umb(1,DV[0].sock,ANC,.45*(1-.6*s),(0,-.35,0),t); bubs(t,DV[0].hd,.5); q=smooth(u); cu((-.5-.7*q,-3.3+.4*q,2.1),(-2.0-.2*q,.2,1.95),33,t); snow((-2,0,2),t*2,6)
ANIM['g7']=g7
def g8(t,x,u): j=.012*math.sin(t*60); caught(t,1.,x); umb(0,ANC+[0,0,j],np.array([-9.2,.2,6.5+j]),.0,(0,j,0),0); umb(1,DV[0].sock,ANC+[0,0,j],.03,(0,0,0),0); cu((-1.7,-1.5,2.35),(-2.60,.75,2.28),36,t,6); snow((-2,0,2),t*2,6); bubs(t,DV[0].hd,.4)
ANIM['g8']=g8
def g9(t,x,u): b=182.98; y=max(0,t-b); s=smooth(y/.5); caught(t,1.-s,x,True); off=y<=0
def g9(t,x,u):
    b=182.98; y=max(0,t-b); s=smooth(y/.45); caught(t,1.-.9*s,x,y>0); headlamp(0,1. if y<.35 else(.0 if y>.55 else .4)); k=1-math.exp(-5*y); e0=ANC+np.array([-.9*k-1.8*y,.3*math.sin(9*y)*k,.8*k+.5*math.sin(12*y)*math.exp(-2*y)]); umb(0,e0,np.array([-9.2,.2,6.5]),.8*k,(0,.4*math.sin(10*y)*k,0),t); umb(1,DV[0].sock,ANC+np.array([.5*k,-.4*k,-.9*k]) if y>0 else ANC,.03+.35*k,(0,-.2*k,0),t if y>0 else 0)
    if y>0: q=bq; D=np.stack([q[:,0]-.5,q[:,1]-.5,q[:,2]-.2],1)*2.2; X=ANC+D*(1-np.exp(-3*y))*(.5+q[:,3:4])+np.array([0,0,1.6*y]); BB.set(X)
    else: bubs(t,DV[0].hd,.3)
    cu((-1.2+.2*u,-2.6,2.15),(-2.35,.35,2.10),33,t,4+30*math.exp(-6*y)*(y>0)); snow((-2,0,2),t*2,6)
ANIM['g9']=g9
def dark(t,k): SUN.energy=.35*(1-.55*k)
def h1(t,x,u): clear(); wrench(t,False); swim(DV[0].P,t,(0,-3.2,1.75-.35*smooth(x/3)),.25,.12+.10*math.sin(t*.8),legs=.4,lk=(.3*math.sin(t*1.8),.1),L=np.array([.45,-3.75,1.95+.1*math.sin(t*2)]),R=np.array([-.42,-3.7,1.8])); div(0,True,0.); lit((0,-3.2,1.6),.42*(1-.55*smooth(x/2.6)),.55); umb(0,DV[0].sock,DV[0].sock+np.array([.7,.5,-1.2]),.2,(.2,0,0),t); bubs(t,DV[0].hd,.35); q=smooth(u); cu((.5-.3*q,-7.2-1.6*q,1.9+.3*q),(0,-3.2,1.65),33,t); snow((0,-4,2),t,6)
ANIM['h1']=h1
def h2(t,x,u): clear(); wrench(t,False); act(DV[0].P.a,t,(0,-3.2,0),pi*.86,lk=(.25*math.sin(t),.1),seed=2,L=np.array([.10,-3.35,1.05])); div(0,True,.0); lit((0,-3.2,1.2),.7,.6); bubs(t,DV[0].hd,.35); q=smooth(u); cu((.9-.5*q,-5.3+.35*q,1.6),(0,-3.2,1.30),36,t); snow((0,-4,2),t,5)
ANIM['h2']=h2
def h5(t,x,u): clear(); wrench(t,False); w=x*.42; X=5.6-.42*x; h=max(0,math.sin(x*1.1))*.2; act(DV[0].P.a,t,(X,-.1,0),-pi/2+.15,L=np.array([X-.62,-.30,1.15+.12*math.sin(t*1.5)]),R=np.array([X-.60,.16,.98+.12*math.sin(t*1.5+2)]),lean=.18,crouch=.05,feet=((.12,.17*math.sin(w*2*pi)),(-.12,-.17*math.sin(w*2*pi))),lift=(.04*max(0,-math.cos(w*2*pi)),.04*max(0,math.cos(w*2*pi))),lk=(.35*math.sin(t*.9),.12),seed=2); div(0,True,0.); lit((X,-.1,1.2),.42,.75); bubs(t,DV[0].hd,.35); q=smooth(u); cu((X+.3-1.4*q,-5.2,1.7),(X-1.0,.3,1.15),31,t); snow((X-1,-2,2),t,6)
ANIM['h5']=h5
def h6(t,x,u): clear(); wrench(t,False); k=smooth(x/3.2); z=.15+2.06*k; Y=.52+.75*smooth((x-2.6)/1.2); s=math.sin(x*3.4); act(DV[0].P.a,t,(-1.3,Y,z),pi,L=np.array([-1.52,Y+.42,z+1.45+.12*s-.5*k]),R=np.array([-1.08,Y+.42,z+1.45-.12*s-.5*k]),lean=.12+.25*k,feet=((.12,-.10),(-.12,.05)),lift=((.14+.14*s)*(1-k),(.14-.14*s)*(1-k)),lk=(0,-.12),seed=2,crouch=.10*k); div(0,True,0.); lit((-1.3,.8,z+1.),.50,.8); bubs(t,DV[0].hd,.35); q=smooth(u); cu((-3.6+.6*q,-4.6,2.2+.6*q),(-1.2,1.,1.5+.9*q),31,t); snow((-1,-1,2.5),t,6)
ANIM['h6']=h6
TOPZ=2.29
def lie(t,mv=1.,rz=.0,helm=True,lamp=0.):
    h=.05*math.sin(t*2.6)*mv; c=(-.3,2.35,TOPZ+.17); swim(DV[0].P,t,c,-pi/2+.15,pi/2-.04,L=np.array([-1.22,1.92,TOPZ+.10+abs(h)*1.6]),R=np.array([-1.05,2.72,TOPZ+.08]),legs=.0,lk=(.55,-.25),bend=.0); div(0,helm,lamp)
def h7(t,x,u): clear(); wrench(t,False); lie(t,.4); lit((-.6,2.3,2.6),.5,.8); bubs(t,DV[0].hd+[0,0,.1],.30); q=smooth(u); cu((-2.6-.7*q,-2.4-2.6*q,4.2+1.5*q),(-.4,2.2,2.35),32,t); snow((-1,0,3.5),t,6)
ANIM['h7']=h7
def rov(P,rz,pt=0.,e=700): hide([RV,RVC.o,RL],False); RV.location=P; RV.rotation_euler=(pt,0,rz); bpy.context.view_layer.update(); M=RV.matrix_world; RL.location=M@V3((0,-.80,.10)); d=M.to_3x3()@V3((0,-1.,-.18)); RL.rotation_mode='QUATERNION'; RL.rotation_quaternion=d.to_track_quat('-Z','Y'); RL.data.energy=e; P=np.array(P,float); curve_(RVC,[P+[0,0,.6],P+[.4,1.2,2.5],P+[.2,2.6,6.],P+[0,4,14]],60)
def i1(t,x,u): clear(); wrench(t,False); lie(t,.5); X=3.3-.55*x; rov((X,.4+.2*x,3.35+.05*math.sin(t*1.7)),-pi/2-.35,.10); lit((X-1.,.4,3.1),.9,.9); bubs(t,DV[0].hd,.25); q=smooth(u); cu((-1.6+.5*q,-4.6+.3*q,3.7),(X-1.35,1.2,2.80),29,t); snow((1,-1,3),t,7)
ANIM['i1']=i1
def i2(t,x,u): clear(); wrench(t,False); lie(t,1.); q=smooth(u); c=V3((-2.1+.25*math.sin(t*.5),-.7+.35*q,4.0-.15*q)); view(c+hand(t,10),V3((-.55,2.3,2.42)),36); RL.location=c+V3((0,0,.2)); RL.rotation_mode='QUATERNION'; RL.rotation_quaternion=(V3((-.55,2.3,2.4))-c).to_track_quat('-Z','Y'); hide([RL],False); RL.data.energy=900; bubs(t,DV[0].hd,.2); snow((-1,1,3),t,4)
ANIM['i2']=i2
def i3(t,x,u): clear(); wrench(t,False); lie(t,1-smooth((t-223.1)/.35)); RL.location=(-1.9,-.2,3.6); RL.rotation_mode='QUATERNION'; RL.rotation_quaternion=V3((.9,2.3,-1.3)).to_track_quat('-Z','Y'); hide([RL],False); RL.data.energy=520; q=smooth(u); cu((-1.75+.1*q,.55+.15*q,2.95),(-.88,2.05,2.42),36,t,2); snow((-1,1,3),t,4)
ANIM['i3']=i3
def i4(t,x,u): clear(); wrench(t,False); bell((-2.,.4,7.0),1.); z=2.6+.62*x; swim(DV[1].P,t,(-1.25-.12*x,1.0,z+.35),.2,.35,legs=1.,L=np.array([-.95,.72,z+.55]),R=np.array([-1.35,.60,z+.45]),lk=(.0,-.35)); div(1); swim(DV[0].P,t,(-.95-.12*x,.55,z-.1),-.3,.10,legs=.0,lk=(.2,.45),seed=4); div(0,True,0.); lit((-1.2,.7,z+.3),1.,1.); umb(1,DV[1].sock,(-2.,.2,5.4),.05,(-.3,0,0),t); bubs(t,DV[1].hd,.5); q=smooth(u); cu((.9-.6*q,-5.0+.3*q,z+.5),(-1.2,.7,z+.75),32,t); snow((-1,-1,4),t,6)
ANIM['i4']=i4
def j5(t,x,u): clear(); wrench(t,False); lie(t,.25*(1-smooth((x-3)/4))); lit((-.6,2.3,2.6),.35,1.4); FL.data.color=(.25,.60,1.); q=smooth(u); f=(t*.45)%1; 
def j5(t,x,u): clear(); wrench(t,False); act(DV[0].P.a,t,(0,-3.2,0),.15+.1*math.sin(t*.4),lk=(.1*math.sin(t*.7),.10+.25*smooth((x-5)/2.5)),lean=.05+.10*smooth((x-5)/2.5),crouch=.03,seed=2,L=np.array([.22,-3.55,1.10+.01*math.sin(t*30)]),R=np.array([-.22,-3.55,1.10+.01*math.sin(t*31)])); div(0,True,0.); lit((0,-3.2,1.45),.9*(1-.4*smooth((x-5)/3)),1.5); bubs(t,DV[0].hd+[0,-.12,0],.4*(.5+.5*math.sin(t*2)>.4)); q=smooth(u); cu((.55-.45*q,-5.3+.75*q,1.66),(0,-3.2,1.42),36,t,2); snow((0,-4,2),t,5)
ANIM['j5']=j5
def j7(t,x,u): clear(); wrench(t,False); lie(t,.2); lit((-.6,2.3,2.6),.6,1.1); bubs(t,DV[0].hd,.2); q=smooth(u); cu((-2.4+.5*q,-.6+.2*q,3.5),(-.55,2.25,2.4),35,t); snow((-1,0,3),t,5)
ANIM['j7']=j7
def j9(t,x,u): clear(); wrench(t,False); bell((-7.5,2.,9.),.7); act(DV[0].P.a,t,(-1.3,2.3,TOPZ-.08),.35,lk=(.2*math.sin(t*.6),-.12),seed=2,lean=.02); div(0,True,.8); lit((-1.3,2.3,3.2),1.,1.2); bubs(t,DV[0].hd,.35); q=smooth(u); cu((1.6-3.0*q,-4.8+.3*q,2.5+.5*q),(-1.1,2.2,2.9),31,t); snow((-1,-1,3.5),t,7)
ANIM['j9']=j9
if BR8:
    FI=[]; 
    for i in range(16): p=P_(); p.cushion('fish',(0,0,0),(.05,.22,.11),.024,None,.01,6); p.add([(0,.10,0),(0,.20,.07),(0,.17,0),(0,.20,-.07)],[(0,1,2,3)],'fish',False); o=ob(p.make('f')); sd=o.modifiers.new('s','SOLIDIFY'); sd.thickness=.004; FI.append(o)
    def l2(t,x,u):
        clear(); X=-1.0+.38*x; swim(DV[0].P,t,(X,1.2,2.1+.08*math.sin(t)),pi/2-.15,1.25,legs=.8,lk=(.1,-.35)); div(0,True,0.); hide([DV[0].H],False); lit((X,1.2,2.1),2.2,1.8); bubs(t,DV[0].hd+[0.1,0,.1],.6,4.); 
        for i,o in enumerate(FI): a=t*.5+i*.39; o.location=(2.2+.6*math.sin(i*2.1)-.35*x+.2*math.sin(a),2.6+.5*math.cos(i*1.7),1.2+.8*math.sin(i*3.3)+.05*math.sin(t*2+i)); o.rotation_euler=(0,0,-pi/2+.15*math.sin(t*6+i))
        q=smooth(u); cu((X+1.4-.9*q,-3.6+.2*q,2.2),(X+.35,1.2,1.95),31,t,4); snow((X,0,2),t,6)
    ANIM['l2']=l2
