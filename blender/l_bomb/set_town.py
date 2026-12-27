"""a small town in Colombia, a warm morning"""
env('spruit_sunrise_1k',.85,2.,(.10,.32,.74),(.80,.86,.88)); EXPO=-.08; os.environ['TMB']='36'; SUN=bpy.data.lights.new('sun','SUN'); SUN.energy=3.0; SUN.color=(1,.90,.74); SUN.angle=.012; so=ob(SUN); so.rotation_euler=(.78,.12,-.75); FC=(.74,.80,.82)
sm('w1',(.80,.76,.66),.85,nor='carpet_n',ns=.6,nst=.25,grime=.18,gs=.4); sm('w2',(.86,.62,.20),.85,nor='carpet_n',ns=.6,nst=.25,grime=.18,gs=.4); sm('w3',(.24,.50,.52),.85,nor='carpet_n',ns=.6,nst=.25,grime=.18,gs=.4); sm('w4',(.70,.30,.20),.85,nor='carpet_n',ns=.6,nst=.25,grime=.18,gs=.4); sm('roof',(.42,.15,.07),.8,nor='brick_n',ns=1.4,nst=.8,grime=.3,gs=.5); sm('road',(.21,.20,.19),.9,nor='carpet_n',ns=1.2,nst=.6,grime=.35,gs=.25); sm('walk',(.42,.40,.36),.85,grime=.3,gs=.5); sm('door9',(.10,.22,.13),.5); sm('wood',(.20,.10,.05),.6); sm('glsd9',(.035,.05,.06),.1,coat=1.); sm('hill',(.045,.085,.032),1.,grime=.5,gs=.01); sm('leaf',(.04,.11,.025),.9,grime=.4,gs=.6); sm('sign9',(.02,.09,.30),.5); sm('mred',(.55,.02,.012),.25,coat=.8); sm('rbg',(.13,.14,.13),.5); sm('tape',(.95,.68,.02),.5); sm('boxx',(.10,.085,.07),.7); em('rled',(1,.03,.01),6.); sm('dogb',(.115,.065,.030),.8,nor='carpet_n',ns=5,nst=.4); sm('dogd',(.020,.016,.013),.8)
p=P_(); p.rbox('road',(0,0,-.06),(60,8.4,.1),0,1); p.rbox('walk',(0,5.4,-.0),(60,2.4,.14),.02,2); p.rbox('walk',(0,-5.4,-.0),(60,2.4,.14),.02,2); rr_=random.Random(4)
def house(p,x0,x1,mt,h,yf=6.6,s=1,doors=1):
    w=x1-x0; cx=(x0+x1)/2; yb=yf+s*3.5; p.rbox(mt,(cx,(yf+yb)/2,h/2),(w-.02,3.5,h),.02,1); V=[(x0-.15,yf-s*.75,h-.05),(x1+.15,yf-s*.75,h-.05),(x1+.15,yf+s*1.9,h+1.15),(x0-.15,yf+s*1.9,h+1.15)]; p.add([(a,b,c+d) for d in(0,.12) for a,b,c in V],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(3,2,6,7),(0,3,7,4)],'roof',False); n=max(2,int(w/1.7))
    for i in range(n):
        x=x0+(i+.5)*w/n
        if i==n//2 and doors: p.rbox('door9' if mt!='w3' else 'wood',(x,yf-s*.02,1.12),(.95,.10,2.1),.02,2); p.rbox('wood',(x,yf-s*.01,2.22),(1.15,.14,.12),.01,1)
        else: p.rbox('glsd9',(x,yf-s*.01,1.55),(.78,.06,1.1),0,1); [p.rbox('wood',(x+dx,yf-s*.05,1.55),(.06,.10,1.22),.01,1) for dx in(-.42,.0,.42)]; [p.rbox('wood',(x,yf-s*.05,1.55+dz),(.9,.10,.06),.01,1) for dz in(-.58,.58)]; p.rbox('wood',(x,yf-s*.12,.93),(1.0,.22,.07),.01,1)
    p.rbox('wood' if False else mt,(cx,yf-s*.03,.25),(w-.04,.05,.5),.01,1)
