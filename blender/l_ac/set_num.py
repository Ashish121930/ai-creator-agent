"""single objects on the blue stage"""
env('studio_small_03_1k',.75,1.0,*BG); EXPO=-.1; studio(1.); sm('acm',(.66,.67,.66),.35,coat=.3); sm('acd',(.05,.05,.05),.5); sm('bil',(.86,.87,.86),.7); sm('bilb',(.04,.18,.45),.6); sm('dsk',(.72,.74,.76),.25,.8); sm('frd',(.80,.80,.76),.25,coat=.8); sm('chrm',(.80,.81,.83),.18,1.); em('fila',(1,.55,.14),22.); sm('hank',(.80,.78,.72),.9,nor='weave_n',ns=12,nst=.4); T=lambda s,mt,z,al='CENTER':text3(s,mt,z,.010,None,(0,0,0),(pi/2,0,0),al); C=JOBS[0][0]
def acunit(par): 
    q=P_(); q.rbox('acm',(0,0,0),(1.5,1.0,.92),.05,3); q.rbox('acd',(-.18,-.50,.04),(1.0,.02,.66),.01,1); [q.rbox('acm',(-.18,-.512,-.25+.072*k),(1.0,.02,.030),.006,1) for k in range(9)]; q.rbox('acm',(.55,-.505,.04),(.32,.02,.66),.02,2); [q.lathe('spst',[(0,0),(.065,0),(.055,.05),(0,.05)],24,Matrix.Translation((.55,-.51,z))@Matrix.Rotation(pi/2,4,'X')) for z in(-.10,.16)]; return ob(q.make('ac'),par=par)
AC=empty(); acunit(AC); XX=cross(1.15); BL=empty(); q=P_(); q.rbox('bil',(0,0,0),(1.25,.012,1.65),.004,1); q.rbox('bilb',(0,-.008,.66),(1.25,.006,.33),0,1); [q.rbox('ink',(-.27+.0*k,-.008,.32-.10*k),(.50-.07*(k%3),.004,.022),0,1) for k in range(4)]; [q.rbox('bilb',(-.42+.14*k,-.008,-.55+.5*h),(.09,.005,h),0,1) for k,h in enumerate((.16,.14,.2,.34,.46,.40,.22))]; ob(q.make('bill'),par=BL); text3('ELECTRIC BILL','wtx',.115,.003,BL,(0,-.014,.66),(pi/2,0,0)); AMT=[text3(f'${v}','bilb',.24,.004,BL,(.30,-.014,.18),(pi/2,0,0)) for v in(214,198,181,167,152)]; UPM=[text3(f'${v}','bilb',.24,.004,BL,(.30,-.014,.18),(pi/2,0,0)) for v in(96,118,143,171,204,238)]
MT9=empty(); q=P_(); q.lathe('chrm',[(.50,-.02),(.52,.05),(.50,.10),(.46,.10),(.46,-.02)],50,Matrix.Rotation(pi/2,4,'X')); q.lathe('bil',[(0,-.01),(.47,-.01)],50,Matrix.Rotation(pi/2,4,'X')); q.rbox('acd',(0,-.02,.20),(.52,.02,.13),.01,1); q.rbox('acd',(0,.10,-.42),(.56,.18,.34),.03,2); ob(q.make('mtr'),par=MT9); WH=empty((0,-.045,-.08),par=MT9); q=P_(); q.lathe('dsk',[(0,-.010),(.30,-.010),(.30,.010),(0,.010)],50); q.rbox('redem',(0,-.29,0),(.05,.03,.024),0,1); ob(q.make('wh'),par=WH); DG=[text3(str(k),'gold',.105,.002,MT9,(-.19+.095*k,-.045,.20),(pi/2,0,0)) for k in range(5)]
TS=empty(); q=P_(); q.lathe('bil',[(0,-.10),(.60,-.10),(.66,-.04),(.66,.0),(0,.0)],70,Matrix.Rotation(-pi/2,4,'X')@Matrix.Scale(1,4)); q.lathe('acd',[(0,.115),(.48,.115),(.50,.10)],60,Matrix.Rotation(pi/2,4,'X')); ob(q.make('th'),par=TS); TV=[text3(f'{v}°','wtx',.36,.004,TS,(0,-.13,0),(pi/2,0,0)) for v in(74,75,76,77,78)]; RA=[ob(P_().rbox('gold',(.565*math.sin(a),-.115,.565*math.cos(a)),(.018,.02,.07),0,1,Matrix.Rotation(a,3,'Y')).make('tk'),par=TS) for a in L_(-2.2,2.2,41)]; UP4=T('+4°F','gold',.42); SAME=T('SAME COMFORT','okgr',.17)
ICB=[]; r=random.Random(4)
if C in('e10','c9'):
    q=P_(); q.rbox('icem',(0,0,0),(1.,1.,1.),.05,3); q.rbox('icec',(0,0,0),(.50,.55,.60),.12,3); IM=q.make('ice'); 
    for lv in range(9):
        n=9-lv
        for i in range(n):
            for j in range(max(1,n-3)): ICB.append((ob(IM),((i-(n-1)/2)*.265,(j-(max(1,n-3)-1)/2)*.265+.3,-.95+.215*lv),lv))
    LB=[T(s,'gold',.25) for s in('27,000 lb','54,000 lb','81,000 lb','108,000 lb')]; ED=T('OF ICE. EVERY DAY.','wtx',.14); PAP=[ob(P_().rbox('papr',(0,0,.006*k),(1.1,.8,.004),0,1).make('pp')) for k in range(26)]; FP=T('FOR PAPER.','gold',.24); MLT=ob(bpy.data.meshes.new('m')); PUD=ob(P_().lathe('icem',[(0,0),(1.,0),(1.02,.01),(.98,.022),(0,.026)],50).make('pud')); HR=T('1 HOUR','gold',.30)
