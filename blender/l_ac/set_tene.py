"""five floors of brick: closed, opened like a doll house, hot"""
DAY=JOBS[0][0] in('b1','b3','c10','a2','a4','b2','d12'); NT=not DAY
sky((.10,.30,.70) if DAY else (.012,.022,.065),(.82,.78,.66) if DAY else (.09,.08,.12),.5 if DAY else .16,rot=1.2+pi*DAY); EXPO=-.5 if DAY else .2; os.environ['TMB']='30'; SUN=bpy.data.lights.new('sun','SUN'); SUN.energy=4.4 if DAY else .8; SUN.color=(1,.92,.78) if DAY else (.6,.74,1.); SUN.angle=.012; so=ob(SUN); so.rotation_euler=(.80,.05,-.55); FC=(.80,.76,.66) if DAY else (.08,.075,.11)
sm('brkh',(.33,.115,.070),.85,nor='brick_n',ns=1.6,nst=.8,grime=.25,gs=.5,emit=(1,.10,.01,1.)); HB=[q for q in MT['brkh'].node_tree.nodes if q.type=='BSDF_PRINCIPLED'][0].inputs['Emission Strength']; sm('brkf',(.35,.125,.075),.85,nor='brick_n',ns=1.6,nst=.8,grime=.25,gs=.5); sm('wal1',(.42,.36,.24),.85,grime=.25,gs=.7); sm('wal2',(.28,.36,.33),.85,grime=.25,gs=.7); sm('wal3',(.44,.28,.22),.85,grime=.25,gs=.7); FH,NF,RW,BD=2.75,5,3.3,4.4; XL=-1.5*RW
p=P_(); q=P_(); f=P_(); r=random.Random(3)
[p.rbox('brkh',(sx*(1.5*RW+.2),BD/2,FH*NF/2),(.4,BD+.4,FH*NF),0,1) for sx in(-1,1)]; p.rbox('brkh',(0,BD+.2,FH*NF/2),(3*RW+.8,.4,FH*NF),0,1); p.rbox('brkh',(0,BD/2,FH*NF+.1),(3*RW+.8,BD+.6,.24),0,1); p.rbox('brkh',(0,.0,FH*NF+.45),(3*RW+.8,.25,.6),0,1); p.rbox('limes',(0,-.12,FH*NF+.10),(3*RW+1.1,.45,.32),.02,2)
BEDS_=[]
def bedq(p,x,y,z,mt): p.rbox('wodm',(x,y,z+.22),(1.0,1.9,.10),.01,1); [p.tube('wodd',[(x+sx*.46,y+sy*.9,z),(x+sx*.46,y+sy*.9,z+(.85 if sy>0 else .55))],.03,8) for sx in(-1,1) for sy in(-1,1)]; p.rbox('wodd',(x,y+.92,z+.62),(.92,.04,.36),.01,1); p.cushion('mats',(x,y,z+.36),(.96,1.84,.18),.05,None,.02,8); p.cushion('lin9',(x,y+.66,z+.49),(.62,.34,.12),.04,None,.03,8); p.cushion(mt,(x,y-.30,z+.46),(1.02,1.2,.09),.03,None,.02,10)
for fl in range(NF):
    z=fl*FH; p.rbox('wodm',(0,BD/2,z-.06),(3*RW,BD,.14),0,1)
    for c in range(3):
        x=(c-1)*RW; w=('wal1','wal2','wal3')[(fl*2+c)%3]; p.rbox(w,(x,BD-.04,z+FH/2),(RW-.08,.06,FH-.14),0,1); c<2 and p.rbox(w,(x+RW/2,BD/2,z+FH/2),(.12,BD,FH-.14),0,1); c!=1 and p.rbox(w,((c-1)*(1.5*RW-.03),BD/2-.05,z+FH/2),(.06,BD-.1,FH-.14),0,1)
        k=(fl*3+c)%4; mt=('blu9','red9','grn9','lin9')[(fl+c*2)%4]; bedq(p,x-.95,2.9,z,mt)
        if k in(0,2): bedq(p,x+.95,2.9,z,('red9','blu9','lin9','grn9')[(fl+c)%4])
        if k in(1,3): p.rbox('wodl',(x+.7,1.7,z+.72),(1.0,.8,.05),.01,1); [p.tube('wodm',[(x+.7+sx*.42,1.7+sy*.32,z),(x+.7+sx*.42,1.7+sy*.32,z+.72)],.028,8) for sx in(-1,1) for sy in(-1,1)]; p.lathe('spst',[(0,0),(.09,0),(.10,.12),(0,.12)],16,Matrix.Translation((x+.8,1.7,z+.75)))
        if c==1: p.rbox('iron',(x+1.05,3.7,z+.42),(.8,.7,.8),.03,2); p.tube('iron',[(x+1.05,3.9,z+.8),(x+1.05,3.9,z+2.6)],.07,10)
        p.tube('lin9',[(x-1.6,1.0,z+2.25),(x+1.6,1.0,z+2.25)],.008,5); [p.rbox(('lin9','blu9','red9')[(j+fl)%3],(x-1.1+.62*j,1.0,z+2.0),(.42,.015,.5),.005,1) for j in range(r.randint(0,3))]
