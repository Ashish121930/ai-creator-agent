"""oven mitts and a shoelace; wires"""
env('studio_small_03_1k',.75,1.0,*BG); EXPO=-.4; studio(.055,(0,0,.08),.28); sm('mitr',(.72,.06,.035),.9,nor='weave_n',ns=9,nst=.7); sm('mitw',(.80,.78,.72),.9,nor='weave_n',ns=9,nst=.5); sm('shoe9',(.06,.16,.40),.6,nor='weave_n',ns=9,nst=.3); sm('show',(.82,.82,.80),.5); sm('lace',(.86,.85,.80),.8,nor='weave_n',ns=60,nst=.8); sm('wood9',(.36,.20,.10),.45,coat=.4,nor='brushed_n',ns=3,nst=.4); sm('wir1',(.75,.03,.02),.3,coat=.5); sm('wir2',(.02,.20,.65),.3,coat=.5); sm('wir3',(.90,.62,.02),.3,coat=.5); sm('tap9',(.42,.42,.40),.4,.5); sm('bx9',(.10,.085,.07),.7); sm('grnp',(.02,.20,.07),.4,coat=.3); FL=ob(P_().rbox('wood9',(0,.1,-.012),(1.6,1.2,.024),.004,1).make('fl')); NEED={j[0] for j in JOBS}
SH9=empty(); p=P_(); 
ST=[(-.150,.018,.030,.026),(-.120,.036,.040,.040),(-.070,.045,.050,.055),(-.02,.044,.062,.075),(.03,.040,.080,.100),(.08,.038,.092,.112),(.115,.034,.086,.104),(.135,.020,.055,.060)]
V=[];F=[]; n=28
for y,w,h,_ in ST: V+=[(w*math.copysign(abs(math.cos(a))**.8,math.cos(a)),y,.018+max(0,(h*.5+h*.5*math.copysign(abs(math.sin(a))**.8,math.sin(a))))) for a in L_(0,2*pi,n,endpoint=False)]
F=[(i*n+k,(i+1)*n+k,(i+1)*n+(k+1)%n,i*n+(k+1)%n) for i in range(len(ST)-1) for k in range(n)]+[tuple(range(n)),tuple((len(ST)-1)*n+k for k in range(n-1,-1,-1))]; p.add(V,F,'shoe9'); o=ob(p.make('shoe'),par=SH9); s=o.modifiers.new('u','SUBSURF'); s.levels=s.render_levels=2; p=P_(); V=[]; 
for y,w,h,_ in ST: V+=[(-w*1.10,y*1.03,0),(w*1.10,y*1.03,0),(w*1.10,y*1.03,.026),(-w*1.10,y*1.03,.026)]
p.add(V,[(4*i+k,4*(i+1)+k,4*(i+1)+(k+1)%4,4*i+(k+1)%4) for i in range(len(ST)-1) for k in range(4)]+[(3,2,1,0),tuple(4*(len(ST)-1)+k for k in range(4))],'show',False); o=ob(p.make('sole'),par=SH9); b=o.modifiers.new('b','BEVEL'); b.width=.006; b.segments=3; p=P_()
hz=lambda y:float(np.interp(y,[a[0] for a in ST],[a[2] for a in ST]))+.0225
for i in range(5): y=-.055+.020*i; z=hz(y); p.tube('lace',resample([(-.024,y,z-.005),(0,y+.004,z+.004),(.024,y+.010,z-.004)],[1]*3,14)[0],.0030,8); [p.lathe('spst',[(.0035,-.001),(.006,-.001),(.006,.002),(.0035,.002)],14,Matrix.Translation((s*.025,y+.004*(s>0),z-.004))) for s in(-1,1)]
KY,KZ=.036,hz(.036)+.008; ball_(p,'lace',(0,KY,KZ),.0068,14,(1.1,1,.9)); ob(p.make('lc'),par=SH9); LP=[Tube('lace',.0031,40) for _ in range(4)]
def mitt(s,mt='mitr'):
    e=empty(); p=P_(); p.tube(mt,resample([(0,0,0),(0,0,.05),(0,0,.12),(0,0,.17)],[1]*4,20)[0],list(np.interp(L_(0,1,20),[0,.35,.8,.93,1],[.044,.052,.050,.040,.020])),24); p.tube(mt,resample([(s*.030,-.0,.030),(s*.072,-.005,.070),(s*.082,-.008,.110)],[1]*3,14)[0],list(np.interp(L_(0,1,14),[0,.6,.9,1],[.028,.026,.020,.010])),18); o=ob(p.make('mt'),par=e); m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=.0045; m.use_smooth_shade=True; q=o.modifiers.new('s','SMOOTH'); q.factor=.6; q.iterations=8; o.scale=(1,.72,1); p=P_(); p.lathe('mitw',[(.046,-.085),(.050,-.080),(.050,-.004),(.045,.006),(.043,-.08)],32); r=ob(p.make('cf'),par=e); r.scale=(1,.76,1); return e
