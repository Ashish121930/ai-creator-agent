sm('crst',(.62,.30,.085),.7,nor='leather_n',ns=5,nst=.7,grime=.5,gs=6); sm('chz',(.95,.62,.16),.35,nor='leather_n',ns=4,nst=.35,coat=.35,grime=.35,gs=7); sm('sauce',(.55,.05,.015),.4,coat=.4); sm('pep',(.56,.045,.022),.38,nor='leather_n',ns=20,nst=.3,coat=.4); sm('basil',(.05,.20,.03),.5); sm('oliv',(.03,.025,.03),.3,coat=.5); sm('card',(.56,.38,.22),.85,nor='carpet_n',ns=3,nst=.2); sm('cardw',(.80,.77,.70),.8); sm('prnt',(.62,.03,.02),.6)
def pizza_(par=None,R=.165):
    e=empty(par=par); p=P_(); r=random.Random(5); a_=np.linspace(0,2*pi,61); p.lathe('crst',[(0,0),(R*.98,0),(R*1.03,.010),(R,.024),(R*.93,.028),(R*.88,.018),(R*.86,.014)],72); p.lathe('sauce',[(R*.89,.0165),(R*.80,.0175),(0,.0175)],64); V=[(0,0,.0205)];F=[]; M9=7
    for j in range(1,M9+1):
        for k in range(60): a=a_[k]; q=R*.84*j/M9*(1+.035*math.sin(5*a+1)+.03*math.sin(9*a+2)*(j==M9)); V.append((q*math.cos(a),q*math.sin(a),.0205+.0012*math.sin(8*q/R*3+a*4)-(.004 if j==M9 else 0)))
    F=[(0,1+k,1+(k+1)%60) for k in range(60)]+[(1+(j-1)*60+k,1+j*60+k,1+j*60+(k+1)%60,1+(j-1)*60+(k+1)%60) for j in range(1,M9) for k in range(60)]; p.add(V,F,'chz'); PT=[]
    for _ in range(900):
        q=R*.72*math.sqrt(r.random()); a=r.uniform(0,2*pi); c=(q*math.cos(a),q*math.sin(a))
        if all(math.hypot(c[0]-d[0],c[1]-d[1])>.043 for d in PT): PT.append(c)
    for c in PT: p.lathe('pep',[(.0195,.0),(.0205,.0030),(.0185,.0042),(.015,.0030),(0,.0024)],28,Matrix.Translation((*c,.0215))@Matrix.Rotation(r.uniform(-.06,.06),4,'X'))
    for _ in range(26): q=R*.76*math.sqrt(r.random()); a=r.uniform(0,2*pi); p.cushion('basil',(q*math.cos(a),q*math.sin(a),.0245),(.016,.008,.0025),.001,Matrix.Rotation(r.uniform(0,6),3,'Z'),.0006,6)
    for _ in range(16): q=R*.76*math.sqrt(r.random()); a=r.uniform(0,2*pi); p.tube('oliv',[(q*math.cos(a)+.0058*math.cos(k),q*math.sin(a)+.0058*math.sin(k),.0245) for k in np.linspace(0,2*pi,18)],.0024,8,False)
    for k in range(4): p.rbox('sauce',(0,0,.0212),(R*1.72,.0012,.002),0,1,Matrix.Rotation(k*pi/4,3,'Z'))
    ob(p.make('pizza'),par=e); return e
def box_(par=None,W=.38):
    e=empty(par=par); p=P_(); p.rbox('card',(0,0,.003),(W,W,.005),.001,1); [p.rbox('card',(s*W/2,0,.023),(.004,W,.045),.001,1) for s in(-1,1)]; [p.rbox('card',(0,s*W/2,.023),(W,.004,.045),.001,1) for s in(-1,1)]; ob(p.make('bx'),par=e); L=empty((0,W/2,.046),par=e); p=P_(); p.rbox('card',(0,-W/2,.002),(W+.006,W+.006,.004),.001,1); p.rbox('cardw',(0,-W/2,.0048),(W-.004,W-.004,.0016),0,1); p.rbox('card',(0,-W-.001,-.018),(W,.004,.040),.001,1); [p.rbox('card',(s*(W/2+.001),-W/2,-.018),(.004,W,.040),.001,1) for s in(-1,1)]; ob(p.make('lid'),par=L); text3('PIZZA','prnt',.075,.0004,L,(0,-W/2-.055,.0060)); p=P_(); p.tube('prnt',[(.075*math.cos(a),-W/2+.07+.075*math.sin(a),.0060) for a in np.linspace(0,2*pi,40)],.0022,6,False); [ball_(p,'prnt',(.045*math.cos(a),-W/2+.07+.045*math.sin(a),.004),.011,10) for a in(.4,2.4,4.5)]; ob(p.make('ld'),par=L); return e,L
