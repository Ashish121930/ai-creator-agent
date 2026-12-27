env('studio_small_03_1k',.8,1.0,*BG); EXPO=-.1; STU(.6); sm('sy',(.95,.60,.02),.35,coat=.4); W9=empty((0,0,1.1)); 
def tri(r,y0,y1,mt,rd=.05):
    A9=[(r*math.sin(a),r*math.cos(a)) for a in(0,2*pi/3,4*pi/3)]; V=[]
    for i,(x,z) in enumerate(A9): c=(x*(1-2*rd/r),z*(1-2*rd/r)); b=2*pi*i/3; V+=[(c[0]+rd*math.sin(b+k),c[1]+rd*math.cos(b+k)) for k in np.linspace(-pi/3,pi/3,10)]
    n=len(V); return [(x,y,z) for y in(y0,y1) for x,z in V],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(k,n+k,n+(k+1)%n,(k+1)%n) for k in range(n)],mt,False
p=P_(); p.add(*tri(.46,-.02,.03,'blk',.06)); p.add(*tri(.405,-.035,.0,'sy',.045)); p.tube('blk',[(0,-.04,.17),(0,-.04,-.05)],[.045,.026],24); ball_(p,'blk',(0,-.03,-.135),.036); ob(p.make('sign'),par=W9)
Q=empty((0,0,1.1)); p=P_()
def gear(p,c,R,n,mt): V=[(R*(1 if k%4<2 else .82)*math.cos(2*pi*k/(4*n)),R*(1 if k%4<2 else .82)*math.sin(2*pi*k/(4*n))) for k in range(4*n)]; m=len(V); p.add([(c[0]+a,c[1]+y,c[2]+b) for y in(-.04,.04) for a,b in V],[tuple(range(m)),tuple(range(2*m-1,m-1,-1))]+[(k,m+k,m+(k+1)%m,(k+1)%m) for k in range(m)],mt,False)
bk=Matrix.Translation((0,0,0)); KY=empty((0,0,1.12)); p=P_(); p.rbox('spst',(0,0,0),(.42,.22,.36),.05,4); p.rbox('bras',(0,-.115,-.02),(.13,.012,.16),.02,3); ob(p.make('lockb'),par=KY); SH9=empty((0,0,.18),par=KY); p=P_(); p.tube('spst',[(-.13,0,-.05),(-.13,0,.10)]+[(-.13*math.cos(a),0,.10+.13*math.sin(a)) for a in np.linspace(.2,pi-.2,14)]+[(.13,0,.10),(.13,0,-.05)],.032,20); ob(p.make('shk'),par=SH9); QM=text3('?','arr',.62,.045,None,(0,-.0,1.72),(pi/2,0,0))
def e5(t,x,u): hide([KY,QM]); hide([W9],False); s=max(.01,min(1.1,bump(t,46.9,11,8))); W9.scale=(s,)*3; W9.rotation_euler=(0,0,.28*math.sin((t-46.9)*2.2)*math.exp(-.6*x)); view(V3((0,-2.6+.15*u,1.15))+hand(t,2),V3((0,0,1.12)),44)
ANIM['e5']=e5
def f2(t,x,u): hide([W9]); hide([KY,QM],False); KY.rotation_euler=(0,.06*math.sin(t*9)*math.exp(-1.5*x),-.5+.9*smooth(u)); KY.scale=(min(1.05,.6+.4*bump(t,56.0,9,7)),)*3; SH9.location=(0,0,.18+.02*abs(math.sin(t*5))); s=max(.01,min(1.1,bump(t,56.45,10,7))); QM.scale=(s,)*3; view(V3((0,-3.0+.2*u,1.38))+hand(t,2),V3((0,0,1.32)),42)
ANIM['f2']=f2