for x0,x1,mt,h in((-26,-19,'w3',3.0),(-19,-13,'w1',3.2),(-13,-7.2,'w4',2.9),(-7.2,4.6,'w1',3.4),(4.6,10.,'w2',3.0),(10,16.5,'w3',3.2),(16.5,23,'w4',3.),(23,30,'w2',3.1)): house(p,x0,x1,mt,h,6.6,1)
for x0,x1,mt,h in((-26,-18,'w2',3.1),(-18,-11,'w4',3.0),(-11,-5,'w1',3.1),(9,15,'w1',3.),(15,22,'w3',3.2)): house(p,x0,x1,mt,h,-6.6,-1)
p.rbox('sign9',(-1.3,6.52,2.75),(3.4,.08,.55),.02,2); ob(p.make('street')); text3('POLICIA','wtx',.40,.012,None,(-1.3,6.46,2.75),(pi/2,0,0)); p=P_()
for i in range(46): a=2*pi*i/46; d=230+60*math.sin(i*2.3); p.cushion('hill',(d*math.cos(a),d*math.sin(a),-8),(95,95,70+34*math.sin(i*1.7)),30,None,0,5)
for x,y in((7.4,-6.9),(3.2,-7.8),(-2.4,-8.4),(0.6,-9.4),(-24,8)):
    h=rr_.uniform(4.,6.); p.tube('wood',[(x,y,0),(x+.15,y,h*.6)],[.16,.09],10); [p.cushion('leaf',(x+rr_.uniform(-1.1,1.1),y+rr_.uniform(-1,1),h*.72+rr_.uniform(-.5,.9)),(1.9,1.9,1.5),.6,None,.05,5) for _ in range(6)]
for x in(-15,1.9 if False else 13): p.tube('wood',[(x,4.4,0),(x,4.4,6.6)],.10,10); p.rbox('wood',(x,4.4,6.1),(.1,1.5,.1),.01,1)
[p.tube('blk',[(x,4.4+dy,6.15-.5*(1-((x+1)/14)**2)) for x in L_(-15,13,24)],.018,5) for dy in(-.6,.6)]; ob(p.make('far')); fogify(['hill'],120,420,FC,.75)
def moto(par):
    p=P_()
    for y,r in((-.66,.30),(.66,.30)): p.tube('rub',[(0,y+r*math.cos(a),.30+r*math.sin(a)) for a in L_(0,2*pi,44)],.055,14,False); p.tube('spst',[(0,y+(r-.055)*math.cos(a),.30+(r-.055)*math.sin(a)) for a in L_(0,2*pi,44)],.018,8,False); [p.tube('spst',[(0,y,.30),(0,y+.24*math.cos(a),.30+.24*math.sin(a))],.006,5) for a in L_(0,2*pi,13)[:12]]; p.lathe('spst',[(0,-.06),(.055,-.06),(.055,.06),(0,.06)],18,Matrix.Translation((0,y,.30))@Matrix.Rotation(pi/2,4,'Y'))
    [p.tube('spst',[(s*.09,-.66,.30),(s*.09,-.44,.86)],.022,10) for s in(-1,1)]; p.tube('spst',[(0,-.44,.86),(0,-.38,1.02)],.026,10); p.tube('blk',resample([(-.36,-.24,1.06),(-.20,-.38,1.08),(0,-.40,1.02),(.20,-.38,1.08),(.36,-.24,1.06)],[1]*5,24)[0],.016,10); [p.tube('rub',[(s*.30,-.29,1.072),(s*.40,-.21,1.055)],.024,10) for s in(-1,1)]; p.cushion('mred',(0,-.14,.86),(.27,.46,.24),.09,None,.02,10); p.cushion('blk',(0,.34,.86),(.26,.66,.11),.045,None,.02,10); p.cushion('mred',(0,.70,.82),(.18,.26,.12),.05,None,.0,8); p.cushion('mred',(0,-.72,.64),(.13,.34,.05),.02,None,.0,6); p.lathe('spst',[(0,-.02),(.10,-.02),(.11,.05),(.10,.09)],26,Matrix.Translation((0,-.53,.90))@Matrix.Rotation(pi/2,4,'X')); p.lathe('wtx',[(0,.10),(.09,.085)],24,Matrix.Translation((0,-.53,.90))@Matrix.Rotation(pi/2,4,'X')); p.rbox('rbg',(0,-.02,.42),(.24,.34,.34),.05,3); p.lathe('spst',[(0,-.11),(.08,-.11),(.08,.11),(0,.11)],24,Matrix.Translation((0,-.10,.60))); [p.lathe('spst',[(.08,0),(.11,0),(.11,.012),(.08,.012)],24,Matrix.Translation((0,-.10,.52+.035*i))) for i in range(5)]; p.tube('spst',resample([(.10,-.20,.55),(.15,-.24,.30),(.17,.10,.24),(.18,.70,.36)],[1]*4,26)[0],[.022]*14+[.045]*12,14); [p.tube('blk',[(s*.10,.66,.30),(s*.12,.44,.80)],.020,8) for s in(-1,1)]; p.tube('blk',[(0,-.40,.86),(0,.0,.70),(0,.50,.72)],.028,10); p.tube('blk',[(-.10,.05,.22),(-.32,.12,.02)],.014,8); p.lathe('redem' if False else 'mred',[(0,0),(.045,0),(.04,.03),(0,.035)],16,Matrix.Translation((0,.84,.84))@Matrix.Rotation(-pi/2,4,'X')); p.rbox('wtx',(0,.86,.68),(.20,.01,.13),.005,1); return ob(p.make('moto'),par=par)
