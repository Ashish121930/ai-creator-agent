"""the governor: a wheel that spins with the car"""
env('studio_small_03_1k',.75,1.0,(.030,.110,.34),(.006,.018,.075)); area((.8,-1.2,.9),(0,0,0),.6,26,(1,.95,.88)); area((-1.,-.6,.3),(0,0,0),.6,16,(.5,.72,1)); area((.3,1.,.5),(0,0,0),.5,16,(1,.75,.5))
q=Matrix.Rotation(pi/2,4,'X'); RW=.170; W=empty(); p=P_(); p.lathe('safe',[(RW-.035,.026),(RW+.012,.026),(RW+.014,.022),(RW-.004,.004),(RW-.004,-.004),(RW+.014,-.022),(RW+.012,-.026),(RW-.035,-.026)],96,q); p.lathe('spst',[(0,.034),(.030,.034),(.034,.030),(.034,-.030),(.030,-.034),(0,-.034)],40,q)
for i in range(5): a=2*pi*i/5; p.rbox('safe',(.086*math.cos(a),0,.086*math.sin(a)),(.120,.026,.030),.006,2,Matrix.Rotation(-a,3,'Y'))
ob(p.make('wheel'),par=W); FW=[]
for s in(0,1):
    H=empty((.075*(-1)**s,-.036,.075*(-1)**s*0),par=W); p=P_(); p.rbox('wedg',(.0,-.004,.055*(-1)**s),(.050,.022,.150),.012,3); p.lathe('spst',[(0,.016),(.010,.016),(.010,-.006),(0,-.006)],20,q); ob(p.make('fly'),par=H); FW.append(H)
SPR=Tube('spst',.0022,140,W)
p=P_(); p.rbox('stl',(0,.055,-.02),(.10,.03,.46),.008,2); p.rbox('stl',(0,.02,-.265),(.52,.16,.035),.006,2); p.tube('spst',[(0,-.05,0),(0,.07,0)],.013,20); p.rbox('stl',(.245,.03,-.02),(.05,.03,.46),.006,2); p.rbox('gir',(0,.0,-.32),(.80,.30,.07),.006,2); ob(p.make('stand')); 
TRP=empty((.262,-.004,.115)); p=P_(); p.rbox('blk',(-.030,0,.0),(.070,.020,.020),.005,2); p.lathe('spst',[(0,.018),(.010,.018),(.010,-.018),(0,-.018)],18,q); ob(p.make('trip'),par=TRP)
JW=empty((-.262,.0,-.10)); p=P_(); p.rbox('blk',(.036,0,0),(.090,.034,.050),.010,3); p.rbox('spst',(.078,0,0),(.014,.036,.060),.003,2); p.lathe('spst',[(0,.024),(.013,.024),(.013,-.024),(0,-.024)],20,q); ob(p.make('jaw'),par=JW); p=P_(); p.rbox('stl',(-.262,.03,-.02),(.05,.03,.46),.006,2); p.rbox('spst',(-.150,.0,-.10),(.022,.036,.075),.004,2); p.rbox('stl',(-.150,.035,-.10),(.03,.05,.05),.004,2); ob(p.make('anvil'))
def ropem():
    p=P_(); R_=RW+.002; a=np.linspace(0,pi,60); n=6
    for k in range(n):
        pts=[]; L=0
        path=[(-R_,0,-1.9+.02*i) for i in range(95)]+[(-R_*math.cos(b),0,R_*math.sin(b)) for b in a]+[(R_,0,-.02*i) for i in range(1,96)]; 
        for i,c in enumerate(path): 
            f=2*pi*k/n+i*.55; b=math.atan2(c[2],-c[0]) if c[2]>0 else (0 if c[0]<0 else pi); nx=-math.cos(b); nz=math.sin(b); pts.append((c[0]+nx*.0055*math.cos(f),.0055*math.sin(f),c[2]+nz*.0055*math.cos(f)))
        p.tube('grope',pts,.0040,6)
    return ob(p.make('rope'))
RPE=ropem(); SPK=Streaks('sprk',140,.0010); sq=np.random.default_rng(3).uniform(0,1,(140,4)); 
def ang(t):
    """turns: steady, then too fast, then locked at 21.95"""
    LK=21.98; w0=5.; T=min(t,LK); a=w0*(T-17.6)+ (6.*max(0,T-20.4)**2 if T>20.4 else 0); return a
