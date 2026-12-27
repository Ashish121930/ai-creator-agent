"""many thin layers, cut through the middle; a bullet arrives from the left (-x)"""
env('studio_small_03_1k',.75,1.0,*BG); EXPO=-.1; area((.10,-.55,.45),(0,0,0),.22,4.2,(1,.95,.88)); area((-.45,-.40,.15),(0,0,0),.22,2.6,(.5,.72,1)); area((.15,.45,.35),(0,0,0),.2,2.4,(1,.8,.6))
NL=20; NY,NZ=16,72; GAP=.0032; zz=np.linspace(-.085,.085,NZ); yy=np.linspace(0,.045,NY)**1.0; ZZ,YY=np.meshgrid(zz,yy); RR=np.hypot(ZZ,YY); LY=[]
for i in range(NL):
    V=[];n=NY*NZ; V=[(0,float(y),float(z)) for y,z in zip(YY.ravel(),ZZ.ravel())]; F=[(j*NZ+k,j*NZ+k+1,(j+1)*NZ+k+1,(j+1)*NZ+k) for j in range(NY-1) for k in range(NZ-1)]; me=bpy.data.meshes.new('ly'); me.from_pydata(V,[],F); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.materials.append(MT['kev' if i%2 else 'kev2']); o=ob(me); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.00225; s.offset=0; b=o.modifiers.new('b','BEVEL'); b.width=.0005; b.segments=2; b.limit_method='ANGLE'; b.angle_limit=.9; LY.append(o)
BX=lambda i:(i-NL/2+.5)*GAP; X0=BX(0)-.0012; B=Bullet(.0046); B.o.rotation_euler=(0,pi/2,0); RB=Bullet(.0050,True); RB.o.rotation_euler=(0,pi/2,0); SP=ob(P_().rbox('spst',(0,.022,0),(.012,.044,.17),.001,2).make('plate')); XX=cross(.055); SK=Streaks('spk',140,.00045); rq=np.random.default_rng(4).normal(0,1,(140,4)); AR=[ob(P_().lathe('arr',[(0,.020),(.0052,.012),(.0023,.012),(.0023,0),(0,0)],24).make('a')) for _ in range(8)]
def layers(dep,pen=None,sprd=1.,ex=0.,show=NL,t=0,xs=None):
    """dep = how far the nose has pushed in; every deeper layer moves less but wider. pen = x of a point that goes straight through"""
    for i,o in enumerate(LY):
        hide([o],i>=show); x0=BX(i)*(1+ex); d=max(0,dep-i*GAP*.86); w=(.0072+.0012*i)*sprd; f=d*np.exp(-(np.maximum(0,RR-.0040)/w)**1.35)
        if pen is not None:
            q=max(0,min(1,(pen-x0)/.010)); r0=.0031; f=q*.010*np.exp(-(np.maximum(0,RR-r0)/.0045)); hole=RR<r0*1.0
            if pen>x0: f=np.where(hole,.02,f)
        P=np.stack([x0+f,YY,ZZ],2)
        if pen is not None and pen>x0: s=np.maximum(1.,r0/np.maximum(RR,1e-5))*np.where(RR<r0,1,1); P[...,1]=YY*s; P[...,2]=np.where(RR<r0,np.where(ZZ>=0,1,-1)*np.sqrt(np.maximum(0,r0**2-np.minimum(P[...,1],r0)**2)),ZZ); P[...,0]=x0+np.where(RR<r0,.007,f)
        if xs is not None: P[...,0]+=xs(i)
        o.data.vertices.foreach_set('co',P.astype(np.float32).ravel()); o.data.update()
def sparks(y,c,k=1.):
    if y<=0 or y>.45: SK.off(); return
    D=np.stack([-np.abs(rq[:,0])*.8,rq[:,1]*.5-.2,rq[:,2]],1)*.16*k; SK.o.hide_render=False; SK.set(np.array(c)+D*(1-math.exp(-6*y))/2.5,D*math.exp(-6*y),.022,rq[:,3]>-1.2+y*6)