BK=empty((0,3.55,.07),(0,.10,1.15)); moto(BK); CH=empty((0,0,0),par=BK); p=P_(); p.cushion('boxx',(.0,.42,1.03),(.27,.36,.22),.03,None,.01,8); [p.rbox('blk',(0,.42+dy,1.03),(.285,.03,.235),.004,1) for dy in(-.10,.10)]; p.rbox('rled',(.137,.42,1.08),(.012,.018,.018),.002,1); ob(p.make('chg'),par=CH); p=P_()
for x in(-5.6,5.2): p.tube('spst',[(x,1.0,0),(x,1.0,1.05)],.03,8)
p.rbox('tape',(-.2,1.0,.98),(10.8,.012,.07),0,1); ob(p.make('tape')); BP=np.array([0,3.55,.95]); B=BSuit('pil'); G0=(-.02,2.42,.05)
NEED={j[0] for j in JOBS}; CUR=''
def dog_():
    e=empty(); p=P_(); b=lambda c,s,m='dogb':ball_(p,m,c,1.,16,s); b((0,.0,.52),(.13,.34,.15)); b((0,-.28,.56),(.13,.16,.17)); b((0,.28,.53),(.12,.15,.15)); p.tube('dogb',[(0,-.34,.62),(0,-.50,.74)],[.105,.08],14); b((0,-.56,.78),(.075,.10,.080)); p.tube('dogb',[(0,-.62,.765),(0,-.76,.735)],[.048,.032],12); [p.tube('dogb',[(s*.08,y,.48),(s*.085,y+.02,.26),(s*.085,y+.0,.04),(s*.085,y-.05,.03)],[.062,.036,.028,.030],12) for s in(-1,1) for y in(-.30,.30)]; p.tube('dogb',resample([(0,.40,.58),(0,.55,.62),(0,.66,.76)],[1]*3,12)[0],list(L_(.035,.016,12)),10); o=ob(p.make('dog'),par=e); m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=.012; m.use_smooth_shade=True; s=o.modifiers.new('s','SMOOTH'); s.factor=.5; s.iterations=5; p=P_(); [p.add([(s*.03,-.54,.845),(s*.08,-.52,.82),(s*.065,-.535,.945)],[(0,1,2)],'dogd',False) for s in(-1,1)]; ball_(p,'blk',(0,-.785,.745),.019,12); [ball_(p,'blk',(s*.042,-.635,.80),.0105,10) for s in(-1,1)]; p.cushion('sred',(0,-.06,.55),(.29,.26,.24),.10,None,.0,8); q=ob(p.make('dogx'),par=e); w=q.modifiers.new('s','SOLIDIFY'); w.thickness=.006; return e
