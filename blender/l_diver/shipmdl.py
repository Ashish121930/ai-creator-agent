def ship_(par=None):
    """a dive support vessel, bow toward +x, 100 m long, waterline at z=0"""
    e=empty(par=par); p=P_(); n=40; V=[];F=[]; XS=L_(-50,52,n)
    def hw(x): return 10.5*min(1,((52-x)/26)**.62 if x>26 else 1)*(1 if x>-46 else .96)
    Z=[(-6,.72),(-3,.94),(0,1.),(4.5,1.02),(8,1.05)]
    for x in XS:
        sh=max(0,(x-30)/22)**1.6*4.
        for s in(-1,1):
            for z,k in(Z if s<0 else Z[::-1]): f=1-(1-(z+6)/14)*max(0,(x-26)/26)*.75; V.append((float(x-(0 if z>0 else max(0,(x-40)/12)*3*(-z/6))),s*hw(x)*k*f,z+sh*(z>5)))
    m=10; fcs=lambda lo:[(i*m+k,(i+1)*m+k,(i+1)*m+k+1,i*m+k+1) for i in range(n-1) for k in range(m-1) if (k in(0,1,7,8))==lo]
    p.add(V,fcs(True)+[(i*m+9,(i+1)*m+9,(i+1)*m,i*m) for i in range(n-1)],'hred'); p.add(V,[f for f in fcs(False) if f[0]%m!=4],'hblu'); p.add(V,[(i*m+4,(i+1)*m+4,(i+1)*m+5,i*m+5) for i in range(n-1)],'deck',False); p.add(V,[tuple(range(m-1,-1,-1)),tuple((n-1)*m+k for k in range(m))],'hblu',False)
    for i,(x0,x1,w,z0,z1) in enumerate(((12,42,17,8,12),(14,40,16,12,15.4),(17,38,15,15.4,18.6),(21,37,17.5,18.6,22.))): p.rbox('swh',((x0+x1)/2,0,(z0+z1)/2),(x1-x0,w,z1-z0-.15),.25,2)
    for z,x0,x1,w in((10.2,13,41,17.05),(13.8,15,39,16.05),(17.1,18,37,15.05)): [p.rbox('swn',(x,s*w/2,z),(.9,.06,.9),.02,1) for s in(-1,1) for x in np.arange(x0+1.5,x1-1,2.4)]
    [p.rbox('swn',(29,s*8.78,20.6),(15.2,.06,1.3),.02,1) for s in(-1,1)]; p.rbox('swn',(37.03,0,20.6),(.06,16.6,1.3),.02,1); p.rbox('swn',(20.97,0,20.6),(.06,16.6,1.2),.02,1)
    p.lathe('hel',[(0,25.2),(9,25.2),(9,25.7),(0,25.7)],8,Matrix.Translation((41,0,0))); [p.tube('swh',[(41+dx,dy,25.2),(38,dy*.8,18)],.25,8) for dx in(-4,4) for dy in(-5,5)]; p.lathe('pntw',[(4.4,25.72),(5.0,25.72)],40,Matrix.Translation((41,0,0)))
    p.tube('swh',[(27,0,22),(27,0,33)],.35,10); [p.rbox('swh',(27,0,z),(.3,6-1.2*i,.25),.05,1) for i,z in enumerate((25.5,28,30.5))]; p.lathe('swh',[(0,0),(1.4,.3),(1.4,1.6),(0,2.6)],20,Matrix.Translation((32,4,22))); p.lathe('swh',[(0,0),(1.1,.3),(1.1,1.4),(0,2.2)],20,Matrix.Translation((32,-4.5,22))); p.cushion('hblu',(19,0,24.),(3.2,5,4.5),.5,None,0,6)
    # crane, chambers under deck house, moonpool tower
    p.lathe('cry',[(1.6,8),(1.6,15),(2.2,15.3),(2.2,16.4),(0,16.6)],24,Matrix.Translation((-28,7,0))); p.rbox('cry',(-28,7,18),(4.4,3.6,3.4),.3,2); p.tube('cry',[(-28,7,18.5),(-12,2.5,33)],.62,12); p.tube('cry',[(-12,2.5,33),(-4.5,.5,28)],.45,12); p.tube('blk',[(-4.5,.5,28),(-4.5,.5,20)],.08,6)
    [p.rbox('cry',(-3+dx,dy,14),(.7,.7,12),.1,1) for dx in(-3.5,3.5) for dy in(-3.5,3.5)]; [p.rbox('cry',(-3,dy,20),(7.7,.7,.7),.1,1) for dy in(-3.5,3.5)]; [p.rbox('cry',(-3+dx,0,20),(.7,7.7,.7),.1,1) for dx in(-3.5,3.5)]
    [p.lathe('swh',[(0,-5.),(1.4,-4.4),(1.4,4.4),(0,5.)],24,Matrix.Translation((-16,dy,9.7))@Matrix.Rotation(pi/2,4,'Y')) for dy in(-3.4,0.2)]; [p.rbox('hel',(-38+4*i,-5.5,9.2),(3.,2.4,2.4),.08,1) for i in range(3)]; [p.tube('swh',[(x,s*10.6,8),(x,s*10.6,9.2)],.05,6) for s in(-1,1) for x in np.arange(-48,12,3)]; [p.tube('swh',[(-48,s*10.6,z),(12,s*10.6,z)],.05,6) for s in(-1,1) for z in(8.6,9.2)]
    ob(p.make('ship'),par=e); return e
sm('hred',(.42,.035,.02),.45,grime=.2,gs=.05); sm('hblu',(.02,.075,.22),.38,coat=.3,grime=.12,gs=.05); sm('deck',(.10,.20,.14),.7,grime=.3,gs=.1); sm('swh',(.78,.79,.78),.35,coat=.3); sm('swn',(.02,.035,.05),.1,coat=1.); sm('hel',(.13,.15,.16),.7); sm('pntw',(.75,.75,.73),.6); sm('cry',(.90,.52,.02),.4,coat=.3)
