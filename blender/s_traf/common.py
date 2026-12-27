LS=.92   # half size of the wire loop
sm('blk',(.02,.02,.022),.42); sm('rub',(.012,.012,.013),.6); sm('spst',(.80,.81,.83),.28,1); sm('camw',(.72,.73,.75),.35,coat=.3); sm('lens',(.01,.012,.03),.04,coat=1)
sm('asph',(.050,.052,.056),.62,nor='carpet_n',ns=1.6,nst=.7,grime=.35,gs=.35); sm('seal',(.006,.006,.007),.18,coat=.5); sm('paintw',(.74,.74,.71),.6,grime=.35,gs=1.5); sm('gravel',(.15,.13,.115),.95,nor='carpet_n',ns=.9,nst=1.,grime=.4,gs=2); sm('soil',(.17,.095,.05),1.,nor='carpet_n',ns=.5,nst=1.,grime=.45,gs=1); sm('wirer',(.85,.05,.01),.35,coat=.3,emit=(1,.10,.01,.25)); sm('housing',(.80,.52,.02),.4,coat=.2); sm('polm',(.30,.31,.32),.4,.6); sm('conc',(.40,.40,.385),.85,grime=.25,gs=.6)
em('lred',(1,.02,.01),0.); em('lyel',(1,.55,.02),0.); em('lgrn',(.02,1,.28),0.); sm('loff_r',(.10,.008,.006),.2,coat=1); sm('loff_y',(.12,.07,.008),.2,coat=1); sm('loff_g',(.008,.09,.035),.2,coat=1); em('glow',(1,.72,.05),2.)
def signal(p,x,y,z,k=1.):
    """three-lens head facing +y"""
    p.rbox('housing',(x,y,z),(.36*k,.24*k,1.08*k),.03*k,3); p.rbox('blk',(x,y-.02*k,z),(.62*k,.02*k,1.34*k),.06*k,4); q=Matrix.Rotation(-pi/2,4,'X')
    for i,(a,b) in enumerate((('lred','loff_r'),('lyel','loff_y'),('lgrn','loff_g'))):
        c=(x,y+.125*k,z+(.34-.34*i)*k); p.lathe(b,[(0,.030*k),(.08*k,.024*k),(.140*k,0)],36,Matrix.Translation(c)@q); p.lathe(a,[(0,.032*k),(.08*k,.026*k),(.136*k,.004*k)],36,Matrix.Translation((c[0],c[1]+.001,c[2]))@q); V=[];F=[]; n=24
        for j,l in enumerate((0,.24*k)):
            for m in range(n+1): an=pi*(-.12+1.24*m/n); V.append((c[0]+.152*k*math.cos(an),c[1]+l,c[2]+.152*k*math.sin(an)))
        p.add(V,[(m,m+1,n+2+m,n+1+m) for m in range(n)],'blk')
def lamp(c):
    """0 off 1 red 2 yellow 3 green"""
    for i,(m,s) in enumerate((('lred',2.6),('lyel',2.4),('lgrn',2.0))): setem(MT[m],s if c==i+1 else 0.)
def lerpw(a,b,u): return a+(b-a)*u
