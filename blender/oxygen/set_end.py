# two more boxes to open
world((.16,.18,.22),.5); ob(P_().rbox('table',(0,0,-.02),(6,4,.04),.004,2).make('table')); ob(P_().rbox('psudark',(0,2.0,1.0),(8,.05,4),0,1).make('back')); sm('orange',(.78,.13,.012),.42,nor='plastic_n',ns=5,nst=.35,grime=.25,gs=1.4,coat=.15); sm('refl',(.80,.80,.78),.35); sm('blackt',(.012,.012,.013),.5); sm('seatp',(.70,.70,.68),.32,coat=.3); sm('blue_l',(.01,.05,.30),.08,coat=.6)
area((-.9,-1.0,1.5),(0,0,.2),.7,70,(1,.94,.86)); area((1.3,.8,.9),(0,0,.2),.4,44,(.62,.80,1)); area((0,-2.4,.8),(0,0,.25),1.6,40,(1,.97,.93)); area((0,1.4,.1),(0,2,1.2),1.,14,(.35,.55,.9)); LB=area((-.55,-.5,.9),(-.40,0,.1),.3,0,(1,.95,.88)); LT=area((.50,-.5,1.0),(.42,0,.2),.3,0,(1,.95,.88))
E1=empty((-.42,0,0),(0,0,.32)); p=P_(); p.rbox('orange',(-.02,0,.012),(.50,.20,.022),.006,3).rbox('orange',(.115,0,.11),(.20,.185,.17),.012,3); M_=Matrix.Translation((-.115,0,.115))@Matrix.Rotation(pi/2,4,'Y'); p.lathe('orange',[(0,-.105),(.070,-.105),(.082,-.098),(.085,-.085),(.085,.085),(.082,.098),(.070,.105),(0,.105)],56,M_); p.lathe('refl',[(.0856,-.055),(.0856,-.030)],56,M_); p.lathe('refl',[(.0856,.030),(.0856,.055)],56,M_)
for k in range(8): a=2*pi*k/8; p.lathe('steel',[(0,.008),(.006,.007),(.007,0)],6,M_@Matrix.Translation((.058*math.cos(a),.058*math.sin(a),-.105))@Matrix.Rotation(pi,4,'X'))
p.tube('orange',[(.235,-.0,.075),(.275,0,.075)],.030,28); p.lathe('refl',[(.0305,-.012),(.0305,.012)],28,Matrix.Translation((.258,0,.075))@Matrix.Rotation(pi/2,4,'Y')); p.tube('alu',[(.05,-.02,.195),(.05,-.02,.232),(.18,-.02,.232),(.18,-.02,.195)],.006,10)
for x in(-.24,.20): [p.lathe('steel',[(0,.006),(.007,.005),(.008,0)],6,Matrix.Translation((x,y,.023))) for y in(-.085,.085)]
p.rbox('refl',(.115,-.0935,.115),(.165,.002,.085),.002,1); ob(p.make('bbox'),par=E1)
def tx(s,loc,sz,par,mt='blackt'): cu=bpy.data.curves.new('t','FONT'); cu.body=s; cu.size=sz; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.space_line=.95; cu.materials.append(MT[mt]); cu.font=bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',check_existing=True); return ob(cu,loc,(pi/2,0,0),par)
tx('FLIGHT RECORDER\nDO NOT OPEN',(.115,-.0950,.115),.0145,E1)
E2=empty((.44,.02,0),(0,0,-.30)); p=P_(); sy=1.28
def ov(prof,mt,c=(0,0,0),seg=72): p.lathe(mt,prof,seg,Matrix.Translation(c)@Matrix.Diagonal((1,sy,1,1)))
ov([(.105,.0),(.115,.01),(.125,.10),(.165,.235),(.185,.285),(.190,.300),(.186,.306),(.150,.306)],'steel'); ov([(.150,.304),(.132,.27),(.085,.17),(.045,.105),(.036,.092),(.0,.088)],'steel'); ov([(.036,.0935),(0,.0930)],'blue_l'); ov([(.128,.312),(.126,.322),(.135,.332),(.165,.336),(.190,.330),(.197,.318),(.195,.308),(.128,.308)],'seatp')
L_=Matrix.Translation((0,.252,.325))@Matrix.Rotation(1.35,4,'X')@Matrix.Translation((0,.245,0))@Matrix.Diagonal((1,sy*.98,1,1)); p.lathe('seatp',[(0,.012),(.12,.013),(.175,.010),(.190,.003),(.192,-.004),(.185,-.010),(0,-.010)],72,L_)
for s in(-1,1): p.lathe('alu',[(0,-.025),(.012,-.025),(.012,.025),(0,.025)],16,Matrix.Translation((s*.07,.250,.325))@Matrix.Rotation(pi/2,4,'Y'))
p.rbox('shell',(0,.30,.13),(.30,.10,.26),.02,3); p.tube('steel2',[(0,.36,.10),(0,.46,.10),(.0,.50,.16),(0,.50,.30)],.028,16); p.lathe('blackt',[(0,.012),(.020,.010),(.024,0)],24,Matrix.Translation((.10,.249,.20))@Matrix.Rotation(pi/2,4,'X')); ob(p.make('toilet'),par=E2)
def t1(t,x,u): a=smooth((x-1.35)/1.3); LB.data.energy=11*(1-.6*a); LT.data.energy=13*a; view(Vector((-.62+.92*a,-1.02+.0*a,.42+.16*a))+hand(t,.7),Vector((-.42,0,.10)).lerp(Vector((.44,.05,.22)),a),40-3*a,4.5,1.05)
def t2(t,x,u): a=smooth(u); LB.data.energy=8; LT.data.energy=9; view(Vector((.0,-1.62-.22*a,.60+.05*a))+hand(t,.7),(.02,.05,.17),33,6,1.75)
ANIM.update(t1=t1,t2=t2); EXPO=.35