cam_=lambda c,r,az,el,lens,t=0,fs=None,a=1.: view(orbit(c,r,az,el)+hand(t,.12*a*r),c,lens,fs,r)
def off(): hide([SP,XX,RB.o,B.o]+AR); SK.off(); hide(LY,False)
def c2(t,x,u):
    off(); hide([SP,XX],t>22.55); s=max(0,min(1.1,bump(t,21.95,12,9))); XX.scale=(s,)*3; hide([XX],s<.02 or t>22.55); SP.location=(0,0,0); XX.location=(-.0,-.02,0); XX.rotation_euler=(0,0,-.35)
    k=(t-22.55)/1.9*NL; layers(0,show=max(0,int(k)+1) if t>22.55 else 0,xs=lambda i:-.10*(1-smooth(min(1,max(0,(k-i)/2.2)))),ex=.35*(1-smooth((t-24.3)/.5))); q=smooth(u); cam_(V3((-.004,.012,0)),.40-.05*q,-.62+.25*q,.22,50,t)
ANIM['c2']=c2
def d1(t,x,u): off(); hide(LY); hide([SP,B.o],False); b=25.55; y=t-b; B.set(0 if y<0 else .55*smooth(y/.05)); B.o.location=(-.0062+y*.22,.0,0) if y<0 else (-.0068-.14*y,-.02*y,.10*y); B.o.rotation_euler=(0,pi/2-(9*y if y>0 else 0),0); sparks(y,(-.007,0,0),1.6); s=max(0,min(1.1,bump(t,26.15,12,9))); hide([XX],s<.02); XX.scale=(s,)*3; XX.location=(-.004,-.05,0); XX.rotation_euler=(0,0,0); q=smooth(u); cam_(V3((-.022,.0,.004)),.32-.02*q,-.25+.15*q,.10,50,t)
ANIM['d1']=d1
DM=.0385
def hit(t,b,sl):
    """bullet progress: returns depth, squash"""
    y=(t-b)*sl; return (0,0,y) if y<0 else (DM*(1-math.exp(-2.6*y)),smooth(y/1.15),y)
def nose(d,k): return X0+d-.0006
def d4(t,x,u):
    off(); hide([B.o],False); d,k,y=hit(t,31.75,.62); layers(d); B.set(k); B.o.rotation_euler=(0,pi/2,0); B.o.location=(nose(d,k) if y>=0 else X0+y*.12,.0,0); s=smooth((t-32.5)/.5)
    for i,a in enumerate(AR): sg=1 if i%2 else -1; j=i//2; r=.014+.0125*j+.004*((t*1.3)%1); hide([a],s<.03); a.scale=(s,)*3; a.rotation_euler=(0 if sg>0 else pi,0,0); a.location=(BX(5+4*j)+.010*math.exp(-j),-.004,sg*r)
    q=smooth(u); cam_(V3((.004,.0,0)),.235-.03*q,-.30+.18*q,.10,50,t)
ANIM['d4']=d4
def d5(t,x,u): off(); hide([B.o],False); d,k,y=hit(t,31.75,.62); d2,k2,_=DM*(1-math.exp(-2.6*(1.43+.62*(t-34.05)*.9))),0,0; layers(d2); kk=.30+.70*smooth((t-34.15)/1.7); B.set(kk); B.o.rotation_euler=(0,pi/2,0); B.o.location=(nose(d2,kk),0,0); q=smooth(u); cam_(V3((.004-.006*q,-.0,0)),.150-.035*q,-.42+.22*q,.16,50,t)
ANIM['d5']=d5
def e4(t,x,u): off(); hide([B.o],False); b=45.92; y=t-b; d=0 if y<0 else DM*(1-math.exp(-9*y))*(1-.10*math.sin(30*y)*math.exp(-6*y)); layers(d); k=0 if y<0 else smooth(y/.14); B.set(k); B.o.rotation_euler=(0,pi/2,0); B.o.location=(X0+y*.55 if y<0 else nose(d,k),0,0); sparks(y,(X0,0,0),1.2); q=smooth(u); cam_(V3((-.004,.0,0)),.30-.05*q,-.38+.10*q,.12,50,t+0,None,1+9*math.exp(-8*max(0,y))*(y>0))
ANIM['e4']=e4
def e6(t,x,u): off(); hide([RB.o],False); b=49.55; y=(t-b)*(.13 if t>b else .9); xn=X0+y*.30 if y<0 else X0+y*.42; layers(0,pen=xn+.0); RB.o.location=(xn+.004,0,0); q=smooth(u); cam_(V3((.0+.012*q,.0,0)),.30-.05*q,-.42+.24*q,.13,50,t)
ANIM['e6']=e6