def base(t,sp=0.,lock=0.,cut=None):
    a=ang(t); W.rotation_euler=(0,a,0)
    for s,h in enumerate(FW): h.rotation_euler=(0,(-.62*sp),0)
    A_=V3((.075,-.040,-.060)); 
    e=[]
    for s in(0,1): b=-.62*sp; z=.115*(-1)**s; e.append(((.075*(-1)**s)+z*math.sin(b),-.052,z*math.cos(b)))
    spring_(SPR,e[0],e[1],.008,16) if False else SPR.set(np.stack([np.linspace(e[0][0],e[1][0],140)+.007*np.cos(np.linspace(0,30*pi,140)),np.full(140,-.052)+.007*np.sin(np.linspace(0,30*pi,140)),np.linspace(e[0][2],e[1][2],140)],1))
    TRP.rotation_euler=(0,.55*lock,0); JW.rotation_euler=(0,.55*(1-lock),0); SPK.off(); RPE.location=(0,0,0)
cam_=lambda c,r,az,el,lens,t=0,fs=None,a=1.,roll=0.: view(orbit(c,r,az,el)+hand(t,.12*a*r),c,lens,fs,r,roll)
def d1(t,x,u): base(t,.10+.03*math.sin(t*3)); k=smooth(u); cam_(V3((0,0,-.10+.06*k)),1.75-.45*k,-.55+.45*k,.12,48,t)
ANIM['d1']=d1
def d2(t,x,u):
    s=.12+.88*smooth((t-20.6)/1.25); L=smooth((t-21.90)/.10); base(t,s,L); j=.004*math.exp(-9*max(0,t-21.98))*math.sin(80*t)*(t>21.98)
    if t>21.95: y=t-21.95; q=sq; a=q[:,0]*2*pi; V=np.stack([np.cos(a)*(.1+.5*q[:,1]),-abs(np.sin(a))*(.1+.5*q[:,2]),-.1+.9*q[:,3]],1); SPK.o.hide_render=y>.45; SPK.set(np.array([-.16,-.02,-.10])+V*y+[0,0,-3*y*y],V+[0,0,-6*y],.02)
    k=smooth((t-21.5)/.6); cam_(V3((-.02-.06*k,0,.0-.05*k+j)),1.12-.28*k,-.12+.10*u,.08,48,t)
ANIM['d2']=d2
RPB=[Tube('grope',.0095,60),Tube('grope',.0095,60)]
def e3(t,x,u):
    base(18+.0*t,.1,0); TC=38.45; y=t-TC; W.rotation_euler=(0,.4+.8*max(0,y),0); hide([RPE],y>0); [hide([q.o],y<=0) for q in RPB]; SPK.off()
    if y>0:
        z=np.linspace(-.42,.17*0,60); u_=np.linspace(0,1,60); RPB[0].set(np.stack([-.172-.10*np.sin(u_*7+t*20)*(1-u_)*math.exp(-2*y),0*u_,-.40-1.6*u_-2.4*y*y-.8*y],1)); b=np.linspace(0,1,60); L_=.40+.172*pi+1.6; sl=.9*y+2*y*y; d=b*L_+sl; P=np.where(d[:,None]<.40,np.stack([0*d-.172,0*d,-.40+d],1),np.where(d[:,None]<.40+.172*pi,np.stack([-.172*np.cos((d-.40)/.172),0*d,.172*np.sin((d-.40)/.172)],1),np.stack([0*d+.172,0*d,-(d-.40-.172*pi)],1))); RPB[1].set(P)
        q=sq; a=q[:,0]*2*pi; V=np.stack([np.cos(a)*(.2+.8*q[:,1]),-abs(np.sin(a))*(.2+.6*q[:,2]),-.2+1.2*q[:,3]],1); SPK.o.hide_render=y>.5; SPK.set(np.array([-.172,-.02,-.40])+V*y+[0,0,-3*y*y],V+[0,0,-6*y],.02)
    cam_(V3((-.04,0,-.20)),1.35-.12*u,.30-.2*u,.10,46,t)
ANIM['e3']=e3
