"""air gauge, stopwatch, film clapper, black box"""
env('studio_small_03_1k',.75,1.0,*BG); EXPO=-.15; studio(1.); sm('til',(.80,.81,.82),.35,coat=.4); sm('ink',(.015,.02,.045),.5); em('gold',(1,.68,.04),1.3); sm('wtx',(.85,.88,.92),.4,emit=(.7,.8,.9,.35)); sm('rimm',(.10,.12,.16),.3,.5,coat=.5); sm('red9',(.80,.04,.025),.4,emit=(1,.03,.01,.25)); sm('grn9',(.05,.55,.16),.4,emit=(.02,.6,.1,.25)); sm('bbox',(.95,.24,.02),.42,coat=.4); em('qem',(1,.68,.04),1.3)
E9=empty(); p=P_(); p.lathe('rimm',[(0,-.10),(.80,-.10),(.86,-.04),(.86,.06),(.80,.09),(.765,.05)],72,Matrix.Rotation(pi/2,4,'X')); p.lathe('til',[(0,.045),(.77,.045)],72,Matrix.Rotation(pi/2,4,'X')); A0,A1=-2.2,2.2
def arc(p,mt,a0,a1,r0,r1,y): a=L_(a0,a1,40); V=[(r*math.sin(q),y,r*math.cos(q)) for r in(r0,r1) for q in a]; p.add(V,[(k,k+1,41+k,40+k) for k in range(39)],mt,False)
arc(p,'red9',A0,A0+.75,.56,.66,-.048); arc(p,'grn9',A0+.80,A1,.56,.66,-.048); [p.rbox('ink',(.70*math.sin(a),-.049,.70*math.cos(a)),(.016,.004,.07),0,1,Matrix.Rotation(a,3,'Y')) for a in L_(A0,A1,11)]; p.tube('spst',[(0,0,-.85),(0,0,-1.15)],.10,20); ob(p.make('gau'),par=E9); ND=empty((0,-.065,0),par=E9); q=P_(); q.rbox('ink',(0,0,.24),(.035,.012,.62),.004,1); q.lathe('gold',[(0,.03),(.06,.03),(.06,-.01),(0,-.01)],24,Matrix.Rotation(pi/2,4,'X')); ob(q.make('nd'),par=ND); GT=text3('GAS LEFT','ink',.105,.004,E9,(0,-.050,-.38),(pi/2,0,0))
TX={k:text3(s,mt,z,.012,None,(0,0,0),(pi/2,0,0)) for k,(s,mt,z) in dict(five=('5 MIN','gold',.30),q=('?','qem',.75),movie=('THE MOVIE','wtx',.20),panic=('FULL PANIC','wtx',.155),need=('HE WOULD NEED','gold',.155),never=('NEVER RAN OUT?','gold',.17)).items()}
CL=empty(); p=P_(); p.rbox('ink',(0,0,-.10),(1.25,.06,.80),.02,2); [p.rbox('wtx',(0,-.034,z),(1.12,.004,.012),0,1) for z in(-.05,-.25)]; p.rbox('wtx',(.0,-.034,-.36),(.012,.004,.2),0,1); [p.add([(x,-.034,.345),(x+.13,-.034,.345),(x+.19,-.034,.235),(x+.06,-.034,.235)],[(0,1,2,3)],'wtx',False) for x in(-.60,-.34,-.08,.18,.44)[:5] if x<.44]; ob(p.make('clap'),par=CL); TP=empty((-.60,0,.36),par=CL); p=P_(); p.rbox('ink',(.61,0,.065),(1.25,.06,.12),.015,2); [p.add([(x+.06,-.034,.12),(x+.19,-.034,.12),(x+.13,-.034,.01),(x,-.034,.01)],[(0,1,2,3)],'wtx',False) for x in(.0,.26,.52,.78,1.02)]; ob(p.make('ctop'),par=TP); TX['movie'].parent=None
BR=[ob(P_().rbox(mt,(0,0,.5),(.42,.16,1.),.03,2).make('br')) for mt in('red9','gold')]; BX=empty(); p=P_(); p.rbox('bbox',(0,0,0),(1.15,.62,.42),.035,3); p.lathe('bbox',[(0,-.36),(.24,-.35),(.26,-.32),(.26,.32),(.24,.35),(0,.36)],48,Matrix.Translation((.28,0,.42))@Matrix.Rotation(pi/2,4,'Y')); [p.rbox('refl',(x,-.313,0),(.05,.006,.42),0,1) for x in(-.44,-.18)]; p.tube('spst',[(-.56,-.1,.21),(-.56,-.1,.36),(-.56,.1,.36),(-.56,.1,.21)],.022,10); ob(p.make('bx'),par=BX); text3('FLIGHT RECORDER','ink',.075,.003,BX,(.18,-.316,.0),(pi/2,0,0))
def off(): hide([E9,CL,BX]+BR+list(TX.values()))
def put(o,loc,s=1.): hide([o],s<.02); o.location=loc; o.scale=(max(.01,s),)*3
def cu(a,b,lens,t,amp=2.): view(V3(a)+hand(t,amp),V3(b),lens)
def needle(v,t): ND.rotation_euler=(0,A0+(A1-A0)*v+.012*math.sin(t*23),0)
def h3(t,x,u):
    off(); g=smooth((t-193.2)/.45); put(CL,(0-3.4*g,0,0),1.); c=max(0,1-((t-191.35)/.16) if t>191.35 else 1); TP.rotation_euler=(0,-.55*min(1,c)*(t<191.6),0); CL.rotation_euler=(0,0,-.2+.1*math.sin(t)); put(TX['movie'],(0-3.4*g,-.06,-.72),bump(t,191.4,10,7)*(g<.9))
    if g>.02: put(E9,(-.55+3.4*(1-g),0,.05),.95); needle(.92-.92*smooth((t-193.6)/1.6),t); put(TX['five'],(.95+3.4*(1-g),-.05,.05),bump(t,193.75,10,7))
    q=smooth(u); cu((.3-.3*q,-4.6,.2),(0,0,0),37,t)
