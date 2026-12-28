"""tenement roofs on a hot night"""
sky((.012,.022,.065),(.10,.085,.12),.10,'dikhololo_night_1k'); EXPO=1.0; MN=bpy.data.lights.new('moon','SUN'); MN.energy=1.05; MN.color=(.62,.76,1.); MN.angle=.02; mo=ob(MN); mo.rotation_euler=(.75,.25,.6); area((-4,-5,3.2),(0,1,.3),1.6,90,(1,.66,.36)); area((4,4.5,3.),(0,1,.3),1.6,46,(.45,.62,1)); sm('tar9',(.075,.070,.068),.85,nor='carpet_n',ns=.8,nst=.5,grime=.35,gs=.4); sm('tank',(.20,.115,.062),.8,nor='brushed_n',ns=1.4,nst=.5); sm('far1',(.115,.070,.062),.9); sm('far2',(.085,.068,.072),.9); em('fwin',(1,.55,.18),1.6); em('moonm',(.92,.95,1.),2.4); em('strm',(.8,.88,1.),1.6); FC=(.07,.065,.095)
r=random.Random(7); p=P_(); 
def roof(p,x,y,w,d,z=0.,par_=True):
    p.rbox('tar9',(x,y,z-.1),(w,d,.2),0,1)
    if par_: [p.rbox('brk1',(x+sx*(w/2-.12),y,z+.30),(.24,d,.70),.01,1) for sx in(-1,1)]; [p.rbox('brk1',(x,y+sy*(d/2-.12),z+.30),(w,.24,.70),.01,1) for sy in(-1,1)]; [p.rbox('limes',(x+sx*(w/2-.12),y,z+.68),(.32,d+.1,.08),.012,1) for sx in(-1,1)]; [p.rbox('limes',(x,y+sy*(d/2-.12),z+.68),(w+.1,.32,.08),.012,1) for sy in(-1,1)]
def chim(p,x,y,z=0,h=1.7): p.rbox('brk3',(x,y,z+h/2),(.8,.6,h),.01,1); p.rbox('limes',(x,y,z+h),(.95,.75,.12),.012,1); [p.lathe('brk2',[(.11,0),(.10,.35),(.07,.35)],16,Matrix.Translation((x+dx,y,z+h))) for dx in(-.2,.2)]
def tank(p,x,y,z=0,s=1.): p.lathe('tank',[(0,2.2*s),(1.35*s,2.2*s),(1.30*s,4.6*s),(0,4.6*s)],36,Matrix.Translation((x,y,z))); p.lathe('tank',[(1.45*s,4.55*s),(0,5.7*s)],36,Matrix.Translation((x,y,z)),sharp=True); [p.lathe('iron',[(1.36*s,h*s),(1.37*s,h*s+.06),(1.355*s,h*s+.12)],36,Matrix.Translation((x,y,z))) for h in(2.4,3.1,3.8,4.3)]; [p.tube('iron',[(x+sx*.95*s,y+sy*.95*s,z),(x+sx*.85*s,y+sy*.85*s,z+2.2*s)],.07*s,8) for sx in(-1,1) for sy in(-1,1)]
roof(p,0,1.2,11.5,9.6); chim(p,-4.3,4.6); chim(p,4.4,4.3,0,1.9); p.rbox('wodm',(3.6,-1.9,1.05),(1.7,1.5,2.1),.02,1); p.rbox('wodd',(2.73,-1.9,1.),(.06,.9,1.85),.02,1); p.rbox('tar9',(3.6,-1.9,2.16),(1.95,1.75,.12),.02,1)
for x,y,w,d,z in((12.4,1.5,11.5,10,-.9),(-12.4,1.0,11.5,10,.0),(0,12.5,12,10,-1.6),(13,13,11.5,10,.6),(-12.6,13,11.5,10,-1.0)): roof(p,x,y,w,d,z); chim(p,x-3,y+2,z)
tank(p,8.6,14.2,.6,1.); tank(p,-9.4,15.5,-1.0,.9)
for i in range(330):
    a=r.uniform(-1.2,1.2); d=r.uniform(26,240); x=d*math.sin(a)*1.3; y=8+d*math.cos(a); h=r.uniform(-4.5,1.5)+(r.random()<.10)*r.uniform(2,6); w=r.uniform(7,13); dd=r.uniform(8,14); p.rbox('far1' if i%2 else 'far2',(x,y,h-10),(w,dd,20),0,1); p.rbox('far2',(x+1.5,y,h+.6),(.9,.9,1.4),0,1); d<110 and [p.rbox('fwin',(x-w/2+1+1.6*k,y-dd/2-.04,h-1.6-3*f),(.75,.06,1.3),0,1) for k in range(int((w-1)/1.6)) for f in range(3) if r.random()<.22]
    if i%17==0: tank(p,x,y,h,.8)