MI=[mitt(1),mitt(-1)]; PAD=empty(); p=P_(); p.rbox('bx9',(0,0,.02),(.30,.20,.04),.008,2); p.rbox('grnp',(-.06,-.02,.043),(.13,.09,.006),.002,1); [p.rbox('blk',(-.10+.03*i,-.04+.035*(i%2),.050),(.018,.014,.010),.002,1) for i in range(4)]; p.rbox('tap9',(.09,.03,.042),(.09,.05,.003),.001,1,Matrix.Rotation(.3,3,'Z')); 
for i,(mt,y) in enumerate((('wir1',.02),('wir2',.0),('wir3',-.02))): p.tube(mt,resample([(-.02,y-.01,.047),(.02,y*2,.075+.01*i),(.07,y*1.5+.02,.070-.004*i),(.13,y+.03,.043)],[1]*4,40)[0],.0032,10)
p.tube('lace',resample([(.03,-.07,.045),(.06,-.055,.058),(.045,-.045,.062),(.055,-.07,.056),(.10,-.08,.045)],[1]*5,40)[0],.0025,8); ob(p.make('pad'),par=PAD); HB=BSuit('pil',.011) if NEED&{'j4','j5'} else None
def off(): hide([SH9,PAD]+MI+[l.o for l in LP]); HB and HB.show(False)
def loops(t,j):
    for i,l in enumerate(LP):
        s=(-1,1)[i%2]; w=.003*math.sin(t*9+i)*j
        if i<2: P=[(0,KY,KZ),(s*.022,KY-.004,KZ+.016+w),(s*.050,KY+.002,KZ+.010+w),(s*.052,KY+.012,KZ-.006+w),(s*.024,KY+.006,KZ+.002),(0,KY,KZ)]
        else: P=[(0,KY,KZ),(s*.018,KY-.018,KZ+.002),(s*.038,KY-.030,KZ-.012+w),(s*.054,KY-.044,KZ-.034)]
        hide([l.o],False); l.set(resample(P,[1]*len(P),40)[0])
def j3(t,x,u):
    off(); hide([SH9]+MI,False); SH9.rotation_euler=(0,0,.10); k=smooth((t-243.2)/.8); f=math.sin(t*5.5)*k; g=math.sin(t*4.1+1)*k; loops(t,abs(f))
    for e,s in zip(MI,(-1,1)): e.location=(s*(.155-.070*k)+.010*f*s,KY-.02-.045*(1-k)+.008*g,KZ+.105+.06*(1-k)+.010*(f if s>0 else g)); e.rotation_euler=(pi-.55+.12*g,s*(.62+.10*f)*-1 if False else s*.50+.10*f,s*.25)
    q=smooth(u); cu((-.18+.16*q,-.74+.10*q,.42-.04*q),(0,.01,.10),42,t,.5)
ANIM['j3']=j3
def hnds(t,LW,RW,fing=.5): 
    act(HB.P.a,t,(0,.62,-1.02),0.,L=np.array(LW),R=np.array(RW),lean=.35,lk=(0,.3),feet=((.19,0),(-.19,0)),seed=2,crouch=.02); HB.show(True); HB.set()
def j4(t,x,u):
    off(); hide([PAD],False); PAD.rotation_euler=(0,0,0); gl=smooth((t-249.6)/.6); a=.012*math.sin(t*3.); 
    hnds(t,(.115+a*.5,.19,.135+.006*math.sin(t*4)),(-.105,.18+a*.4,.135+.006*math.sin(t*3.3)))
    if gl>.02:
        for e,s,h in zip(MI,(1,-1),HB.hands): hide([e],False); a_=HB.P.a; sd='Left' if s>0 else 'Right'; f_=np.array(a_.Pw[a_.I[sd+'HandFinger1']],float)-h; f_/=np.linalg.norm(f_); T_=np.array(a_.Pw[a_.I[sd[0]+'Thumb']],float)-h; x_=T_-f_*(T_@f_); x_=np.array([-s*1.,0,0]) if np.linalg.norm(x_)<1e-4 else x_/np.linalg.norm(x_); x_=x_*(1 if s>0 else -1)*(1 if s>0 else 1); y_=np.cross(f_,x_); e.matrix_world=Matrix.Translation(V3(h-f_*.012+np.array([0,-.05,.30])*(1-gl)))@Matrix((tuple(x_),tuple(y_),tuple(f_))).transposed().to_4x4()@Matrix.Scale(1.30,4)
    q=smooth(u); cu((-.22+.22*q,-.66+.04*q,.52),(0,.04,.09),40,t,.5)
ANIM['j4']=j4
def j5(t,x,u): off(); hide([PAD],False); a=.012*math.sin(t*3.); hnds(t,(.115+a*.5,.19,.135+.006*math.sin(t*4)),(-.105,.18+a*.4,.135+.006*math.sin(t*3.3))); q=smooth(u); cu((.2-.15*q,-.62+.08*q,.44),(0,.05,.10),42,t,.5)
ANIM['j5']=j5
