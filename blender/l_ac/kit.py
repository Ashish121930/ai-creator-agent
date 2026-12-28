BG=((.030,.110,.34),(.006,.018,.075)); L_=np.linspace; M_FIX=[]; NEED={j[0] for j in JOBS}
sm('blk',(.02,.02,.022),.45); sm('rub',(.012,.012,.013),.7); sm('spst',(.66,.67,.69),.28,1); sm('wtx',(.85,.88,.92),.4,emit=(.7,.8,.9,.35)); em('gold',(1,.68,.04),1.3); em('redem',(1,.03,.015),2.2); sm('okgr',(.05,.62,.18),.35,coat=.4,emit=(.02,.7,.12,.5)); sm('arr',(1.,.75,.05),.3,emit=(1,.7,.03,.7)); sm('ahot',(1.,.22,.02),.3,emit=(1,.16,.01,1.1)); sm('acol',(.1,.6,1.),.3,emit=(.08,.6,1,1.2)); em('dhot',(1,.24,.03),2.0); em('dcol',(.30,.75,1.),1.8); em('dwat',(.15,.50,1.),1.8); em('sunb',(1,.72,.16),2.6)
sm('brk1',(.33,.115,.070),.85,nor='brick_n',ns=1.6,nst=.8,grime=.25,gs=.5); sm('brk2',(.42,.18,.10),.85,nor='brick_n',ns=1.6,nst=.8,grime=.2,gs=.5); sm('brk3',(.27,.13,.09),.85,nor='brick_n',ns=1.6,nst=.8,grime=.25,gs=.5); sm('brst',(.34,.20,.13),.8,nor='carpet_n',ns=1.,nst=.3,grime=.2,gs=.6); sm('limes',(.62,.56,.46),.8,nor='carpet_n',ns=1.,nst=.3,grime=.15,gs=.6); sm('wodd',(.17,.085,.040),.5,nor='brushed_n',ns=2.,nst=.35,coat=.2); sm('wodm',(.40,.215,.095),.6,nor='brushed_n',ns=2.,nst=.4,coat=.1); sm('wodl',(.58,.38,.20),.65,nor='brushed_n',ns=2.,nst=.4); sm('whtp',(.80,.78,.72),.45,coat=.2); sm('iron',(.06,.062,.066),.5,.5); sm('gln',(.035,.05,.07),.08,coat=1.); em('glw',(1,.62,.24),2.2); sm('glc',(.80,.92,1.),.02,alpha=.10,coat=1.); sm('plas',(.60,.52,.40),.85,nor='carpet_n',ns=.6,nst=.2,grime=.2,gs=.6); sm('cobl',(.20,.19,.18),.8,nor='brick_n',ns=2.6,nst=1.,grime=.3,gs=.4); sm('walk',(.44,.42,.38),.85,grime=.25,gs=.6); sm('mats',(.62,.58,.48),.9,nor='weave_n',ns=8,nst=.4); sm('blu9',(.14,.20,.34),.9,nor='weave_n',ns=8,nst=.5); sm('red9',(.42,.10,.07),.9,nor='weave_n',ns=8,nst=.5); sm('grn9',(.18,.26,.15),.9,nor='weave_n',ns=8,nst=.5); sm('lin9',(.76,.73,.66),.9,nor='weave_n',ns=8,nst=.4); sm('hatk',(.05,.04,.035),.85); sm('hats',(.68,.55,.30),.8,nor='weave_n',ns=20,nst=.6); sm('icem',(.62,.86,1.),.06,alpha=.62,coat=1.,emit=(.20,.5,.8,.12)); sm('icec',(.88,.95,1.),.25,coat=.8,emit=(.4,.6,.8,.10)); sm('leaf',(.045,.12,.03),.9,grime=.4,gs=.6); sm('papr',(.86,.84,.78),.8); sm('ink',(.02,.03,.06),.6)
def arrow_(L=1.,r=.12,mt='arr'): o=ob(P_().lathe(mt,[(0,L),(r*2.2,L-r*3.2),(r,L-r*3.2),(r,0),(0,0)],32).make('a')); o.visible_shadow=False; return o
def aimz(o,a,b,k=1.): a,b=V3(a),V3(b); o.rotation_mode='QUATERNION'; o.location=a; o.rotation_quaternion=(b-a).to_track_quat('Z','Y'); o.scale=(k,)*3
def studio(k=1.,c=(0,0,0),s=1.): a=s; return [area((c[0]+1.6*a,c[1]-3.0*a,c[2]+2.4*a),c,1.1*a,110*k*a*a,(1,.95,.88)),area((c[0]-2.4*a,c[1]-1.9*a,c[2]+.8*a),c,1.1*a,65*k*a*a,(.5,.72,1)),area((c[0]+.8*a,c[1]+2.5*a,c[2]+1.6*a),c,1.*a,60*k*a*a,(1,.8,.6))]
def cu(a,b,lens,t,amp=2.,fs=None): view(V3(a)+hand(t,amp),V3(b),lens,fs)
def put(o,loc,s=1.): hide([o],s<.02); o.location=loc; o.scale=(max(.01,s),)*3
def pp(t,t0,k=10,d=7): return max(0,min(1.1,bump(t,t0,k,d)))
def cross(sz=1.,mt='redem'): p=P_(); [p.rbox(mt,(0,0,0),(sz*1.5,.05*sz,.17*sz),.02*sz,2,Matrix.Rotation(q*pi/4,3,'Y')) for q in(1,-1)]; return ob(p.make('x'))
def ball_(p,mt,c,r,n=20,sc=(1,1,1)): return p.lathe(mt,[(r*math.sin(q),-r*math.cos(q)) for q in L_(0,pi,n)],n+8,Matrix.Translation(c)@Matrix.Diagonal((*sc,1)))
def win_(p,x,y,z,w,h,s=-1,g='gln',fr='whtp',sill='limes'):
    """a sash window in a wall that faces s*y"""
    p.rbox(g,(x,y+s*.02,z),(w,.05,h),0,1); [p.rbox(fr,(x+dx,y+s*.06,z),(.07,.07,h+.07),.01,1) for dx in(-w/2,w/2)]; [p.rbox(fr,(x,y+s*.06,z+dz),(w+.07,.07,.07),.01,1) for dz in(-h/2,0,h/2)]; p.rbox(fr,(x,y+s*.05,z),(.03,.05,h),0,1); p.rbox(sill,(x,y+s*.09,z-h/2-.08),(w+.26,.20,.09),.012,1); p.rbox(sill,(x,y+s*.05,z+h/2+.13),(w+.30,.12,.19),.012,1)
