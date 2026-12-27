# altitude chamber: people who feel great while their brain fades
world((.10,.12,.15),.5); sm('hullw',(.66,.68,.69),.38,nor='plastic_n',ns=4,nst=.3,grime=.15,gs=.6,coat=.2); sm('floorg',(.12,.13,.14),.7,grime=.3); em('strip',(1,.95,.88),5.); sm('board',(.30,.17,.07),.5); sm('blue',(.02,.10,.30),.4); sm('steelp',(.55,.57,.58),.35,1,grime=.2,gs=1)
p=P_(); p.rbox('floorg',(0,0,-.05),(7,9,.1),0,1); ZT=2.45
# back wall, ceiling, ribs
p.add([(x,1.75,z) for z in(0,ZT) for x in(-3.3,3.3)],[(0,1,3,2)],'hullw',False); N=24
V=[(x,1.75-.9*(1-math.cos(a)),ZT-.9+.9*math.sin(a)) for x in(-3.3,3.3) for a in np.linspace(0,pi/2,N)]; p.add(V,[(k,k+1,N+k+1,N+k) for k in range(N-1)],'hullw'); p.add([(-3.3,.85,ZT),(3.3,.85,ZT),(3.3,-1.7,ZT),(-3.3,-1.7,ZT)],[(0,1,2,3)],'hullw',False)
for x in(-2.7,-1.35,0,1.35,2.7): p.rbox('steelp',(x,1.70,1.0),(.07,.09,2.0),.015,2); p.tube('steelp',[(x,1.70-.9*(1-math.cos(a)),ZT-.95+.9*math.sin(a)) for a in np.linspace(0,pi/2,14)],.045,8); p.tube('steelp',[(x,.85,ZT-.05),(x,-1.7,ZT-.05)],.045,8)
for x in(-3.3,3.3): p.add([(x,1.75,0),(x,-1.7,0),(x,-1.7,ZT),(x,1.75,ZT)],[(0,1,2,3)],'hullw',False)
p.rbox('strip',(0,.35,ZT-.04),(5.6,.12,.03),.01,2); p.rbox('steelp',(0,1.42,.42),(5.4,.42,.05),.015,2); p.rbox('leather2',(0,1.42,.455),(5.3,.42,.05),.02,3); p.rbox('leather2',(0,1.62,.80),(5.3,.05,.42),.02,3)
for x in(-2.2,-1.1,0,1.1,2.2): p.rbox('steelp',(x,1.3,.21),(.05,.05,.42),.01,2)
p.tube('steelp',[(-3.2,1.64,1.32),(3.2,1.64,1.32)],.02,10); 
for x in(-1.8,-.6,.6,1.8): p.rbox('psudark',(x+.32,1.66,1.40),(.13,.07,.17),.012,2); p.lathe('steel',[(0,.02),(.03,.018),(.034,0)],20,Matrix.Translation((x+.32,1.62,1.42))@Matrix.Rotation(pi/2,4,'X'))
IN=ob(p.make('inside'))
# front wall seen from outside: white steel with thick round windows
p=P_(); WX=(-1.45,0,1.45); Wz=1.42; Wr=.36; Y=-1.75
def plate(x0,x1,z0,z1,cx,cz,r,n=64):
    V=[];F=[]
    for k in range(n):
        a=2*pi*(k+.5)/n; c,s_=math.cos(a),math.sin(a); m=min(((x1-cx) if c>0 else (cx-x0))/max(abs(c),1e-6),((z1-cz) if s_>0 else (cz-z0))/max(abs(s_),1e-6)); V+=[(cx+r*c,Y,cz+r*s_),(cx+m*c,Y,cz+m*s_)]
    for k in range(n): q=(k+1)%n; F.append((2*k,2*q,2*q+1,2*k+1))
    o=len(V); 
    for c in((x0,z0),(x1,z0),(x1,z1),(x0,z1)):
        a=math.atan2(c[1]-cz,c[0]-cx)%(2*pi); k=int(a/(2*pi)*n-.5)%n; V.append((c[0],Y,c[1])); F.append((2*k+1,2*((k+1)%n)+1,len(V)-1))
    p.add(V,F,'hullw',False)
E_=[-3.3,-.725,.725,3.3]
for i,x in enumerate(WX): plate(E_[i],E_[i+1],0,ZT+.3,x,Wz,Wr)
for x in WX:
    M_=Matrix.Translation((x,Y,Wz))@Matrix.Rotation(pi/2,4,'X'); p.lathe('steelp',[(Wr,-.10),(Wr,.05),(Wr+.03,.07),(Wr+.09,.07),(Wr+.11,.05),(Wr+.11,-.02)],64,M_)
    for k in range(16): a=2*pi*k/16; p.lathe('steel',[(0,.020),(.013,.018),(.014,0)],6,M_@Matrix.Translation(((Wr+.06)*math.cos(a),(Wr+.06)*math.sin(a),.068)))
