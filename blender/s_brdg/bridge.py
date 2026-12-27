"""the Brooklyn Bridge, simplified: two pointed arches per tower, four cables, stays"""
def arch(p,x,w,z0,zs,zt,y=30): 
    pr=[(x-w/2,z0),(x+w/2,z0),(x+w/2,zs)]; n=10; R=((w/2)**2+(zt-zs)**2)/(w); 
    for i in range(1,n+1): a=i/n; z=zs+(zt-zs)*math.sin(a*pi/2); pr.append((x+w/2*(1-a**1.6),z))
    for i in range(n-1,-1,-1): a=i/n; z=zs+(zt-zs)*math.sin(a*pi/2); pr.append((x-w/2*(1-a**1.6),z))
    m=len(pr); p.add([(a,q,b) for q in(-y/2,y/2) for a,b in pr],[tuple(range(m)),tuple(range(2*m-1,m-1,-1))]+[(k,m+k,m+(k+1)%m,(k+1)%m) for k in range(m)],'ston',False); return p
def tower(y=0.,par=None):
    s=Sol(['ston','ston2','ston']); s.add(P_().rbox('ston',(0,0,16),(41,17,36),.0,1),0); s.add(P_().rbox('ston',(0,0,54),(38,14.5,42),.0,1),0); s.add(P_().rbox('ston',(0,0,77),(41,17,4),.0,1),1); s.add(P_().rbox('ston',(0,0,80.5),(36,13,4),0,1),0)
    for x in(-9.2,9.2): s.sub(arch(P_(),x,10.3,36.6,58,70),1)
    for x in(-19.2,0,19.2): s.add(P_().rbox('ston',(x,0,54),(2.4,17.5,40),.0,1),1)
    o=s.done(par,.4); o.location=(0,y,0); return o
TY=(-243,243); DZ=37.
def cable_z(y):
    a=abs(y); return 43+(80-43)*(a/243)**2 if a<=243 else 80-(80-30)*((a-243)/285)**.92
def bridge(par=None):
    [tower(y,par) for y in TY]; p=P_(); p.rbox('iron',(0,0,DZ-1.2),(26,1100,1.6),.1,1); p.rbox('tim1',(0,0,DZ+2.6),(4.4,1100,.35),.02,1); [p.rbox('iron',(x,0,DZ+1.6),(.5,1100,4.6),.05,1) for x in(-12.6,-3.4,3.4,12.6)]
    for x in(-12.6,-3.4,3.4,12.6): Y=np.linspace(-528,528,150); p.tube('spst',[(x,float(y),cable_z(y)) for y in Y],.42,8)
    for x in(-12.6,3.4,-3.4,12.6): [p.tube('spst',[(x,float(y),DZ),(x,float(y),cable_z(y))],.11,4,False) for y in np.arange(-515,516,9.) if cable_z(y)>DZ+1]
    for x in(-12.6,12.6):
        for ty in TY: [p.tube('spst',[(x,ty,79),(x,ty+d,DZ)],.09,4,False) for d in list(range(-130,0,14))+list(range(14,131,14))]
    return ob(p.make('deck'),par=par)
def city(p,r,sx,n=190,h0=8,h1=26):
    for i in range(n): x=sx*r.uniform(0,1); y=r.uniform(-620,620); 
