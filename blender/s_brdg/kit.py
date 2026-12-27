from moves import walk,warm
sm('blk',(.02,.02,.022),.45); sm('rub',(.012,.012,.013),.7); sm('spst',(.60,.61,.63),.32,1); sm('tim1',(.40,.21,.085),.7,nor='brushed_n',ns=2.2,nst=.5,grime=.3,gs=1.2); sm('tim2',(.31,.155,.060),.75,nor='brushed_n',ns=2.2,nst=.5,grime=.3,gs=1.2); sm('timc',(.80,.46,.17),.55,nor='brushed_n',ns=3,nst=.3); sm('ston',(.40,.37,.33),.85,nor='carpet_n',ns=1.2,nst=.5,grime=.3,gs=.8); sm('ston2',(.33,.31,.285),.85,nor='carpet_n',ns=1.2,nst=.5,grime=.3,gs=.8); sm('iron',(.09,.095,.10),.5,.6); sm('mud',(.15,.095,.058),.8,nor='carpet_n',ns=1.,nst=.8,grime=.4,gs=.7,coat=.12); sm('mudc',(.36,.22,.12),.8,nor='carpet_n',ns=.8,nst=.4,grime=.3,gs=.5); sm('hat1',(.05,.04,.035),.85); sm('hat2',(.17,.13,.09),.85); em('lmpf',(1,.70,.30),14.); sm('arr',(1.,.75,.05),.3,emit=(1,.7,.03,.7)); sm('ablu',(.1,.6,1.),.3,emit=(.08,.6,1,1.3)); em('airb',(.45,.88,1.),1.5); em('redg',(1,.05,.02),5.)
BG=((.030,.110,.34),(.006,.018,.075))
def arrow_(L=1.,r=.12,mt='arr'): return ob(P_().lathe(mt,[(0,L),(r*2.2,L-r*3.2),(r,L-r*3.2),(r,0),(0,0)],32).make('a'))
def hat(P,kind=0):
    """0 derby, 1 flat cap"""
    H=empty(); p=P_()
    if kind==0: p.lathe('hat1',[(.150,.006),(.152,.012),(.118,.006),(.104,.010),(.103,.050),(.094,.090),(.065,.118),(.03,.127),(0,.129)],40); p.lathe('blk',[(.1045,.012),(.1055,.030)],40)
    else: p.lathe('hat2',[(.098,0),(.104,.02),(.135,.048),(.130,.066),(.09,.080),(0,.085)],36); p.cushion('hat2',(0,-.115,.010),(.17,.10,.018),.008,None,0,8)
    o=ob(p.make('hat'),par=H); o.scale=(.94,1.10,1.)
    def put():
        a=P.a; R=a.R[a.I['Head']].astype(float); c=np.array(a.Pw[a.I['Head']])+R@np.array([0,-.012,.118]); H.matrix_world=Matrix.Translation(Vector(c))@Matrix(R.tolist()).to_4x4()@Matrix.Rotation(-.06,4,'X')
    return H,put
class Boots:
    def __init__(s,P): s.P=P; s.o=ob(bpy.data.meshes.new('bts'))
    def set(s,v=True):
        hide([s.o],not v)
        if not v: return
        a=s.P.a; J=lambda b:np.array(a.Pw[a.I[b]],float); p=P_()
        for sd in('Left','Right'):
            K,F,T=J(sd+'Leg'),J(sd+'Foot'),J(sd+'ToeBase'); d=(K-F)/np.linalg.norm(K-F); e=T-F; e/=np.linalg.norm(e); h=np.array([e[0],e[1],0]); h/=np.linalg.norm(h)+1e-6; p.tube('hat1',[F+d*.17,F+d*.05,F+[0,0,-.015]],[.062,.054,.056],16); p.tube('hat1',resample([F-h*.055+[0,0,-.045],F+h*.03+[0,0,-.030],T+[0,0,.0],T+h*.085+[0,0,.004]],[1]*4,16)[0],list(np.interp(np.linspace(0,1,16),[0,.3,.7,1],[.040,.052,.046,.024])),16)
        old=s.o.data; s.o.data=p.make('bts'); bpy.data.meshes.remove(old)
class Shovel:
    def __init__(s): 
        p=P_(); p.tube('timc',[(0,0,0),(0,0,-1.0)],.017,14); p.tube('timc',[(-.055,0,0),(.055,0,0)],.015,12); V=[(-.10,.0,-.98),(.10,.0,-.98),(.115,-.02,-1.16),(.0,-.035,-1.32),(-.115,-.02,-1.16)]; p.add([(a,b+d,c) for d in(0,.006) for a,b,c in V],[(0,1,2,3,4),(9,8,7,6,5)]+[(k,5+k,5+(k+1)%5,(k+1)%5) for k in range(5)],'iron',False); p.tube('iron',[(0,0,-.86),(0,-.004,-1.04)],[.021,.014],12); s.o=ob(p.make('shov')); q=P_(); q.cushion('mud',(0,.045,-1.14),(.20,.09,.24),.04,None,.01,8); s.d=ob(q.make('dirt'),par=s.o)
    def at(s,H,B,face,load): z=-(V3(B)-V3(H)).normalized(); y=V3(face); y=(y-z*y.dot(z)).normalized(); x=y.cross(z); s.o.matrix_world=Matrix.Translation(V3(H))@Matrix((x,y,z)).transposed().to_4x4(); hide([s.d],load<.3); s.d.scale=(1,1,1)
def dig(P,sh,t,loc,rz,ph=0.,rate=.62,hp=None,seed=1):
    """one shovel stroke after another"""
    u=(t*rate+ph)%1.; a=smooth(u/.22) if u<.22 else 1.; push=smooth((u-.0)/.2)*(1-smooth((u-.30)/.12)); lift=smooth((u-.34)/.22)*(1-smooth((u-.80)/.18)); toss=smooth((u-.56)/.10)*(1-smooth((u-.78)/.14)); c,s_=math.cos(rz),math.sin(rz); W=lambda x,y,z:np.array(loc)+np.array([c*x-s_*y,s_*x+c*y,z])
    H=np.array([.16,-.30,1.02-.10*push])*(1-lift)+np.array([.26,-.12,.86])*lift; B=np.array([-.02,-.86,.10-.17*push])*(1-lift)+np.array([-.20,-1.12,.66])*lift; B=B+toss*np.array([-.40,.10,.24]); d=B-H; d/=np.linalg.norm(d); B=H+d*1.30; HW=W(*H); BW=W(*B); act(P.a,t,loc,rz,L=W(*(H+d*.05+np.array([.0,.075,.045]))),R=W(*(H+d*.52+np.array([-.02,.075,.045]))),lean=.42-.24*lift+.08*push,crouch=.05+.05*push-.02*lift,feet=((.17,-.20),(-.15,.16)),lk=(-.10-.25*toss,.20),seed=seed,twist_=-.12-.28*toss,lp=(.9,.4,-.2),rp=(-.9,.4,-.2),mor={'squint':.35},fist=.9); hp and hp(); up=W(0,-.3,1.2)-W(0,0,0); sh.at(HW,BW,(0,0,1) if False else tuple(-np.array([0,0,-1.])+0*up),1. if .30<u<.62 else 0.)