for z in(.35,2.35): p.tube('steelp',[(-3.3,Y-.03,z),(3.3,Y-.03,z)],.05,10)
for x in(-.725,.725): p.rbox('steelp',(x,Y-.03,1.35),(.10,.08,2.7),.02,2)
OUT=ob(p.make('outside'))
A1=Pax('dad'); A2=Pax('aff'); A3=Pax('asm'); A4=Pax('ais'); IST=Pax('pil'); PEO=[A1,A2,A3,A4]; XS=(-.62,.02,.68,1.36); BY=1.20
IM=Mask((-1.7,1.6,2.2),.5); 
bm_=P_(); bm_.rbox('board',(0,0,0),(.23,.31,.006),.003,2).rbox('paper',(0,-.01,.0045),(.205,.27,.002),0,1).rbox('steel',(0,.135,.010),(.09,.03,.012),.004,2)
for k in range(6): bm_.rbox('psudark',(0,.075-.034*k,.0058),(.16,.004,.0006),0,1)
bm=bm_.make('board'); BD=[ob(bm) for _ in PEO]; pn=P_().tube('blue',[(0,0,-.07),(0,0,.055)],.0042,10).tube('steel',[(0,0,.055),(0,0,.070)],[.0042,.0008],10).make('pen'); PN=[ob(pn) for _ in PEO]
area((0,.3,2.3),(0,.6,0),1.0,70,(1,.95,.88),5.5); KF=area((-1.2,-1.0,2.0),(0,1.2,1.1),.9,26,(1,.94,.86)); FO=area((0,-4.5,2.6),(0,-1.7,1.2),2.5,0,(.85,.92,1)); fl_=area((0,.2,.3),(0,1.4,1.3),1.6,8,(.9,.95,1),3)
def ppl(t,wr=1.,sm_=(1,1,1,1),blk=0.,drop=99.,droop=0.):
    for i,(p,x) in enumerate(zip(PEO,XS)):
        dn=droop if i==0 else 0; c_=np.array([x+.02,BY-.30,.72]); w=.016*math.sin(7*t+i*2)*wr; tip=np.array([x-.02+w,BY-.36+.012*math.sin(11*t+i),.800-(.05*dn)]); g=smooth((t-drop)/.5) if i==0 else 0
        p.sit(t,(x,BY,0),lk=((.25,.05,-.2,-.3)[i]*(1-dn),.22*(1-.6*dn)+.35*dn),seed=30+i,lean=-.05+.05*dn,roll=.10*dn,seat=.47,R=tip+[-.045-.03*g,.055,.060-.05*g],L=c_+[.10,.03,.015],mor={'smile':sm_[i],'blink_':0,'worry':0},rp=(-1,.3,-.7)); 
        if dn: p.a.apply  # eyes handled below
        BD[i].location=c_; BD[i].rotation_euler=(.38,0,.05*(i-1)); y=t-drop
        if i==0 and y>0: PN[i].location=Vector(tip)+Vector((.01,-.05*y,.03-4.9*y*y)); PN[i].rotation_euler=(.6+5*y,.5-3*y,0)
        else: PN[i].location=Vector(tip)+Vector((-.012,.018,.045)); PN[i].rotation_euler=(pi+.55,.35,0)
def inst(t): 
    stand(IST.a,t,-1.45,1.05,0,.55,seed=4,arms='down',lk=(.25,.05),worry=0); IST.wear(IM,t)
def h1(t,x,u):
    IN.hide_render=False; OUT.hide_render=False; FO.data.energy=95; ppl(t); inst(t); view(Vector((-1.25+.55*u,-4.25+.55*u,1.55))+hand(t),(.02+.10*u,-1.0,1.36),36,None)
def h2(t,x,u):
    OUT.hide_render=True; FO.data.energy=0; ppl(t); inst(t); view(Vector((-.10+.12*u,-1.35+.25*u,1.45))+hand(t),(.28,BY,1.06),31,4)
BLK=A1.sit
def h3(t,x,u):   # still smiling, already gone
    OUT.hide_render=True; FO.data.energy=0; d=smooth((x-.5)/2.1); ppl(t,1-d,drop=98.55,droop=d); inst(t); view(Vector((-.98+.06*u,-.10+.10*u,1.28-.03*u))+hand(t,.7),(-.60,BY-.10,1.12-.05*u),40,2.8)
_sit=A1.sit
def _bl(t,*a,**k):
    d=smooth((t-97.7)/1.8); mm=k.get('mor',{}); mm={**mm,'squint':.0}; 
    if d>0: mm['blink']=max(blinkf(t,33),.55*d)
    k['mor']=mm; return _sit(t,*a,**k)
A1.sit=_bl; ANIM.update(h1=h1,h2=h2,h3=h3); EXPO=.35
