"""sleeping on the pier"""
sky((.012,.022,.07),(.12,.10,.15),.12,'dikhololo_night_1k'); EXPO=.85; os.environ['TMB']='24'; MN=bpy.data.lights.new('moon','SUN'); MN.energy=1.3; MN.color=(.62,.76,1.); MN.angle=.02; mo=ob(MN); mo.rotation_euler=(.85,.1,.75); area((-4,-4,3.),(0,1,.6),1.6,110,(1,.66,.36)); sm('oce9',(.010,.035,.055),.12,nor='leather_n',ns=.18,nst=.9,coat=.6); em('fwin',(1,.55,.18),1.8); sm('far2',(.05,.045,.06),.9); em('moonm',(.92,.95,1.),2.6); em('drop9',(.6,.82,1.),1.2); FC=(.08,.075,.11); p=P_(); r=random.Random(6)
[p.rbox('wodm' if k%3 else 'wodl',(0,-6+.30*k,.90),(8.0,.285,.10),.008,1) for k in range(66)]; [p.rbox('wodd',(sx*4.02,4,.98),(.22,20.6,.22),.02,1) for sx in(-1,1)]; [p.tube('wodd',[(sx*4.05,-5+3*k,-2),(sx*4.05,-5+3*k,1.75)],.17,12) for sx in(-1,1) for k in range(7)]; [p.tube('lin9',[(sx*4.05,-5+3*k+3*j/10,1.62-.35*(1-((j-5)/5)**2)) for j in range(11)],.025,6) for sx in(-1,) for k in range(6)]; ob(p.make('pier')); ob(P_().rbox('oce9',(0,200,-.35),(1200,900,.5),0,1).make('water')); p=P_()
for i in range(90): x=-190+4.3*i; h=r.uniform(7,20); y9=170+r.uniform(0,30); p.rbox('far2',(x,y9,h/2),(r.uniform(5,9),9,h),0,1); [p.rbox('fwin',(x+r.uniform(-2,2),y9-4.6,r.uniform(1.5,h*.8)),(.55,.1,.8),0,1) for _ in range(3)]
ball_(p,'moonm',(60,420,95),8,24); ob(p.make('far')); p=P_(); p.rbox('wodd',(26,34,.4),(4,15,1.8),.6,3); [p.tube('wodd',[(26,30+7*k,1),(26,30+7*k,14)],.16,8) for k in(0,1)]; [p.tube('blk',[(26,30+7*k+s*4,1.4),(26,30+7*k,13)],.03,5) for k in(0,1) for s in(-1,1)]; ob(p.make('ship')); people.kit.R.seed(9); BR=[]
for x,y,rz,w in((-2.9,-1.6,.05,'man1'),(-1.75,-1.5,-.06,'wom0'),(-.6,-1.65,.05,'man2'),(.55,-1.5,0,'kid0'),(-2.8,1.3,.1,'wom1'),(-1.5,1.4,-.05,'man3'),(-.2,1.3,.05,'man0'),(1.1,1.4,-.1,'wom0'),(-2.6,4.2,0,'man2'),(-1.2,4.3,.05,'man1'),(.2,4.1,-.05,'wom1'),(1.6,4.3,.05,'man3')): L=[]; sleeper(x,y,.96,rz,.7 if 'kid' in w else 1.,True,w,breathe=L,sub=1 if y<0 else 0); BR.append((L,r.random()))
RLL=empty((2.55,-1.15,.96)); L9=[]
for o in sleeper(0,0,0,0.,1.,True,'man0',blk=0,bm='bl2',breathe=L9,sub=1): 
    m=o.matrix_world.copy(); o.name[:3]=='put'; (o.parent is None) and setattr(o,'parent',RLL)
SPL=Streaks('drop9',420,.018); sq=np.random.default_rng(4).normal(0,1,(420,4)); RN9=[ob(P_().tube('drop9',[(math.cos(a),math.sin(a),0) for a in L_(0,2*pi,60)],.03,6,False).make('rg')) for _ in range(3)]
def base(t,fall=-9.):
    [breath(L,t,ph) for L,ph in BR]; breath(L9,t,.3); y=fall; k=smooth(y/1.0) if y>0 else 0; g=max(0,y-.85); RLL.location=(2.55+1.55*k+.5*g,-1.15,.96+.10*math.sin(pi*k)-4.9*g*g); RLL.rotation_euler=(0,pi*1.0*k*(1 if g<=0 else 1)+2.4*g,0); hide([RLL],RLL.location.z<-.6); ts=y-1.42; SPL.o.hide_render=ts<0 or ts>1.6
    if 0<=ts<=1.6: q=sq; V=np.stack([q[:,0]*.9,q[:,1]*.9,2.2+1.5*np.abs(q[:,2])],1); P=np.stack([5.0+q[:,0]*.15,-1.15+q[:,1]*.35,0*q[:,0]-.05],1)+V*ts+np.array([0,0,-4.9*ts*ts]); SPL.set(P,V+np.array([0,0,-9.8*ts]),.03,P[:,2]>-.12)
    for i,o in enumerate(RN9): h=ts-.22*i; hide([o],h<0); o.location=(5.0,-1.15,-.08); o.scale=(max(.01,.3+1.5*h),)*2+(max(.02,1-.5*h),)
def b8(t,x,u): base(t); q=smooth(u); cu((-6.5+1.6*q,-7.0,3.6-.5*q),(-.4,1.8,.9),30,t,4)
ANIM['b8']=b8
def b9(t,x,u): base(t,t-69.95); q=smooth(u); cu((6.9-.3*q,-6.6+.3*q,2.5),(2.7+.6*q,-.8,.75-.2*q),31,t,3)
ANIM['b9']=b9
