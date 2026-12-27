# night over the city: the jet climbs away
W_=world((.010,.016,.034),.9); em('win',(1,.80,.52),5.); em('navr',(1,.03,.02),60); em('navg',(.05,1,.25),60); em('strobe',(1,1,1),0); em('land',(1,.95,.85),30)
def jet():
    p=P_(); R0=1.88; prof=[(-21,0,.0),(-20.9,.28,-.10),(-20.5,.66,-.14),(-19.7,1.10,-.12),(-18.6,1.48,-.06),(-17.0,1.76,0),(-15.2,1.88,0),(8,1.88,0),(11.5,1.72,.13),(14.5,1.36,.40),(17.5,.86,.80),(19.8,.40,1.12),(20.6,.12,1.24)]; sg=64; V=[];F=[]
    for y,r_,dz in prof: V+=[(r_*math.sin(2*pi*k/sg),y,dz+r_*1.03*math.cos(2*pi*k/sg)) for k in range(sg)]
    top=[];bot=[]
    for i in range(len(prof)-1):
        for k in range(sg): f=(i*sg+k,i*sg+(k+1)%sg,(i+1)*sg+(k+1)%sg,(i+1)*sg+k); (bot if sg*.335<k+.5<sg*.665 else top).append(f)
    p.add(V,top,'skinout'); p.add(V,bot,'navy')
    def foil(P0,P1,c0,c1,t0,t1,mt,n=20,vert=False):
        ring=[]; 
        for (P,c_,th) in((P0,c0,t0),(P1,c1,t1)):
            R_=[]
            for k in range(n): a=2*pi*k/n; xx=.5*(1-math.cos(a)); yy=th*(.2969*math.sqrt(xx)-.126*xx-.3516*xx*xx+.2843*xx**3-.1015*xx**4)*5*(1 if a<pi else -1); R_.append(Vector(P)+(Vector((yy*c_,xx*c_,0)) if vert else Vector((0,xx*c_,yy*c_))))
            ring+=R_
        p.add(ring,[(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)]+[tuple(range(n,2*n))],mt)
    for s in(1,-1):
        foil((s*1.2,-4.6,-1.05),(s*6.2,-.9,-.62),7.6,4.0,.13,.11,'wing'); foil((s*6.2,-.9,-.62),(s*17,4.9,.55),4.0,1.55,.11,.10,'wing'); foil((s*17,4.9,.55),(s*17.7,6.3,2.9),1.55,.6,.09,.08,'skinout',vert=True); foil((s*.5,14.2,1.0),(s*7.1,18.2,1.75),3.6,1.3,.10,.09,'wing')
        M_=Matrix.Translation((s*5.0,-4.7,-1.95))@Matrix.Rotation(-pi/2,4,'X'); p.lathe('skinout',[(.90,-.05),(1.00,.10),(1.09,.7),(1.07,1.8),(.90,2.9),(.78,3.4)],48,M_); p.lathe('alu',[(.86,.08),(.90,-.04),(.95,-.05),(1.0,.06)],48,M_); p.lathe('dark',[(.86,.08),(.84,.9),(.3,.95),(0,.5)],48,M_); p.lathe('alu',[(.62,3.2),(.45,4.0),(.1,4.5)],32,M_); p.rbox('skinout',(s*5.0,-2.6,-1.0),(.22,3.4,.6),.10,4)
        for i in range(24): a=2*pi*i/24; p.rbox('alu',(s*5.0+.55*math.cos(a),-4.7+.72,-1.95+.55*math.sin(a)),(.62,.02,.11),.004,1,rot=Matrix.Rotation(-a,3,'Y')@Matrix.Rotation(.6,3,'X'))
        for i in range(52):
            y=-15.0+i*.508
            if y>7.6: continue
            z=.52; rr_=(1.88 if y<8 else 1.88-.16*(y-8)/3.5); n=20; q=[(s*(rr_*math.sqrt(max(0,1-((z+.17*b)/1.936)**2))+.008),y+.12*a,z+.17*b) for a,b in [(math.copysign(abs(math.cos(2*pi*k/n))**.5,math.cos(2*pi*k/n)),math.copysign(abs(math.sin(2*pi*k/n))**.5,math.sin(2*pi*k/n))) for k in range(n)]]; p.add(q,[tuple(range(n))],'win' if RN.random()>.10 else 'dark',False)
        p.lathe('navr' if s>0 else 'navg',[(0,.09),(.08,0),(0,-.09)],10,Matrix.Translation((s*17.05,4.95,.60))); p.lathe('strobe',[(0,.10),(.09,0),(0,-.10)],10,Matrix.Translation((s*17.0,6.4,.60))); p.lathe('land',[(0,.10),(.12,0),(0,-.10)],10,Matrix.Translation((s*2.1,-3.95,-.95)))
    foil((0,11.6,1.7),(0,17.3,8.2),6.2,2.0,.10,.09,'navy',vert=True); p.add([(-.62,-19.1,.62),(.62,-19.1,.62),(.80,-18.35,1.10),(-.80,-18.35,1.10)],[(0,1,2,3)],'dark',False); return p.make('jet')
