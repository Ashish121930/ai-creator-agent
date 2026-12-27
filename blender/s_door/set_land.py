"""short final and touchdown, door open"""
from jetlib import *
env('blouberg_sunrise_2_1k',.9,2.2); EXPO=-.1; SUN=bpy.data.lights.new('sun','SUN'); SUN.energy=2.6; SUN.color=(1,.93,.84); SUN.angle=.012; so=ob(SUN); so.rotation_euler=(.85,.25,.9)
for k in('navr','navg'): setem(MT[k],3.)
setem(MT['win'],.05); setem(MT['land'],20.); sm('rwy',(.055,.057,.062),.8,nor='carpet_n',ns=.25,nst=.4,grime=.3,gs=.05); sm('pnt',(.72,.72,.70),.7); sm('gras',(.075,.12,.035),1.,grime=.5,gs=.02); sm('gras2',(.10,.13,.05),1.,grime=.5,gs=.03); sm('bldg',(.42,.43,.45),.6,grime=.2,gs=.1); sm('leaf',(.035,.085,.02),.95,grime=.5,gs=.3); FC=(.62,.68,.74)
p=P_(); p.add([(-9000,-9000,-.2),(9000,-9000,-.2),(9000,9000,-.2),(-9000,9000,-.2)],[(0,1,2,3)],'gras',False); p.rbox('rwy',(0,0,-.05),(46,2400,.1),0,1); r=random.Random(4)
for s in(-1,1): p.rbox('pnt',(s*21,0,.01),(.9,2400,.02),0,1); [p.rbox('pnt',(s*(3+3.2*i),1120,.012),(1.8,45,.02),0,1) for i in range(6)]; p.rbox('pnt',(s*7,860,.012),(6,48,.02),0,1)
for i in range(-19,18): p.rbox('pnt',(0,i*60,.012),(.9,32,.02),0,1)
for i in range(150): x=r.choice((-1,1))*r.uniform(120,900); y=r.uniform(-2600,3600); w=r.uniform(60,260); p.rbox('gras2',(x*1.6,y,-.12),(w,w*r.uniform(.5,2),.1),0,1)
for i in range(46): x=r.choice((-1,1))*r.uniform(230,900); y=r.uniform(-1500,3300); p.rbox('bldg',(x,y,6),(r.uniform(24,90),r.uniform(20,70),r.uniform(8,26)),.2,1)
for i in range(240): x=r.choice((-1,1))*r.uniform(110,800); y=r.uniform(-1500,3400); h=r.uniform(5,9); p.cushion('leaf',(x,y,h*.55),(h*1.1,h*1.1,h),h*.4,None,0,3)
ob(p.make('land')); fogify(['rwy','pnt','gras','gras2','bldg','leaf'],500,5200,FC,.9)
J=empty(); ob(jet(),par=J); GM=ob(gear_mesh(),par=J)
# flaps down
p=P_()
for s in(-1,1): p.rbox('wing',(s*5.0,2.95,-1.10),(6.6,1.5,.12),.05,2,Matrix.Rotation(-.60,3,'X')); p.rbox('wing',(s*10.6,4.15,-.35),(4.2,1.1,.10),.04,2,Matrix.Rotation(-.55,3,'X'))
ob(p.make('flaps'),par=J)
# the open door, left side aft of the wing (+x is the left side)
em('inlit',(1,.62,.28),.55); q=[(a,b) for a,b in rr(.92,1.80,.16)]; f=lambda z:1.88*math.sqrt(max(0,1-(z/1.936)**2))
p=P_()
for w_,h_,z0,e_,m_ in((.92,1.80,.10,.022,'dark'),(.80,1.66,.08,.030,'inlit')):
    Z=np.linspace(-h_/2,h_/2,41); hw=[w_/2-(.16-math.sqrt(max(0,.16**2-max(0,abs(z)-(h_/2-.16))**2))) for z in Z]; V=[(f(z+z0)+e_,6.2+q*u,z+z0) for z,u in zip(Z,hw) for q in(-1,1)]; p.add(V,[(2*k,2*k+1,2*k+3,2*k+2) for k in range(40)],m_,False)
HOLE_=ob(p.make('hole'),par=J)
DO=empty((2.02,5.45,.10),par=J); p=P_(); V=[(f(z+.10)-f(.10)+k*.12,y*1.0-.46*0,z) for k in(0,1) for y,z in q]; n=len(q); p.add(V,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(k,n+k,n+(k+1)%n,(k+1)%n) for k in range(n)],'skinout',False); V=[(f(z+.10)-f(.10)+.125,y,z+.45) for y,z in rr(.24,.34,.09)]; p.add(V,[tuple(range(len(V)))],'dark',False); ob(p.make('door'),par=DO)
SL=empty((1.9,6.2,-.8),par=J); 
def put(p,pitch=0,roll=0,op=0.,t=0):
    J.location=p; J.rotation_euler=(-pitch,roll,0); hide([HOLE_],op<=0); DO.location=(1.80+.42*op,6.2-1.12*op,.10); DO.rotation_euler=(0,0,-.10*op+.02*math.sin(t*23)*op); hide([DO],op<=0)
SM=Puffs(50,(.62,.63,.66),.25); sq=np.random.default_rng(3).uniform(0,1,(50,4))
def e3(t,x,u): SM.off(); p=Vector((0,2650-72*x,213-3.6*x)); put(p,.04,.02*math.sin(x*1.3)); k=smooth(u); view(p+Vector((20-5*k,62-6*k,13-2*k)),p+Vector((0,-4,-3)),32)
ANIM['e3']=e3
def e5(t,x,u): SM.off(); p=Vector((0,2200-72*x,200-3.6*x)); o=smooth((t-42.55)/.18); o=min(1,o); put(p,.04+.02*math.sin(t*7)*o,.02*math.sin(t*9)*o,o,t); k=smooth(u); view(p+Vector((14-4*k,15.5-3*k,2.6)),p+Vector((1.4,5.6,.0)),34)
ANIM['e5']=e5
def e8(t,x,u):
    y=t-47.4; TD=.85; h=max(0,(TD-y)*3.2) if y<TD else .05*abs(math.sin((y-TD)*6))*math.exp(-3*(y-TD)); p=Vector((0,700-62*y+3*max(0,y-TD)**2,3.65+h)); put(p,.055*(1-smooth((y-TD)/1.)),0,1.,t); k=smooth(u); view(p+Vector((22-3*k,40-5*k,2.6+1.5*k)),p+Vector((0,0,1.)),31)
    if y>TD: a=y-TD; q=sq; s=np.where(q[:,0]>.5,1,-1); SM.set(np.stack([s*(2.86+.8*a*q[:,1]),700-62*TD+1.6-62*.12*q[:,2]*min(1,a*8)+6*a*q[:,3],.4+1.6*a*q[:,1]+.2],1),.35+1.5*a,.55*math.exp(-1.7*a),t)
    else: SM.off()
ANIM['e8']=e8
