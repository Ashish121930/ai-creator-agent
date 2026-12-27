"""pendent sprinkler, real size, hangs along -z from the ceiling at z=0. cut version opens y<0"""
sm('brs',(.86,.62,.26),.22,1,nor='plastic_n',ns=30,nst=.06); sm('chr',(.82,.83,.85),.16,1); sm('brsec',(.80,.52,.16),.45,.2); sm('cap',(.80,.45,.12),.35,1); sm('plate',(.80,.81,.82),.25,.2,coat=.4); sm('pipe',(.45,.02,.015),.35,coat=.4); sm('pipein',(.16,.17,.19),.5,.3); sm('pipesec',(.55,.57,.62),.5)
sm('bulb',(1,1,1),.02,trans=1.,ior=1.45,alpha=.35,coat=1.,spec=1.); sm('redl',(.85,.004,.01),.06,coat=.8,emit=(1,.01,.01,.18)); sm('bub',(1,.88,.86),.08,coat=1.,emit=(1,.75,.72,.35)); sm('wat',(.03,.30,.85),.05,alpha=.62,coat=1.,emit=(.02,.25,.9,.12)); sm('watd',(.70,.86,1.),.05,alpha=.62,coat=1.,emit=(.55,.78,1.,.20)); sm('shard',(.95,.97,1.),.03,alpha=.55,coat=1.,spec=1.)
ZB0,ZB1=-.0215,-.0443   # bulb between the cap and the screw
def bulbprof(r,k=1.): 
    u=np.linspace(0,1,40); z=ZB0+(ZB1-ZB0)*u; w=np.minimum(1,np.minimum(u/.14,(1-u)/.20)); rr=r*np.sqrt(np.clip(1-(1-w)**2,0,1))*(1-.0*u); return [(max(0,a),b) for a,b in zip(rr,z)][::-1]
class Head:
    def __init__(s,cut=False,loc=(0,0,0),body='brs',par=None,lite=False):
        s.e=e=empty(loc,par=par); sg=24 if lite else 56
        if cut: x=Sol([body,'pipein','brsec']); x.add(cyl_(0,0,-.004,.022,.0130,56,.001)); x.add(P_().lathe('steel',[(0,-.012),(.0150,-.012),(.0165,-.010),(.0165,-.004),(0,-.004)],6)); x.add(cyl_(0,0,-.0170,-.011,.0105,48)); x.sub(cyl_(0,0,-.03,.03,.0066,40)); x.cut((0,-.25,0),(1,.5,1)); s.b=x.done(e,.6)
        else:
            p=P_()
            pr=[(.0066,-.0170),(.0105,-.0170),(.0105,-.012)]; p.lathe(body,pr,sg); p.lathe(body,[(0,-.012),(.0150,-.012),(.0165,-.010),(.0165,-.004),(.0130,-.004)],6,sharp=True); th=[(.0130,-.004)]
            for i in range(9): z=-.003+i*.0024; th+=[(.0135,z),(.0118,z+.0012)]
            p.lathe(body,th+[(.0118,.022),(0,.022)],sg); s.b=ob(p.make('body'),par=e)
        p=P_()
        for sd in(-1,1): q,_=resample([(sd*.0095,0,-.015),(sd*.0135,0,-.024),(sd*.0138,0,-.036),(sd*.0100,0,-.045),(sd*.0035,0,-.0495)],[1]*5,30); p.tube(body,q,[.0021]*30,12)
        p.lathe(body,[(0,-.0440),(.0030,-.0440),(.0052,-.0470),(.0052,-.0520),(0,-.0520)],24)
        N_=12; z=-.0535; V=[];F=[]     # toothed deflector
        for k in range(N_*4): a=2*pi*k/(N_*4); r=.0178 if k%4 in(0,1) else .0115; V+=[(r*math.cos(a),r*math.sin(a),z-(.0018 if k%4 in(0,1) else 0)),(r*math.cos(a),r*math.sin(a),z-.0011-(.0018 if k%4 in(0,1) else 0))]
        m=N_*4; V+=[(0,0,z),(0,0,z-.0011)]; F=[(2*k,2*((k+1)%m),2*m) for k in range(m)]+[(2*k+1,2*m+1,2*((k+1)%m)+1) for k in range(m)]+[(2*k,2*k+1,2*((k+1)%m)+1,2*((k+1)%m)) for k in range(m)]; p.add(V,F,body,False); p.lathe(body,[(0,-.0565),(.0032,-.0565),(.0040,-.0555),(.0040,-.0530),(0,-.0530)],20); s.fr=ob(p.make('frame'),par=e)
        p=P_().lathe('cap',[(0,-.0216),(.0030,-.0216),(.0036,-.0205),(.0080,-.0195),(.0080,-.0172),(.0062,-.0168),(.0062,-.0140),(0,-.0140)],40); s.cap=ob(p.make('cap'),par=e)
        s.bulb=ob(P_().lathe('bulb',bulbprof(.0031),40).make('bulb',True),par=e); s.liq=ob(P_().lathe('redl',[(a,b) for a,b in bulbprof(.00245)],32).make('liq',True),par=e); s.bb=ob(P_().lathe('bub',[(math.sin(a),-math.cos(a)) for a in np.linspace(0,pi,16)],24).make('bubble'),par=e); s.esc=ob(P_().lathe('plate',[(.0170,-.0002),(.0400,-.0002),(.0405,-.0012),(.0330,-.0062),(.0190,-.0070),(.0170,-.006)],56).make('esc'),par=e); s.shd=None; s.bubble(1.)
    def bubble(s,k,wob=0.): r=.00165*max(.02,k); s.bb.scale=(r,r,r*1.2); s.bb.location=(.00018*wob,-.00245+.60*r,-.0262+.0012*(1-k)); hide([s.bb],k<=.03)
    def intact(s,v=True): hide([s.bulb,s.liq,s.bb],not v)
    def shatter(s,x):
        """x = slow-motion seconds after the break"""
        if s.shd is None:
            r=np.random.default_rng(4); s.shd=[]; 
            for i in range(70): a=r.uniform(0,2*pi); z=r.uniform(ZB1+.001,ZB0-.001); L=r.uniform(.0012,.0034); p=P_(); w=L*r.uniform(.35,.8); q=np.array([(0,0,0),(w,.0002,L*.2),(w*.7,0,L),(-.1*w,.0002,L*.8)]); q=np.r_[q,q+[0,.0004,0]]; p.add(q,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'shard',False); o=ob(p.make('sh'),par=s.e); s.shd.append((o,V3((.0031*math.cos(a),.0031*math.sin(a),z)),V3((math.cos(a)*r.uniform(.05,.17),math.sin(a)*r.uniform(.05,.17),r.uniform(-.05,.05))),r.uniform(-14,14,3)))
            s.rd=Streaks('redl',160,.00055,s.e); s.rq=r.uniform(0,1,(160,5))
        for o,p0,v,w in s.shd: hide([o],x<=0); o.location=p0+v*(1-math.exp(-3.2*x))/3.2*2.2+V3((0,0,-.10*x*x)); o.rotation_euler=[k*x*.6 for k in w]
        s.rd.o.hide_render=x<=0
        if x>0: q=s.rq; a=q[:,0]*2*pi; v=np.stack([np.cos(a)*(.03+.16*q[:,1]),np.sin(a)*(.03+.16*q[:,1]),-.06+.12*q[:,2]],1); f=(1-math.exp(-3*x))/3*2; P=np.stack([.002*np.cos(a),.002*np.sin(a),ZB1+(ZB0-ZB1)*q[:,3]],1)+v*f+[0,0,-.12*x*x]; s.rd.set(P,v*math.exp(-3*x)+[0,0,-.24*x],.02)