ob(p.make('hous'))
# the front wall, with real holes for the windows
WX=[-4.1,-2.5,-.8,.8,2.5,4.1]; WW,WH=.95,1.6
for fl in range(NF):
    z=fl*FH; zc=z+1.45; f.rbox('brkf',(0,-.02,z+(1.45-WH/2)/2),(3*RW+.8,.28,1.45-WH/2),0,1); f.rbox('brkf',(0,-.02,z+(1.45+WH/2+FH)/2),(3*RW+.8,.28,FH-1.45-WH/2),0,1); X=[-1.5*RW-.4]+[v for x in WX for v in(x-WW/2,x+WW/2)]+[1.5*RW+.4]
    for a,b in zip(X[::2],X[1::2]): f.rbox('brkf',((a+b)/2,-.02,zc),(b-a,.28,WH),0,1)
    for i,x in enumerate(WX): win_(f,x,-.02,zc,WW,WH,-1,'gln')
FA=ob(f.make('front')); fades=[mix_fade(MT[k]) for k in('brkf',)]; LW=[ob(P_().rbox('glw',(x,-.075,fl*FH+1.45),(WW-.08,.02,WH-.08),0,1).make('lw')) for fl in range(NF) for x in WX]
FE=empty(); g=P_()
for cx in(-3.3,3.3):
    for fl in range(1,NF): z=fl*FH+.28; [g.rbox('iron',(cx,-.30-.13*j,z),(2.9,.05,.03),0,1) for j in range(9)]; [g.rbox('iron',(cx+sx*1.42,-.80,z),(.05,1.15,.06),0,1) for sx in(-1,1)]; [g.tube('iron',[(cx-1.45,-1.36,z+h),(cx+1.45,-1.36,z+h)],.018,6) for h in(.45,.88)]; [g.tube('iron',[(cx+sx*1.45,-.2,z+.88),(cx+sx*1.45,-1.36,z+.88)],.018,6) for sx in(-1,1)]; [g.tube('iron',[(cx-1.45+.145*k,-1.36,z),(cx-1.45+.145*k,-1.36,z+.88)],.009,5) for k in range(21)]; fl<NF-1 and [g.tube('iron',[(cx-1.0+dx,-1.0,z),(cx+.9+dx,-1.0,z+FH)],.02,6) for dx in(0,.35)]+[g.rbox('iron',(cx-1.0+.175+1.9*k/9,-1.0,z+FH*k/9),(.36,.16,.02),0,1) for k in range(1,9)]
ob(g.make('esc'),par=FE); s=P_(); s.rbox('cobl',(0,-9,-.15),(160,14,.2),0,1); s.rbox('walk',(0,-1.0,-.06),(160,2.6,.16),.02,1); s.rbox('walk',(0,-17.5,-.06),(160,3,.16),.02,1)
for i in range(-7,8):
    if i==0: continue
    x=i*11.6+(-.2 if i<0 else .2); h=FH*r.choice((5,5,5,6))+r.uniform(-.4,.6); s.rbox(('brk1','brk2','brk3')[i%3],(x,3.,h/2),(11.4,6,h),0,1); s.rbox('limes',(x,-.15,h-.1),(11.5,.5,.35),.02,1); [win_(s,x-4.4+1.76*k,0.,1.5+FH*fl,.9,1.6,-1,'gln' if DAY or r.random()>.2 else 'glw') for k in range(6) for fl in range(5) if abs(i)<4]