FRG=empty((-.95,0,-.1)); BUL=empty((1.0,0,.05))
if C=='i2':
    q=P_(); q.rbox('frd',(0,0,0),(1.0,.72,1.5),.07,4); q.rbox('frd',(0,-.38,.0),(.94,.05,1.42),.05,3); q.rbox('chrm',(.36,-.43,.05),(.05,.06,.30),.02,2); [q.tube('chrm',[(a,b,-.75),(a*1.05,b*1.05,-1.0)],[.04,.025],12) for a in(-.42,.42) for b in(-.27,.27)]; [q.lathe('frd',[(.40-.0,.74+.075*k),(.43,.76+.075*k),(.43,.79+.075*k),(.40,.81+.075*k)],50) for k in range(6)]; q.lathe('frd',[(0,.74),(.36,.74),(.36,1.2),(.30,1.26),(0,1.27)],50); ob(q.make('fr'),par=FRG); q=P_(); q.lathe('glc',[(.0,-.42),(.16,-.42),(.18,-.30),(.30,-.02),(.36,.20),(.33,.40),(.20,.54),(.05,.60),(.02,.68),(0,.70)],50,sharp=False); q.lathe('bras' if 'bras' in MT else 'gold',[(0,-.78),(.09,-.76),(.17,-.70),(.17,-.42),(0,-.42)],40); [q.tube('chrm',[(.172*math.cos(a),.172*math.sin(a),-.70+.24*a/12.6) for a in L_(0,12.6,80)],.012,8)]; [q.tube('spst',[(s*.05,0,-.42),(s*.05,0,-.06),(s*.14,0,.02)],.007,8) for s in(-1,1)]; q.tube('fila',[(-.14+.28*k/60,.035*math.sin(k*.9),.02+.30*math.sin(pi*k/60)) for k in range(61)],.008,8); ob(q.make('bu'),par=BUL); point((1.0,-.1,.15),7,(1,.66,.3),.1); QM=T('OR','gold',.26)