[p.rbox('far1',(sx*r.uniform(24,34),-6+6*k,-11+r.uniform(-2,2)),(9,6,20),0,1) for k in range(5) for sx in(-1,1)]; ball_(p,'moonm',(95,260,92),7,24); [ball_(p,'strm',(300*math.sin(a),600,60+260*b),.55,6) for a,b in [(r.uniform(-.7,.7),r.random()) for _ in range(110)]]; [p.tube('wodd',[(x,3.9,0),(x,3.9,2.2)],.05,8) for x in(-3.2,2.6)]; p.tube('lin9',[(-3.2+5.8*k/20,3.9,2.1-.18*(1-((k-10)/10)**2)) for k in range(21)],.008,5); ob(p.make('roofs')); fogify(['far1','far2','brk1','brk3','tar9','tank'],24,230,FC,.78)
SHT=[]
for x,w,mt in((-2.3,1.3,'lin9'),(-.6,1.5,'blu9'),(1.2,1.2,'lin9')): o=ob(bpy.data.meshes.new('sheet')); SHT.append((o,x,w,mt))
def sheets(t):
    for o,x,w,mt in SHT:
        n,m=18,14; V=[]; 
        for j in range(m+1):
            for i in range(n+1): u=i/n; v=j/m; X=x-w/2+w*u; V.append((X,3.9+v*.10*math.sin(t*1.4+x+u*5)+.05*v*math.sin(u*12+x),2.1-.18*(1-(X+.3)**2/8.4)-1.25*v))
        p=P_(); p.add(V,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(m) for i in range(n)],mt); old=o.data; o.data=p.make('sh'); bpy.data.meshes.remove(old)
BRL=[]; people.kit.R.seed(4); FAM=NEED&{'a1','a3','g1','g3','b6'}
def bed(x,y,rz,who,sc=1.,z=.02): L=[]; o=sleeper(x,y,z,rz,sc,True,who,breathe=L,sub=1 if abs(x)<2.4 and y<2.6 else 0); BRL.append((L,random.Random(int(x*50+y*9)).random())); return o
for x,y,rz,w,sc in((-1.62,1.0,.04,'man0',1.),(-.58,1.04,-.03,'wom0',1.),(.30,1.12,.05,'kid1',.7),(1.06,1.10,-.04,'kid0',.7)): bed(x,y,rz,w,sc)
if not NEED<={'b6'}:
    for x,y,rz,w,sc in((-3.7,1.6,.12,'man1',1.),(2.35,2.55,-.35,'wom1',1.),(-4.4,-1.5,.1,'man2',1.),(12.,.2,.2,'man3',1.),(10.6,1.4,-.1,'wom0',1.),(13.6,1.2,.1,'kid2',.7),(-10.5,.4,.1,'man1',1.),(-12.2,.9,-.1,'wom1',1.),(-1.6,10.8,.1,'man2',1.),(.1,11.2,-.1,'wom0',1.),(1.6,10.9,.05,'kid0',.7)): bed(x,y,rz,w,sc,.02+(-.9 if x>9 else 0)+(-1.6 if y>9 else 0))
W1=Man('father',None,True) if 'b6' in NEED else None; W2=Man('mother',None,True) if 'b6' in NEED else None; ROL=spiral() if W1 else None
def base(t):
    W1 and (W1.show(False),W2.show(False),hide([ROL])); sheets(t); [breath(L,t,ph) for L,ph in BRL]
def a1(t,x,u): base(t); q=smooth(u); cu((-1.5+1.2*q,-3.6-.3*q,1.75+.75*q),(-.25,1.2,.18+.05*q),33,t,3)
ANIM['a1']=a1
def a3(t,x,u): base(t); q=smooth(u); cu((1.2-1.8*q,-6.2-1.2*q,2.6+1.7*q),(.2+.4*q,6.,.4+.5*q),28,t,4)
ANIM['a3']=a3
def b6(t,x,u):
    base(t); W1.show(True); W2.show(True); hide([ROL],False); W1.walk('07_01',t-59+.4,-2.9,-3.7,.0,pi,carry='bundle',speed=.8,lk=(.1,0)); c,h=W1.a.bund; ROL.matrix_world=Matrix.Translation(Vector(c))@Matrix.Rotation(h,4,'Z'); W2.walk('07_04' ,t-59+.9,-4.1,-4.4,.0,pi,speed=.8,lk=(-.1,0)); q=smooth(u); cu((.9-.5*q,-5.6+.5*q,1.6),(-2.0+.2*q,-.6+.5*q,.95),28,t,3)
ANIM['b6']=b6
def g1(t,x,u): base(t); q=smooth(u); cu((.9-.5*q,-2.2-.2*q,1.25+.1*q),(-.2,1.3,.25),36,t,2)
ANIM['g1']=g1
def g3(t,x,u): base(t); q=smooth(u); cu((-.6,-3.2-1.6*q,2.2+1.6*q),(-.2,1.7+1.*q,.1),32,t,3)
ANIM['g3']=g3