ob(s.make('street')); fogify(['brk1','brk2','brk3','limes','cobl','walk'],22,95,FC,.85)
ME=[Man('father',None,True),Man('mother',None,True),Man('kid0'),Man('man1',None,True)] if not NEED&{'b7','a5'} else []
PL=[(-3.0,1.1,2,-.2,0),(-.55,1.4,2,.3,1),(.35,1.3,1,-.2,2),(3.0,1.2,1,.2,3)]; HD=Dots('dhot',.030,900,2); hq=np.random.default_rng(3).uniform(0,1,(900,4)); AR=[arrow_(.62,.055,'ahot') for _ in range(15)]; SR=[arrow_(1.5,.07,'sunb') for _ in range(7)]; T120=text3('120°F','wtx',1.05,.05,None,(0,0,0),(pi/2,0,0)); INL=[point((x,1.2,fl*FH+2.2),48 if DAY else 12,(1,.92,.80) if DAY else (1,.6,.28),.2) for fl in range(NF) for x in(-3.3,0,3.3)] if not NEED&{'b3','b7','a5'} else []
def state(t,front=1.,esc=1.,heat=0.,arr=0.,dots=0.,ppl=True,sun=0.,lit=0.,gone=lambda i:False):
    FA.location=(0,0,-0. if front>.98 else 0); hide([FA],front<.02); fades[0].default_value=max(0,front); FA.location.z=0; FA.location.x=-(1-front)*0; hide([FE],esc<.5); HB.default_value=heat; hide(LW)
    if lit:
        for i,o in enumerate(LW): hide([o],front<.98 or gone(i))
    for m,(x,y,fl,rz,sd) in zip(ME,PL):
        m.show(ppl and front<.98); 
        if ppl and front<.98: z=fl*FH+.02; k=m.a.k; w=.5+.5*math.sin(t*1.1+sd); m.act(t+sd*3,(x,y,z),rz,R=np.array([x-.16,y-.22*k,z+1.46*k+.05*w]) if sd!=2 else None,lk=(.15*math.sin(t*.7+sd),.12),seed=sd+2,mor={'worry':.7,'squint':.4,'open':.25},lean=.05)
    if dots>0:
        a=hq; X=-4.8+9.6*a[:,0]+.08*np.sin(t*2+a[:,3]*9); fl=(a[:,1]*NF).astype(int); Z=fl*FH+.15+(FH-.4)*((a[:,2]+t*.16)%1); HD.set(np.where((a[:,3]<dots)[:,None],np.stack([X,.5+3.4*((a[:,1]*NF)%1),Z],1),-99))
    else: HD.set(np.full((900,3),-99.))
    for i,o in enumerate(AR):
        k=arr*pp(t,AT+.05*i) if arr else 0; hide([o],k<.03)
        if k>=.03: fl=i%5; c=i//5; s=(-1,1,0)[c]; d=.12*math.sin(t*4+i); z=fl*FH+1.4; aimz(o,*(((s*(4.85-d),.35,z),(s*3.0,.35,z)) if s else ((0,3.9-d,z+.5),(0,.5,z+.5))),k)
    for i,o in enumerate(SR): k=sun*pp(t,ST+.07*i); hide([o],k<.03); d=.35*math.sin(t*3+i); k>=.03 and aimz(o,(-7.6+2.0*i+d*.5,-6.6+d,FH*NF*.55+4.2-.35*i),(-5.0+1.75*i,.0,FH*NF*.55-1.3+.3*i),min(1.05,k)); 
    hide([T120])