def off(): hide([AC,XX,BL,MT9,TS,UP4,SAME]+[o for o,_,_ in ICB]); C in('e10','c9') and hide(LB+[ED,FP,MLT,PUD,HR]+PAP); C=='i2' or hide([FRG,BUL])
def a6(t,x,u): off(); hide([AC],False); k=smooth((t-21.2)/.35); AC.rotation_euler=(0,0,-.55+.45*u); s=pp(t,21.25); put(XX,(0,-1.0,0),s); q=smooth(u); cu((.4-.4*q,-5.4+.6*q,.45),(0,0,0),37,t)
ANIM['a6']=a6
def bill(t,V,ts): hide([BL],False); i=sum(t>a for a in ts); [hide([o],j!=min(i,len(V)-1)) for j,o in enumerate(V)]; [hide([o]) for o in(UPM if V is AMT else AMT)]
def a9(t,x,u): off(); bill(t,AMT,(31.0,31.35,31.7,32.05)); BL.rotation_euler=(0,0,.35-.35*u); BL.location=(0,0,0); q=smooth(u); cu((-.4+.4*q,-5.0+.7*q,.2),(0,0,.0),38,t)
ANIM['a9']=a9
def f6(t,x,u): off(); hide([MT9],False); WH.rotation_euler=(0,0,-t*(5+9*u)); MT9.location=(-.85,0,0); BL.location=(.75,0,0); BL.rotation_euler=(0,0,-.12); bill(t,UPM,(252.1,252.5,252.9,253.3,253.7)); q=smooth(u); cu((.3-.3*q,-5.6+.6*q,.15),(0,0,0),37,t)
ANIM['f6']=f6
def d8(t,x,u): off(); hide([TS],False); v=min(4,max(0,int((t-162.4)/.22)+1 if t>162.4 else 0)); [hide([o],i!=v) for i,o in enumerate(TV)]; [hide([o],i>16+v*3.0) for i,o in enumerate(RA)]; put(UP4,(1.35,-.1,.18),pp(t,163.35)); put(SAME,(1.42,-.1,-.24),pp(t,164.6)); k=smooth((t-163.1)/.5); q=smooth(u); cu((.4*k-.4+.3*q,-4.3-.3*k,.12),(.55*k,0,0),38,t)
ANIM['d8']=d8
def c9(t,x,u):
    off(); o=ICB[0][0]; hide([o],False); m=smooth(u*1.05); o.location=(0,0,-.55+.55*(1-.72*m)-.0); o.scale=(1.1*(1-.45*m),1.1*(1-.45*m),1.1*(1-.72*m)); o.rotation_euler=(0,0,.5+.2*u); hide([PUD],False); PUD.location=(0,0,-.56); PUD.scale=(.5+.75*m,.5+.75*m,1.); put(HR,(0,-.7,.82),pp(t,112.15)); q=smooth(u); cu((.3-.3*q,-4.8,.9),(0,0,.05),37,t)
ANIM['c9']=c9
def e10(t,x,u):
    off(); n=len(ICB); k=(t-224.3)/4.0; pa=t>230.95
    for i,(o,c,lv) in enumerate(ICB): y=t-(224.3+3.9*i/n); hide([o],y<0 or pa); z=max(0,.9-4.5*y*y) if y>0 else 0; o.location=(c[0],c[1],c[2]+z); o.scale=(.255,.255,.205)
    if not pa: j=min(3,int(max(0,k)*4)); [put(l,(0,-1.25,1.28),1. if i==j and t>224.9 else 0) for i,l in enumerate(LB)]; put(ED,(0,-1.25,.98),pp(t,229.2))
    else: [(hide([o],False),setattr(o,'location',(0,0,-.35))) for o in PAP]; put(FP,(0,-.5,.42),pp(t,231.05))
    q=smooth(u); cu((1.8-2.2*q,-6.4,.95-.3*pa),(0,0,.18 if not pa else 0),33 if not pa else 42,t)
ANIM['e10']=e10
def i2(t,x,u): off(); s=pp(t,293.05); put(FRG,(-.95,0,-.15),s); put(BUL,(1.05,0,.05),pp(t,294.25)); put(QM,(.18,-.3,0),pp(t,294.1)); FRG.rotation_euler=(0,0,.35-.15*u); BUL.rotation_euler=(0,0,.4*u); cu((.2-.2*u,-5.6,.25),(.05,0,.05),37,t)
ANIM['i2']=i2