class Lighter:
    def __init__(s,loc=(0,0,0),k=1.):
        s.e=empty(loc,sc_=k) if False else empty(loc); p=P_(); p.rbox('chr',(0,0,-.028),(.036,.013,.036),.0025,4); p.rbox('chr',(0,0,-.0085),(.0355,.0125,.0025),.0008,2); p.rbox('chr',(-.0005,0,-.0005),(.022,.0095,.015),.0012,2)
        for i in range(3): p.lathe('dark',[(0,.0049),(.0014,.0049)],14,Matrix.Translation((-.006+.0055*i,0,.001))@Matrix.Rotation(pi/2,4,'X'),sharp=True)
        p.lathe('steel2',[(0,.0035),(.0042,.0035),(.0042,-.0035),(0,-.0035)],20,Matrix.Translation((.0125,0,-.001))@Matrix.Rotation(pi/2,4,'X'),sharp=True); p.tube('strap',[(0,0,.002),(0,0,.0085)],.0013,10)
        q=Matrix.Translation((-.0185,0,-.0075))@Matrix.Rotation(-1.95,4,'Y'); s0=len(p.v); p.rbox('chr',(.018,0,.0115),(.036,.013,.021),.0025,4); p.v[s0:]=[tuple(q@V3(v)) for v in p.v[s0:]]; ob(p.make('lighter'),par=s.e); s.f=Flame('flz',.030,.0052,0,s.e); s.f.o.location=(0,0,.0055); s.f2=Flame('flz',.021,.0034,2,s.e); s.f2.o.location=(0,0,.0055); s.L=point((0,0,0),.05,(1,.55,.2),.006); s.L.parent=s.e; s.L.location=(0,0,.02)
    def set(s,loc,t,k=1.): s.e.location=loc; s.f.set(t,k); s.f2.set(t+3,k); s.L.data.energy=.055*k*(1+.12*math.sin(t*19)+.08*math.sin(t*31))
flamemat('flz',2.1)
def umbrella(S_,q,t,t0,c,v0=3.2,floor=-9.,g=6.5,L=.016,near=0.):
    """water leaving a deflector at c since t0"""
    n=S_.n; life=1.25; age=((q[:,0]+t/life)%1)*life; born=t-age; ok=born>t0; a=q[:,1]*2*pi; el=-.15-.95*q[:,2]**1.6; sp=v0*(.7+.45*q[:,3]); v=np.stack([np.cos(a)*np.cos(el)*sp,np.sin(a)*np.cos(el)*sp,np.sin(el)*sp],1); P=np.array(c)+np.stack([np.cos(a),np.sin(a),0*a],1)*.016+v*age[:,None]+np.stack([0*a,0*a,-.5*g*age**2],1); vv=v+np.stack([0*a,0*a,-g*age],1); S_.set(P,vv,L,ok&(P[:,2]>floor)&(np.linalg.norm(P-np.array(cam.location),axis=1)>near)); S_.o.hide_render=False
