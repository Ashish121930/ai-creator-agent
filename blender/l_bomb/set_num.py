env('studio_small_03_1k',.75,1.0,*BG); EXPO=-.1; studio(1.); sm('rred',(.75,.04,.025),.4,coat=.3); sm('plat_',(.05,.08,.16),.45,coat=.3); sm('stre',(.10,.22,.48),.8,nor='weave_n',ns=9,nst=.3); em('airw',(.45,.85,1.),1.5); em('fire9',(1,.42,.05),2.2); sm('dirt9',(.40,.25,.13),.9); sm('til',(.80,.81,.82),.35,coat=.4); sm('ink',(.015,.02,.045),.5)
P1=Pax('teen') if any(j[0]=='c1' for j in JOBS) else None; B=BSuit('pil') if P1 else None; T=lambda s,mt,z,al='CENTER':text3(s,mt,z,.012,None,(0,0,0),(pi/2,0,0),al)
TX=dict(a=T('< 1%','rred',.34),b=T('~90%','okgr',.34),c=T('REGULAR CLOTHES','wtx',.10),d=T('IN THE SUIT','wtx',.10),e=T('CHANCE OF LIVING','wtx',.13)); BR=[ob(P_().rbox(mt,(0,0,.5),(.34,.16,1.),.03,2).make('br')) for mt in('rred','okgr')]; TR=[ob(P_().rbox('plat_',(0,.06,.75),(.40,.06,1.5),.03,2).make('tr')) for _ in range(2)]
CD=[]
def card(i,nm):
    e=empty(); p=P_(); p.rbox('plat_',(0,.03,0),(.78,.08,1.05),.06,3); p.rbox('gold' if False else 'wtx',(0,-.012,-.36),(.50,.006,.004),0,1); ob(p.make('cd'),par=e); text3(nm,'wtx',.105,.006,e,(0,-.02,-.42),(pi/2,0,0)); g=P_()
    if i==0: [g.tube('airw',[(-.34+r*math.cos(a),-.05,.06+r*math.sin(a)) for a in L_(-.62,.62,30)],.012+.010*k,8) for k,r in enumerate((.20,.36,.52))]
    if i==1: r9=np.random.default_rng(3); [g.add([tuple(np.array([.23*math.cos(k*1.05),-.06,.06+.23*math.sin(k*1.05)])*[1,1,1]+v) for v in r9.uniform(-1,1,(4,3))*.055],[(0,1,2),(0,2,3),(0,3,1),(1,3,2)],'spst',False) for k in range(6)]; [g.add([tuple(np.array([.03,-.06,.06])+v) for v in r9.uniform(-1,1,(4,3))*.10],[(0,1,2),(0,2,3),(0,3,1),(1,3,2)],'spst',False)]
    if i==2: g.rbox('dirt9',(0,-.05,-.18),(.58,.05,.14),.02,2); g.lathe('gold',[(0,-.20),(.11,-.06),(.05,-.06),(.05,.16),(0,.16)],24,Matrix.Translation((0,-.06,.14))@Matrix.Identity(4))
    if i==3: g.lathe('fire9',[(0,-.24),(.10,-.20),(.155,-.08),(.12,.08),(.05,.20),(0,.30)],30,Matrix.Translation((0,-.06,.06))@Matrix.Diagonal((1,.45,1,1))); g.lathe('gold',[(0,-.22),(.06,-.19),(.085,-.10),(.05,.02),(0,.10)],24,Matrix.Translation((0,-.12,.02))@Matrix.Diagonal((1,.4,1,1)))
    ob(g.make('ic'),par=e); return e
CD=[card(i,n) for i,n in enumerate(('AIR','METAL','GROUND','FIRE'))]; NN=[text3(str(i+1),'gold',.16,.006,c,(-.30,-.02,.40),(pi/2,0,0)) for i,c in enumerate(CD)]; CK=[check(.22) for _ in range(3)]
exec(open(DIR9+'/../l_diver/set_time.py').read().split("class Clock:")[1].join(["class Clock:",""]).split("CK=[Clock()")[0]) if any(j[0]=='l6' for j in JOBS) else None
def off(): hide(CD+CK+list(TX.values())+BR+TR); P1 and hide(P1.a.objs); B and B.show(False)
def c1(t,x,u):
    off(); act(P1.a,t,(-1.55,0,-.90),.15,seed=4,lk=(0,0)); hide(P1.a.objs,False); k=smooth((t-49.9)/.5); act(B.P.a,t,(.42,0,-.90),-.10,L=np.array([.92,-.12,.02]),R=np.array([-.08,-.12,.02]),feet=((.19,0),(-.19,0)),seed=2); B.show(t>49.85); t>49.85 and B.set()
    for i,(xp,t0,v,ks,kl) in enumerate(((-.72,46.5,.012,'a','c'),(1.38,51.3,.90,'b','d'))):
        s=smooth((t-t0)/.35); hide([TR[i],BR[i]],s<.02); TR[i].location=(xp,0,-.80); g=smooth((t-t0-.2)/1.1); BR[i].location=(xp,-.03,-.80); BR[i].scale=(1,1,max(.01,1.5*v*g)); put(TX[ks],(xp,-.12,-.80+1.5*v*g+.16+(.04 if i==0 else 0)),max(0,min(1.1,bump(t,t0+(1.2 if i==0 else .45),10,7)))); 
    q=smooth(u); cu((-.5+.5*q,-4.9+.25*q,.25),(-.1+.05*q,0,.08),36,t)
ANIM['c1']=c1
def cards(t,ts,s0=1.):
    for i,c in enumerate(CD): s=max(0,min(1.1,bump(t,ts[i],10,7))); put(c,((i-1.5)*.95,0,0),s*s0); c.rotation_euler=(0,0,.10*math.sin(t*1.3+i))
def d1(t,x,u): off(); cards(t,(65.1,65.45,65.8,66.15)); q=smooth(u); cu((.5-.5*q,-4.6+.2*q,.2),(0,0,0),37,t)
ANIM['d1']=d1
def h3(t,x,u): off(); cards(t,(209.15,209.95,210.5,211.45)); cu((-.3+.3*u,-4.5,.15),(0,0,0),37,t)
ANIM['h3']=h3
def l6(t,x,u):
    off(); s=x; CLK.set(0,None); put(CLK.e,(0,0,.05),1.1); a=0 if t<329.9 else 2*pi*.999*smooth((t-329.9)/1.9); CLK.h[1].rotation_euler=(0,a,0); CLK.h[0].rotation_euler=(0,.6,0); p=P_(); 
    if a>.02: L=L_(0,a,max(3,int(a*10))); V=[(0,-.0335,0)]+[(.40*math.sin(q),-.0335,.40*math.cos(q)) for q in L]; p.add(V,[(0,k+1,k+2) for k in range(len(L)-1)],'gold',False); old=CLK.w.data; CLK.w.data=p.make('wd'); bpy.data.meshes.remove(old)
    put(TB9,(0,-.05,-.86),max(0,min(1.1,bump(t,328.4,10,7)))*(t<329.7)); put(TB8,(0,-.05,-.86),max(0,min(1.1,bump(t,330.3,10,7)))*(t>329.7)); q=smooth(u); cu((.35-.35*q,-4.1,.15),(0,0,-.06),36,t)
if any(j[0]=='l6' for j in JOBS): sm('rimm',(.10,.12,.16),.3,.5,coat=.5); CLK=Clock(); TB9=T('LESS THAN A BLINK','rred',.17); TB8=T('YOU: ~1 MINUTE','gold',.17); ANIM['l6']=l6; TX['x']=TB9; TX['y']=TB8
