# above the seat: the trim lifts away and there it is
world((.02,.024,.035),.35); C=Cabin(0,4,sides=(1,),liner=False); LG=lights(5,1.6,1.0); LG.append(area((1.05,1.6,.95),(1,1.6,3),.8,6,(1,.92,.82),4)); HR_=2; Y=HR_*PIT-.16
for k in C.door:
    C.opendoor(k,1.75)
    for m in C.drop(k,3,.42): m.hang(8,-20,.0)
G=[Gen((PX-.03,r_*PIT-.16,PZ+.095),(0,0,-pi/2)) for r_ in(1,2,3)]; [g.set(0,0,cordto=(GL/2+.01,-.03,-.10)) for g in G]; g=G[1]
p=P_()
for i in range(5):   # structure in the cavity: ribs, a duct, wiring
    y=i*PIT+.20; p.rbox('primer',(1.10,y,PZ+.10),(1.1,.020,.17),.002,2)
    for k in range(5): p.lathe('alu',[(.016,-.011),(.016,.011)],20,Matrix.Translation((.66+k*.19,y,PZ+.12))@Matrix.Rotation(pi/2,4,'X'))
p.rbox('primer',(1.30,1.6,PZ+.10),(.012,5,.17),.002,2); p.rbox('blanket',(1.10,1.6,PZ+.182),(1.1,5,.012),.004,2)
for k in range(5): p.tube(('cord','red','black','cord','black')[k],[(1.22+.010*k+.004*math.sin(j*.9+k),-.4+j*.2,PZ+.150+.006*math.sin(j*1.3+k*2)) for j in range(23)],.0036,8)
p.rbox('alu',(PX+.02,1.6,PZ+.050),(.10,5,.004),.001,1); ob(p.make('ribs'))
tubes=[]
for r_ in(1,2,3):
    y=r_*PIT-.16
    for i in range(3): T_=Tube('tube',.0036,30); T_.bez((PX-.03+.03*(i-1),y+GL/2-.045,PZ+.115),(PX-.15,y+.17-.05*i,PZ+.14),(PX-.10+.085*i,y+.02,PZ+.13),(PX+(i-1)*.085,y+.0,PZ+.10),.01,i)
val=[]; vm=valance_mesh(PIT*1); C.val[1].hide_render=True
for i in range(5): val.append(ob(vm,(0,i*PIT-.16,0)))
Lc=area((.30,Y-.25,PZ+.30),(PX,Y,PZ+.08),.22,0,(1,.96,.90)); L2=area((.62,Y+.42,PZ+.16),(PX-.05,Y,PZ+.10),.08,0,(1,.72,.42)); L3=spot((.2,Y-.6,2.1),(PX,Y,PZ+.1),0,.5,(.75,.86,1),.05)
def lit(k): Lc.data.energy=5*k; L2.data.energy=1.6*k; L3.data.energy=30*k
def b1(t,x,u):
    k=smooth((t-8.45)/.95); [setattr(o,'location',(-.10*smooth(k*3)-.02*k,o.location[1],.42*smooth((k-.15)/.85))) for o in val]; lit(k); view(Vector((-.55+.50*smooth(u),Y-.55+.30*u,1.48+.13*smooth(u)))+hand(t,1.5),(PX-.1,Y-.01*u,1.585+.105*smooth(u)),30+9*smooth(u),3.5,1.25)
def b2(t,x,u):
    [setattr(o,'location',(-.12,o.location[1],.9)) for o in val]; lit(1); view(Vector((.43+.07*u,Y-.30+.34*smooth(u),PZ+.128-.015*u))+hand(t,.7),(PX-.03,Y+.01,PZ+.092),38,2.8,.62)
ANIM.update(b1=b1,b2=b2); EXPO=.7
