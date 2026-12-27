exec(open(DIR9+'/world.py').read()); p=P_(); p.lathe('hpad',[(0,.0),(9,.0),(9.2,-.3),(0,-.3)],64,Matrix.Translation((0,0,.06))); p.lathe('pntw',[(7.4,.012),(7.9,.012)],64,Matrix.Translation((0,0,.06))); [p.rbox('pntw',(q*1.6,0,.075),(.55,4.4,.02),0,1) for q in(-1,1)]; p.rbox('pntw',(0,0,.075),(3.2,.55,.02),0,1); ob(p.make('pad_'))
H=civ(); PL=Pilot('dad'); ob
def place(loc,rx=0,ry=0,rz=0,a=0.,t=0,sit=True):
    H.e.location=loc; H.e.rotation_euler=(rx,ry,rz); H.spin(a); bpy.context.view_layer.update(); M=H.e.matrix_world
    PL.P.sit(t,(-.42,-1.52,.60),L=(-.24,-2.02,1.25),R=(-.62,-2.0,1.20),lk=(.1*math.sin(t),-.05),seed=2); PL.cap()
    ride(PL,M)
def cl(t): return 2*pi*2.15*t
def a1(t,x,u): y=14-9*x; place((0,y,58+.4*math.sin(t*1.3)),.07,.03*math.sin(t*1.1),0,cl(t),t); p=V3((0,y,58)); q=smooth(u); view(p+V3((7.5-2.5*q,-14.5+2.5*q,1.4-.6*q))+hand(t,8),p+V3((0,-.1,2.05)),33)
ANIM['a1']=a1
def d1(t,x,u): y=6-8*x; place((0,y,58+.4*math.sin(t*1.3)),.06,.05,0,cl(t),t); p=V3((0,y,58)); q=smooth(u); view(p+V3((-13.5+3*q,-7+1.*q,4.2))+hand(t,8),p+V3((0,.8,1.9)),31)
ANIM['d1']=d1
def d2(t,x,u): y=-18-6*x; place((0,y,50-2.2*x),.02,-.04,0,cl(t),t); p=V3((0,y,50-2.2*x)); q=smooth(u); view(p+V3((9+3*q,11-3*q,-1.8))+hand(t,8),p+V3((0,.5,2.1)),30)
ANIM['d2']=d2
def d4(t,x,u): k=min(1,x/2.0); h=.08+(1-k)**2*5.2; fl=.16*math.sin(pi*min(1,k*1.05))**2; place((0,.6,h),-fl,0,.35,cl(47.9)+2*pi*(2.15*x-.42*x*x*.5),t); q=smooth(u); view(V3((10.5-1.5*q,-12.5+1.5*q,1.6+.3*q))+hand(t,6),V3((0,.3,1.9+h*.45)),32)
ANIM['d4']=d4
def f3(t,x,u): h=.08+max(0,(1-x/1.4))**2*3.2; place((0,.6,h),-.08*max(0,1-x),0,-.5,cl(t)*.7,t); view(V3((-9.5,-12.5,1.5))+hand(t,6),V3((0,.3,1.9+h*.4)),31)
ANIM['f3']=f3