J=empty(); jt=ob(jet(),par=J); stl=point((17,6.4,.7),0,(1,1,1),.1); stl.parent=J; bl=point((0,0,-2.2),0,(1,.05,.02),.1); bl.parent=J
def city():
    g=np.random.default_rng(5); L=[]
    def grid_(cx,cy,w,h,rot,step,dens,col):
        n=int(w*h/step/14*dens); a=g.uniform(-w/2,w/2,n); b=g.uniform(-h/2,h/2,n); k=g.random(n)<.5; a=np.where(k,np.round(a/step)*step+g.choice([-5,5],n),a); b=np.where(k,b,np.round(b/step)*step+g.choice([-5,5],n)); d=np.hypot(a/w,b/h)*2; ok=g.random(n)>d**2*.95; x=cx+a*math.cos(rot)-b*math.sin(rot); y=cy+a*math.sin(rot)+b*math.cos(rot); L.append(np.c_[x,y,g.uniform(4,14,n),g.uniform(1.,2.6,n),np.where(g.random(n)<.22,1,0)][ok])
    grid_(0,0,9000,12000,.12,120,1.0,0); grid_(500,1500,3200,3200,.12,80,2.2,0); grid_(-6500,3000,7000,9000,-.1,150,.5,0); grid_(7000,-2000,8000,12000,.05,160,.5,0); P=np.concatenate(L); r_=np.abs(P[:,0]*.98+P[:,1]*.22+500*np.sin(P[:,1]/2600)-900); P=P[r_>230]
    n=2600; x=g.normal(500,420,n); y=g.normal(1500,520,n); P=np.concatenate([P,np.c_[x,y,g.uniform(.2,1,n)*g.gamma(2.,22,n)+6,g.uniform(.8,1.9,n),(g.random(n)<.45)*1.]])
    for (nm,col,st),m in zip((('cw',(1,.52,.17),11),('cc',(.85,.93,1),9)),(P[:,4]<.5,P[:,4]>.5)):
        em(nm,col,st); q=P[m]; k=len(q); s_=q[:,3:4]*1.15; o=q[:,:3]; e=np.array([[1,0,0],[-.5,.87,0],[-.5,-.87,0],[0,0,1.5]]); V=(o[:,None]+e[None]*s_[:,None]).reshape(-1,3); F=(np.array([(0,1,3),(1,2,3),(2,0,3)])[None]+np.arange(k)[:,None,None]*4).reshape(-1,3); me=bpy.data.meshes.new(nm); me.from_pydata(V.tolist(),[],F.tolist()); me.materials.append(MT[nm]); o_=ob(me); o_.visible_shadow=False; o_.visible_diffuse=False; o_.visible_glossy=True
    sm('gnd',(.012,.014,.018),.9); sm('riv',(.006,.010,.018),.10); ob(P_().add([(-3e4,-3e4,0),(3e4,-3e4,0),(3e4,3e4,0),(-3e4,3e4,0)],[(0,1,2,3)],'gnd',False).make('g'))
    W=[];F=[]
    for i in range(61): y=-15000+i*500; c_=(900-y*.22-500*math.sin(y/2600))/.98; W+=[(c_-215,y,.6),(c_+215,y,.6)]
    F=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(60)]; ob(P_().add(W,F,'riv',False).make('river'))
    for k in range(4):   # bridges
        y=-1500+1300*k; c_=(900-y*.22-500*math.sin(y/2600))/.98; q=P_(); [q.lathe('cw',[(0,3),(2.2,0),(0,-3)],5,Matrix.Translation((c_-230+i*20,y+i*2,16))) for i in range(24)]; ob(q.make('br'))
city(); SUN=bpy.data.lights.new('moon','SUN'); SUN.energy=.55; SUN.color=(.55,.70,1); SUN.angle=.02; so=ob(SUN); so.rotation_euler=(.75,.35,.5); cf=area((0,0,-60),(0,0,0),120,9000,(1,.55,.25)); cf.parent=J
def fly(t,p,pitch=.14,roll=0.):
    J.location=p; J.rotation_euler=(-pitch,0,0); J.rotation_euler.y=roll; b=math.exp(-((t*1.05)%1.-.1)**2/.0012); setem(MT['strobe'],700*b); stl.data.energy=2500*b; bl.data.energy=350*math.exp(-((t*1.05)%1.-.55)**2/.002)
def d1(t,x,u):
    p=Vector((-60,2600-95*x,1050+17*x)); fly(t,p,.16,-.05); view(p+Vector((74-9*u,-62+34*u,33-6*u)),p+Vector((-4,5+6*u,-9)),30,None)
def d2(t,x,u):
    p=Vector((300,1700-100*x,1500+15*x)); fly(t,p,.12); view(p+Vector((23-14.2*smooth(u),4.5+2.0*smooth(u),2.4-1.6*smooth(u)))+hand(t,8),p+Vector((1.0,6.9-.3*u,.5)),34+4*u,None)
def g1(t,x,u):   # sixteen thousand feet
    p=Vector((3300,2300-110*x,2500)); setem(MT['land'],30); fly(t,p,.02,.03*math.sin(x)); view(p+Vector((44-7*u,-36+14*u,27-3*u)),p+Vector((-3,3,-6)),32,None)
def m9(t,x,u):   # nose down, lights on, home
    p=Vector((200,-3800-120*x,620-14*x)); fly(t,p,-.055,-.10+.10*smooth(u)); setem(MT['land'],160); view(p+Vector((30-6*u,-66+4*u,19-3*u)),p+Vector((0,0,-3)),34,None)
ANIM.update(d1=d1,d2=d2,g1=g1,m9=m9); EXPO=1.2