def robot_():
    e=empty(); p=P_(); p.rbox('rbg',(0,0,.34),(.46,.86,.20),.04,3); [p.rbox('rub',(s*.32,0,.21),(.15,1.06,.34),.12,5) for s in(-1,1)]; [p.lathe('spst',[(0,-.085),(.10,-.085),(.10,.085),(0,.085)],20,Matrix.Translation((s*.32,y,.21))@Matrix.Rotation(pi/2,4,'Y')) for s in(-1,1) for y in(-.34,0,.34)]; p.lathe('rbg',[(0,.44),(.11,.44),(.11,.54),(0,.54)],24); ob(p.make('rb'),par=e); A1=empty((0,0,.54),par=e); q=P_(); q.tube('hyel',[(0,0,0),(0,.10,.56)],.045,14); q.lathe('rbg',[(0,-.07),(.07,-.07),(.07,.07),(0,.07)],20,Matrix.Translation((0,.10,.56))@Matrix.Rotation(pi/2,4,'Y')); ob(q.make('a1'),par=A1); A2=empty((0,.10,.56),par=A1); q=P_(); q.tube('hyel',[(0,0,0),(0,-.62,.02)],.036,14); q.rbox('rbg',(0,-.66,.02),(.10,.10,.09),.01,2); [q.rbox('spst',(s*.04,-.76,.02),(.016,.13,.03),.004,1) for s in(-1,1)]; q.rbox('rbg',(0,-.40,.10),(.10,.14,.08),.015,2); q.lathe('glsd9',[(0,.075),(.028,.075)],16,Matrix.Translation((0,-.40,.10))@Matrix.Rotation(pi/2,4,'X')); ob(q.make('a2'),par=A2); return e,A1,A2
DG=dog_() if 'b3' in NEED else None; RB=robot_() if NEED&{'b4','k2'} else None
# frozen blast
FBL=[]; FQ=np.random.default_rng(5).normal(0,1,(260,4)); SHD=None
if NEED&{'b6','b7','b8','f1','g1'}:
    fbm=flamemat('fbl',7.,False); fbm=fbm or MT.get('fbl'); PF=Puffs(150,(.18,.15,.13),.35); PH=Puffs(70,(1.,.55,.16),7.); pq=np.random.default_rng(6).normal(0,1,(150,4)); pq[:,:3]/=np.linalg.norm(pq[:,:3],axis=1)[:,None]; SK=Streaks('spk',420,.008); rq=np.random.default_rng(4).normal(0,1,(420,4)); rq[:,:3]/=np.linalg.norm(rq[:,:3],axis=1)[:,None]; FLG=point(tuple(BP+[0,-.3,.2]),0,(1,.62,.28),.3); sm('shok',(.75,.88,1.),.02,alpha=.10,coat=1.); SKF=mix_fade(MT['shok']); SHD=ob(P_().lathe('shok',[(math.sin(q),-math.cos(q)) for q in L_(0,pi,50)],80).make('shd')); sm('frgm',(.20,.20,.21),.35,.9); FRG=[]
    for i in range(70): v=np.random.default_rng(i).uniform(-1,1,(6,3))*.05; p=P_(); p.add([tuple(a) for a in v],[(0,1,2),(0,2,3),(0,3,4),(0,4,1),(5,2,1),(5,3,2),(5,4,3),(5,1,4)],('frgm','mred','spst')[i%3],False); FRG.append(ob(p.make('fg')))
    fd=np.random.default_rng(7).normal(0,1,(70,4)); fd[:,:3]/=np.linalg.norm(fd[:,:3],axis=1)[:,None]; fd[:,2]=np.abs(fd[:,2])*.8
def blast(t,y,bike=True):
    """y = seconds (slow time) since the bang; None = nothing yet"""
    if SHD is None: return
    if y is None or y<0: hide([SHD]+FRG); PF.off(); PH.off(); SK.off(); FLG.data.energy=0; hide([BK],False); return
    hide([BK],not bike); r=.15+7.5*y if y<.09 else .825+4.*(y-.09); hide([SHD],y>1.2); SHD.location=BP; SHD.scale=(r*1.25,)*3; SKF.default_value=max(0,.9-1.1*y)
    e=1-math.exp(-7*y); a=pq; PH.set(BP+a[:70,:3]*np.array([1,1,.9])*(.15+.95*e)*(.35+.65*np.abs(a[:70,3:4]).clip(0,1)),.18+.55*e,.52*math.exp(-1.6*y),t); PF.set(BP+a[:,:3]*np.array([1,1,.85])*(.25+1.45*e)*(.55+.45*np.abs(a[:,3:4]).clip(0,1))+np.array([0,0,.35*y]),.22+.80*e+.25*y,.60*min(1,y*9)*math.exp(-.35*y),t); D=rq[:,:3]*np.array([1,1,.9])*(6+3*np.abs(rq[:,3:4])); SK.o.hide_render=False; SK.set(BP+D*(1-math.exp(-2.2*y))/2.2,D*math.exp(-2.2*y),.035,rq[:,3]>-1.5+y*2); FLG.data.energy=5200*math.exp(-9*y)+700*math.exp(-.9*y)
    for i,o in enumerate(FRG): hide([o],False); v=fd[i,:3]*(5.5+2*abs(fd[i,3])); o.location=BP+v*(1-math.exp(-1.2*y))/1.2*1.1+np.array([0,0,-1.2*y*y]); o.rotation_euler=(i+8*y,i*2+6*y,i*3); o.scale=(1.2,)*3