class Man:
    """a period person: hat, boots, skirt"""
    def __init__(s,name,hat=None,boots=None,col=None):
        s.P=Pax(name,col,name+'c' if col else None); s.a=a=s.P.a; s.sk=a.skirt; s.o=[o for o in a.objs if o is not a.skirt]; s.hat=None; s.bt=None
        if hat is not None:
            p=P_(); H=s.hat=empty()
            if hat==0: p.lathe('hatk',[(.150,.006),(.152,.012),(.118,.006),(.104,.010),(.103,.050),(.094,.090),(.065,.118),(.03,.127),(0,.129)],40)
            elif hat==1: p.lathe('hats',[(.098,0),(.104,.02),(.135,.048),(.130,.066),(.09,.080),(0,.085)],36); p.cushion('hats',(0,-.115,.010),(.17,.10,.018),.008,None,0,8)
            elif hat==2: p.lathe('hats',[(.175,.004),(.177,.012),(.112,.012),(.106,.016),(.106,.095),(.100,.102),(0,.102)],44); p.lathe('hatk',[(.1075,.016),(.1085,.045)],44)
            o=ob(p.make('hat'),par=H); o.scale=(.94,1.10,1.)
        if boots: s.bt=ob(bpy.data.meshes.new('bts'))
        s.all=s.o+[s.hat,s.bt]; s.show(True)
    def show(s,v): hide(s.o+[s.hat,s.bt],not v); s.sk and setattr(s.sk,'hide_render',not v)
    def fit(s):
        a=s.a; J=lambda b:np.array(a.Pw[a.I[b]],float)
        if s.hat: R=a.R[a.I['Head']].astype(float); c=J('Head')+R@(np.array([0,-.012,.118])*a.k); s.hat.matrix_world=Matrix.Translation(Vector(c))@Matrix(R.tolist()).to_4x4()@Matrix.Rotation(-.06,4,'X')@Matrix.Scale(a.k**.5,4)
        if s.bt:
            p=P_()
            for sd in('Left','Right'): K,F,T=J(sd+'Leg'),J(sd+'Foot'),J(sd+'ToeBase'); d=(K-F)/np.linalg.norm(K-F); e=T-F; h=np.array([e[0],e[1],0]); h/=np.linalg.norm(h)+1e-6; k=a.k; p.tube('hatk',[F+d*.17*k,F+d*.05*k,F+[0,0,-.015]],[.062*k,.054*k,.056*k],16); p.tube('hatk',resample([F-h*.055*k+[0,0,-.045*k],F+h*.03*k+[0,0,-.030*k],T,T+h*.085*k+[0,0,.004]],[1]*4,16)[0],list(np.interp(L_(0,1,16),[0,.3,.7,1],[.040*k,.052*k,.046*k,.024*k])),16)
            old=s.bt.data; s.bt.data=p.make('bts'); bpy.data.meshes.remove(old)
        return s
    def act(s,t,loc,rz,**k):
        if s.sk: s.a.resetskirt()
        act(s.a,t,loc,rz,**k); return s.fit()
    def sit(s,t,loc,rz=0.,**k): s.sk and setattr(s.sk,'hide_render',True); s.P.sit(t,loc,rz,**k); return s.fit()
    def walk(s,cn,t,x,y,z,h,**k):
        f=lambda q:walk(s.a,cn,q,x,y,z,h,**k)
        if s.sk: warm(s.a,f,t)
        else: f(t)
        return s.fit()
def sky(top,bot,st=.5,hdr='spruit_sunrise_1k',rot=1.2): env(hdr,st,rot,top,bot)
def tint_people(): pass