AT=ST=0.
def a2(t,x,u): state(t,0,0,.3,0,1.); q=smooth(u); cu((-.7+.9*q,-7.6+1.*q,5.2),(0,1.6,4.35),31,t,3)
ANIM['a2']=a2
def a4(t,x,u): global AT; AT=11.6; state(t,0,0,.12+.35*smooth((t-11.3)/1.2),1.,1.); s=pp(t,12.55); put(T120,(0,-1.4,5.35),s); q=smooth(u); cu((1.6-1.6*q,-12.5+1.6*q,6.2),(0,1.2,5.6),31,t,3)
ANIM['a4']=a4
def a5(t,x,u): state(t,1.,1.,0,0,0,False,0,1.,lambda i:t>15.6+2.4*((i*.618)%1)); q=smooth(u); cu((2.2-2.6*q,-15.5+1.*q,3.0+2.2*q),(0,0,6.2+.4*q),29,t,4)
ANIM['a5']=a5
def b1(t,x,u): k=smooth((t-40.0)/1.1); state(t,1-k,1-k,0,0,0,k>.05); q=smooth(u); cu((-5.5+5.*q,-17.5+3.5*q,2.2+3.4*q),(0,.6,6.6),29,t,4)
ANIM['b1']=b1
def b2(t,x,u): state(t,0,0,.12,0,.35); q=smooth(u); cu((.9-.7*q,-4.6+.7*q,4.35),(-.05,2.4,3.95),30,t,2)
ANIM['b2']=b2
def b3(t,x,u): global ST; ST=46.6; h=.42*smooth((t-46.8)/2.6); state(t,1.,1.,h,0,0,False,1.); BF.default_value=h; so.rotation_euler=(.80,.05,-.95+.9*u); q=smooth(u); cu((-7.5+1.5*q,-17.5,5.5),(-.3,0,7.2),29,t,3)
BF=[q for q in MT['brkf'].node_tree.nodes if q.type=='BSDF_PRINCIPLED'][0].inputs['Emission Strength']; [q for q in MT['brkf'].node_tree.nodes if q.type=='BSDF_PRINCIPLED'][0].inputs['Emission Color'].default_value=(1,.10,.01,1); BF.default_value=0
ANIM['b3']=b3
def b4(t,x,u): global AT; AT=50.9; state(t,0,0,.55,1.,.8*smooth((t-51)/.8)); q=smooth(u); cu((-1.8+1.6*q,-11.4+.6*q,5.6),(0,1.2,5.4),31,t,3)
ANIM['b4']=b4
if 'b7' in NEED:
    people.kit.R.seed(5)
    for cx,fl,y,w,rz,sc in((-3.7,1,-.80,'man1',1.57,1.),(-3.6,2,-.80,'wom0',-1.57,1.),(-2.5,3,-.80,'kid0',1.57,.7),(3.4,1,-.80,'wom1',1.57,1.),(3.2,2,-.80,'man2',-1.57,1.),(3.6,3,-.80,'man0',1.57,1.),(-3.8,3,-.8,'kid2',1.57,.7)): sleeper(cx,y,fl*FH+.31,rz,sc,True,w)
    area((-9,-10,3),(-2,0,5),2.,520,(1,.62,.32)); area((9,-9,9),(0,0,6),2.,300,(.45,.62,1))
def b7(t,x,u): state(t,1.,1.,0,0,0,False,0,1.,lambda i:(i*7)%5!=0); q=smooth(u); cu((-6.6+1.6*q,-7.2,5.6+1.6*q),(-2.6+1.2*q,-.4,5.0+1.2*q),30,t,3)
ANIM['b7']=b7
def c10(t,x,u): global AT; AT=113.9; state(t,0,0,.1+.4*smooth((t-113.6)/.8),1.,.9); q=smooth(u); cu((2.2-2.*q,-13.4+1.*q,6.4),(0,1.2,6.1),31,t,3)
ANIM['c10']=c10
def d12(t,x,u): global AT; AT=181.1; state(t,0,0,.5*smooth((t-180.7)/.7),1.,.9*smooth((t-180.9)/.7)); q=smooth(u); cu((-3+2.6*q,-14.2+1.*q,5.6),(0,1.2,6.2),31,t,3)
ANIM['d12']=d12