FILL=area((-.6,5.9,2.6),(0,2.9,1.2),1.6,0,(1,.95,.88))
def off(): 
    FILL.data.energy=300 if CUR in('a1','j2') else 0
    blast(0,None); B.show(False); hide([BK],False); DG and hide([DG]); RB and hide([RB[0]]); hide(TXT)
TXT=[text3('2.5 ft','gold',.24,.015,None,(0,0,0),(pi/2,0,0))]; RUL=ob(P_().rbox('gold',(0,0,0),(1,.012,.03),0,1).rbox('gold',(-.5,0,0),(.02,.012,.14),0,1).rbox('gold',(.5,0,0),(.02,.012,.14),0,1).make('rul')); TXT.append(RUL)
def reach(t,k=1.,G=G0,lean=.28): act(B.P.a,t,G,pi,L=np.array([G[0]+.0-.20,G[1]+.62*k+.1,1.06+.02*math.sin(t*3)]),R=np.array([G[0]+.20,G[1]+.62*k+.1,1.08+.02*math.sin(t*3.6+1)]),lean=lean,crouch=.06,feet=((.19,-.12),(-.19,.12)),lk=(0,.18),seed=2); B.show(True); B.set()
def a1(t,x,u): off(); reach(t,.55+.45*smooth(x/1.6)); q=smooth(u); cu((-1.55+.35*q,4.75-.1*q,1.52),(-.02,2.95,1.17),36,t,3)
ANIM['a1']=a1
def b1(t,x,u): off(); q=smooth(u); cu((-15+7*q,-3.6+.8*q,5.6-2.6*q),(-1.+1.*q,4.6,1.7),29,t,6)
ANIM['b1']=b1
def b2(t,x,u): off(); q=smooth(u); k=smooth((t-16.2)/1.6); cu((-2.6+.9*q,1.3+.5*q,1.45),(0.0+.05*k,3.5+.05*k,.72+.22*k),32+12*k,t,3)
ANIM['b2']=b2
def b3(t,x,u):
    off(); hide([DG],False); k=smooth(x/1.5); s=smooth((t-21.2)/.5); DG.location=(-1.9+1.05*k-.25*s,2.75+.05*k,.06+.012*abs(math.sin(t*9))*(k<.98)); DG.rotation_euler=(.10*k*(1-s)+.02*math.sin(t*11)*(1-s),0,pi/2+.42-1.0*s); q=smooth(u); cu((-2.6+.5*q,1.35+.1*q,.92),(-.45,3.1,.62),27,t,3)
