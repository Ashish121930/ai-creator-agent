"""under the pool, and a friend yelling from the deck; cut at the front"""
env('spruit_sunrise_1k',.8,2.,(.10,.36,.80),(.72,.86,.94)); EXPO=-.2; os.environ['TMB']='36'; SUN=bpy.data.lights.new('sun','SUN'); SUN.energy=2.8; SUN.color=(1,.94,.84); SUN.angle=.012; so=ob(SUN); so.rotation_euler=(.70,.25,-.5)
sm('ptil',(.42,.72,.80),.25,nor='brick_n',ns=2.4,nst=.3,coat=.4); sm('deckk',(.62,.58,.50),.85,nor='brick_n',ns=1.2,nst=.35); sm('pwat',(.02,.42,.62),.03,alpha=.42,coat=1.,emit=(.01,.32,.46,.22)); sm('hedg',(.04,.12,.03),.95,nor='carpet_n',ns=2,nst=.8); sm('chr',(.80,.80,.78),.4); em('swv',(1,.82,.12),1.8); sm('trnk',(.80,.12,.04),.7); em('bubp',(.85,.97,1.),1.2)
p=P_(); p.rbox('ptil',(0,2.6,-1.6),(9,.12,3.2),0,1); p.rbox('ptil',(-.75,1.3,-3.5),(7.5,2.7,2.1),0,1); p.rbox('ptil',(3.0,1.3,-1.25),(.14,2.7,2.5),0,1); p.rbox('deckk',(5.68,1.3,-.06),(5.2,2.7,.16),0,1); p.rbox('deckk',(0,5.6,-.06),(16,5.9,.16),0,1); p.rbox('deckk',(5.68,1.3,-2.4),(5.2,2.7,4.5),0,1); [p.rbox('hedg',(x,8.6,.7),(1.96,1.2,1.7),.2,2) for x in range(-8,9,2)]; p.tube('spst',resample([(2.3,2.35,-1.2),(2.3,2.35,.55),(2.75,2.35,.85),(3.2,2.35,.55),(3.2,2.35,.0)],[1]*5,40)[0],.03,12); p.rbox('chr',(5.8,4.9,.34),(.75,1.8,.08),.03,2); p.rbox('chr',(5.8,5.95,.62),(.75,.08,.72),.03,2,Matrix.Rotation(-.5,3,'X')); ob(p.make('pool'))
W=ob(bpy.data.meshes.new('wt')); NX=90; xs=L_(-4.4,2.93,NX); ys=L_(0.,2.54,14)
def hz(x,y,t): return -.20+.018*np.sin(2.2*x+t*2)+.012*np.sin(3.7*y+1.3*x+t*2.7)+.008*np.sin(6*x-t*3.4)
def water(t):
    X,Y=np.meshgrid(xs,ys); Z=hz(X,Y,t); n=NX; V=[(float(a),float(b),float(c)) for a,b,c in zip(X.ravel(),Y.ravel(),Z.ravel())]; F=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(13) for i in range(n-1)]; b=len(V); V+=[(float(a),0.,-2.43) for a in xs]; F+=[(b+i,b+i+1,i+1,i) for i in range(n-1)]; p=P_(); p.add(V,F,'pwat'); old=W.data; W.data=p.make('wt'); bpy.data.meshes.remove(old)
M=Pax('teen'); FRD=Pax('ais'); NS=26; WV=[ob(bpy.data.meshes.new('w')) for _ in range(9)]; BB=Dots('bubp',.020,90,2); bq=np.random.default_rng(3).uniform(0,1,(90,4)); 
sw=[p[0] for n,p in M.a.parts.items() if 'suit' in n]
def arcw(o,c,r,a0,a1,th,k,mt='swv',zmax=None,zmin=None):
    hide([o],k<.03 or r<.05); 
    if k<.03 or r<.05: return
    P=[(c[0]+r*math.cos(a),c[1],c[2]+r*math.sin(a)) for a in L_(a0,a1,NS)]; P=[q for q in P if(zmax is None or q[2]<zmax)and(zmin is None or q[2]>zmin)]; p=P_(); len(P)>2 and p.tube(mt,P,[th*k*(.4+.6*math.sin(pi*i/(len(P)-1))) for i in range(len(P))],8); old=o.data; o.data=p.make('w') if len(P)>2 else bpy.data.meshes.new('w'); bpy.data.meshes.remove(old)
def scene(t,yell):
    water(t); swim(M.a and M,t,(-.55,1.05,-1.15+.05*math.sin(t*1.1)),.35,.25,legs=.35,L=np.array([-.05,.75,-.95+.06*math.sin(t*2)]),R=np.array([-1.05,.75,-.95+.06*math.sin(t*2+1)]),lk=(-.35,-.35),mor={'open':.05}); hd=np.array(M.a.Pw[M.a.I['Head']]); f=(bq[:,0]+t*.35)%1; P=np.stack([hd[0]+.25*(bq[:,1]-.5)*(.4+f),hd[1]-.10+.2*(bq[:,2]-.5),hd[2]+.12+(-.30-hd[2])*f],1); BB.set(P); s=.55*yell+.25*yell*abs(math.sin(t*7)); act(FRD.a,t,(3.55,1.15,.02),-pi/2+.15,L=np.array([3.02,.95,1.36]),R=np.array([3.02,1.36,1.36]),lean=.22,lk=(0,.15),seed=3,mor={'open':s}); return hd
MO=np.array([2.95,1.05,1.28])
def snd(t,on,bounce=1.):
    for i in range(9):
        o=WV[i]
        if i<4: f=((t*.55+i/4)%1); arcw(o,MO,.25+3.2*f,pi*1.02,pi*1.62,.030,on*(1-.75*f),zmin=-.16)
        elif i<7: f=((t*.55+(i-4)/3)%1); c=(MO[0],MO[1],-.40-MO[2]); arcw(o,(1.2,1.05,-1.9),1.75+1.9*f,pi*.42,pi*.78,.024,on*bounce*(1-f),zmin=-.10)
        else: f=((t*.55+(i-7)/2)%1); arcw(o,(1.0,1.05,.6),.9+1.5*f,pi*1.10,pi*1.42,.010,on*(1-f)*.8,zmax=-.24)
def e1(t,x,u): y=smooth((t-111.2)/.4); scene(t,y); snd(t,y*smooth((t-111.5)/.4),0); q=smooth(u); cu((.2+.5*q,-7.4+.4*q,.45),(.9+.2*q,1.0,-.22),30,t,3)
ANIM['e1']=e1
def e2(t,x,u): scene(t,1.); snd(t,1.,1.); q=smooth(u); cu((.7,-6.6+.5*q,.30),(1.05,1.0,-.18),31,t,3)
ANIM['e2']=e2
