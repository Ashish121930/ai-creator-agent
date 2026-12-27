"""wall and door cut open, seen from the side: inside is left (-x), outside right (+x)"""
EXPO=-.45; env('studio_small_03_1k',.75,1.0,(.030,.110,.34),(.006,.018,.075)); area((1.6,-3.,2.8),(0,0,1),1.2,110,(1,.95,.88)); area((-2.6,-1.6,1.4),(0,0,1),1.2,70,(.5,.72,1)); area((.8,2.6,2.),(0,0,1),1.2,60,(1,.75,.5))
def cv(z): return -.10*((z-1.05)/1.0)**2      # wall curves with the fuselage
def plate(z0,z1,xa,xb,mt,ms,D=.8,ta=0,tb=0,n=24):
    """curved plate between z0,z1; xa..xb thickness; ta/tb slant of the lower and upper edge on the inside"""
    p=P_(); V=[];F=[]
    for y in(0,D):
        for i in range(n+1): u=i/n; zi=z0-ta+(z1+tb-z0+ta)*u; zo=z0+(z1-z0)*u; V+=[(xa+cv(zi),y,zi),(xb+cv(zo),y,zo)]
    m=2*(n+1); q=lambda f,i,k:f*m+2*i+k
    p.add(V,[(q(0,i,0),q(0,i,1),q(0,i+1,1),q(0,i+1,0)) for i in range(n)],ms,False); p.add(V,[(q(0,i,1),q(1,i,1),q(1,i+1,1),q(0,i+1,1)) for i in range(n)]+[(q(1,i,0),q(0,i,0),q(0,i+1,0),q(1,i+1,0)) for i in range(n)],mt,True); p.add(V,[(q(0,0,0),q(1,0,0),q(1,0,1),q(0,0,1)),(q(0,n,0),q(0,n,1),q(1,n,1),q(1,n,0))],mt,False); return p
Z0,Z1=.12,1.98; G_=.012; SL9=.075
ob(plate(-.75,Z0-G_,-.06,.06,'dfrm','sectw',.8,0,-SL9).make('lo')); ob(plate(Z1+G_,2.85,-.06,.06,'dfrm','sectw',.8,-SL9,0).make('hi'))
D=empty(); ob(plate(Z0,Z1,-.06,.06,'dskin','sectd',.72,SL9,SL9).make('door'),par=D); p=P_(); p.cushion('hgrip',(-.17,.10,1.0),(.05,.34,.06),.02,None,0,8); p.tube('spst',[(-.06,.16,1.0),(-.17,.16,1.0)],.022,16); ob(p.make('h'),par=D)
p=P_(); p.rbox('galf_',(-1.35,.4,.03),(2.6,.8,.06),0,1) if 'galf_' in MT else p.rbox('dfrm',(-1.40,.4,.03),(2.6,.8,.06),0,1); p.rbox('sectw',(-1.40,-.001,.03),(2.6,.002,.06),0,1); ob(p.make('floor'))
em('airc',(.35,.80,1.),1.8); AD=Dots('airc',.022,620,2); aq=np.random.default_rng(3).uniform(0,1,(620,5)); AR=[ob(P_().lathe('arr',[(0,0),(.075,.11),(.034,.11),(.034,.30),(0,.30)],28).make('a')) for _ in range(5)]
def air(t,P_n,v=1.):
    """balls of cabin air bumping the wall"""
    q=aq; n=int(620*P_n); sp=.55+.8*q[:,3]; X=-2.5+2.35*np.abs(((q[:,0]+t*sp*v)%2)-1)+0; Z=.12+2.5*np.abs(((q[:,1]*2+t*.33*(q[:,4]-.5)*v)%2)-1); X=np.minimum(X,cv(Z)-.10); Y=.04+.62*q[:,2]; P=np.stack([X,Y,Z],1); P[n:]=(0,0,-99); AD.set(P)
def arrows(s,t):
    for i,a in enumerate(AR): z=.34+.34*i; hide([a],s<=.03); a.scale=(.75+.0*s,.75,.75*max(.05,s)); a.rotation_euler=(0,-pi/2,0); a.location=(cv(z)-.09-.025*math.sin(t*6+i),.16,z)
def pose(inn=0.,out=0.,swing=0.):
    """plug door: first a little in, then turned, then out"""
    D.location=(-.17*inn+1.05*out,.0-.0*out,.06*inn); D.rotation_euler=(0,-.10*inn*(1-out)*0,-0*swing)
cam_=lambda c,r,az,el,lens,t=0,fs=None,a=1.,roll=0.: view(orbit(c,r,az,el)+hand(t,.12*a*r),c,lens,fs,r,roll)
C0=V3((-.25,.2,1.05))
def c1(t,x,u): pose(); air(t,1.); arrows(smooth((t-13.4)/.5),t); k=smooth(u); cam_(C0,5.2-.6*k,-.62+.40*k,.12,50,t)
ANIM['c1']=c1
def c2(t,x,u): pose(); air(t,1.); arrows(1.+.10*math.sin(t*6),t); k=smooth(u); cam_(C0.lerp(V3((-.18,.2,1.2)),k),4.6-1.5*k,-.22+.14*k,.10,50,t)
ANIM['c2']=c2
def c4(t,x,u): air(t,.45,.6); arrows(0,t); a=smooth((t-22.35)/.75); b=smooth((t-23.55)/.95); pose(a*(1-b*.9),b); k=smooth(u); cam_(V3((.05+.25*b,.2,1.05)),4.7+.6*b,-.50+.30*k,.12,50,t)
ANIM['c4']=c4
def e2(t,x,u): k=smooth((t-35.2)/1.5); pose(); air(t,1-.84*k,1.); arrows(1-.93*k,t); cam_(C0,4.8-.3*u,-.40+.12*u,.10,50,t)
ANIM['e2']=e2