ANIM['b3']=b3
def rbt(t,x,y,rz,a=0.,b=0.): hide([RB[0]],False); RB[0].location=(x,y,.05); RB[0].rotation_euler=(.004*math.sin(t*31),0,rz); RB[1].rotation_euler=(-a,0,0); RB[2].rotation_euler=(b,0,0)
def b4(t,x,u): off(); k=smooth(x/2.); rbt(t,-1.95+1.0*k,2.0+.45*k,pi-.55+.12*math.sin(t*2.4)*(k>.97),.15*k,.35-.35*k+.12*math.sin(t*2.2)); q=smooth(u); cu((-3.3+.4*q,1.30+.1*q,1.30),(-.55,2.95,.72),28,t,3)
ANIM['b4']=b4
def wlk(t,x,y0,v,X=-.02): s=t*.95; f=math.sin(s*2*pi/1.25); c=math.cos(s*2*pi/1.25); G=(X,y0+v*x,.05); act(B.P.a,t,G,pi,L=np.array([X-.50,G[1]-.0-.12*f,.98]),R=np.array([X+.50,G[1]-.0+.12*f,.98]),lean=.06,crouch=.03,feet=((.20,-.02+.17*f),(-.20,-.02-.17*f)),lift=(.05*max(0,-c),.05*max(0,c)),lk=(0,.08),seed=2,twist_=.04*f); B.show(True); B.set(); return G
def b5(t,x,u): off(); G=wlk(t,x,-3.6,.62); q=smooth(u); cu((1.9-.9*q,G[1]-3.6+.5*q,1.0+.55*q),(-.1,G[1]+1.8,1.12),31,t,4)
ANIM['b5']=b5
TB=34.62
def b6(t,x,u): off(); reach(t,1.); y=t-TB; ys=None if y<0 else y*.40; blast(t,ys,y<.10); q=smooth(u); cu((-3.9+.4*q,.9,1.6),(-.05,3.1,1.12),33,t,3+45*math.exp(-5*max(0,y))*(y>0))
ANIM['b6']=b6
FZ=.065
def b7(t,x,u): off(); reach(36.,1.,lean=.16); blast(36.,FZ,True); s=max(0,min(1.1,bump(t,36.35,10,7))); hide(TXT,s<.02); RUL.location=(-1.0,2.95,1.78); RUL.scale=(.80*max(.01,s),1,1); RUL.rotation_euler=(0,0,pi/2); TXT[0].location=(-1.0,2.95,1.90); TXT[0].scale=(max(.01,s),)*3; TXT[0].rotation_euler=(pi/2,0,-pi/2); q=smooth(u); cu((-3.9+.2*q,2.6,1.62),(-.1,3.0,1.28),31,t,2)
ANIM['b7']=b7
def b8(t,x,u): off(); reach(36.,1.,lean=.16); blast(36.,FZ,True); a=-1.35-.75*smooth(u); view(orbit((0,3.0,1.1),4.1,a,.22),V3((0,3.0,1.15)),31)
ANIM['b8']=b8
def f1(t,x,u): off(); y=FZ+.012*x; reach(36.,1.,lean=.12); blast(36.+x*.1,y,False); q=smooth(u); a=-.55+.55*q; cu((-2.9+1.6*q,.95-.1*q,1.75-.35*q),(-.05,3.05,1.25),32,t,2)
ANIM['f1']=f1
def flight(k):
    """0 standing .. 1 on the ground ten feet back"""
    y=2.42-3.05*k; z=.05+.62*math.sin(pi*min(1,k*1.0))*(k<1)+.16*smooth((k-.55)/.45); p=1.25*smooth(k*1.15); return (-.02,y,z),p
def fly(t,k): G,p=flight(k); c=(G[0],G[1],G[2]+.92*math.cos(p*.0)*(1-.72*smooth((k-.2)/.8))); swim(B.P,t,c,pi,-p,L=np.array([-.72,c[1]+.50,c[2]+.55-.3*k]),R=np.array([.72,c[1]+.42,c[2]+.50-.3*k]),legs=.0,spread=.10,lk=(0,.35*(1-k)),seed=2,bend=-.35*(1-k)); B.show(True); B.set(); return c
def g1(t,x,u): off(); y=.065+.11*x; k=min(1,max(0,(x-.5)/7.)*.80); c=fly(36.+x*.2,k); blast(36.+x*.15,y,False); q=smooth(u); cu((-5.0-.3*q,1.2-1.0*q,1.45),(-.1,2.3-1.0*q,1.15),30,t,2)
ANIM['g1']=g1
def g2(t,x,u): off(); k=.80+.20*smooth(x/1.6); c=fly(t,k); SHD and blast(0,None); hide([BK]); q=smooth(u); cu((-3.6+.2*q,-1.9+.2*q,.95),(-.1,.0-.35*q,.55),32,t,3+22*math.exp(-6*max(0,x-1.45))*(x>1.45))
ANIM['g2']=g2
def j2(t,x,u): off(); reach(t,1.); q=smooth(u); cu((.95-.35*q,4.70-.1*q,1.48),(.0,2.95,1.14),40,t,2)
ANIM['j2']=j2
def k2(t,x,u): off(); s=.55*x; rbt(t,-1.3+.1*x,-1.2+s,pi-.12,.1,.2+.1*math.sin(t*2)); G=wlk(0,0,-7.2,0,1.5); act(B.P.a,t,(1.4,-5.4,.05),pi,L=np.array([.95,-5.2,1.0]),R=np.array([1.85,-5.2,1.0]),feet=((.19,0),(-.19,.03)),seed=2,lk=(-.2,.05)); B.show(True); B.set(); q=smooth(u); cu((-2.9+.6*q,-4.4+.3*q,1.25),(-.7,.6+.4*q,.75),30,t,3)
ANIM['k2']=k2

def _wr(k,f):
    def g(t,x,u):
        global CUR
        CUR=k; f(t,x,u)
    return g
for k_,f_ in list(ANIM.items()): ANIM[k_]=_wr(k_,f_)