ANIM['h3']=h3
def j3(t,x,u):
    off(); g=smooth((t-251.7)/.5); put(E9,(-.0-1.25*g,0,.05),1.); needle(.95-.90*((x*.55)%1)**.9 if t<251.8 else .95-.93*smooth((t-252)/3.),t); put(TX['q'],(1.05,-.05,.05),bump(t,248.95+.7,10,7)*(1-g))
    h=(.55*smooth((t-253.6)/.7),1.02*smooth((t-252.2)/1.)); 
    for i,(b,v,xp) in enumerate(zip(BR,h,(1.75,.55))): hide([b],v<.01 or g<.5); b.location=(xp,0,-.55); b.scale=(1.25,1,max(.01,v*1.35)); 
    put(TX['need'],(.55,-.06,-.72),bump(t,252.3,10,7)*(g>.5)); put(TX['panic'],(1.75,-.06,-.72),bump(t,253.9,10,7)*(g>.5)); q=smooth(u); cu((.25-.25*q,-4.7,.25),(0.05,0,.0),36,t)
ANIM['j3']=j3
def j4(t,x,u): off(); put(E9,(0,0,.12),1.05); needle(.16+.05*smooth(x/3),t); put(TX['never'],(0,-.32,-.93),bump(t,260.7,10,7)); q=smooth(u); cu((-.5+.5*q,-3.9+.3*q,.25),(0,0,-.05),36,t)
ANIM['j4']=j4
def m3(t,x,u): off(); put(BX,(0,0,-.05),min(1.05,.6+.4*bump(t,358.6,9,7))); BX.rotation_euler=(0,0,-.75+.95*smooth(u)); cu((.0,-3.6+.2*u,.95),(0,0,.10),38,t)
ANIM['m3']=m3
