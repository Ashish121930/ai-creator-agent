# investigators' view: cans that slid out of place
world((.16,.18,.21),.5); p=P_(); p.rbox('primer',(0,.09,.0),(5,.01,.36),.001,1); p.rbox('blanket',(0,.02,.135),(5,.30,.012),.004,2); p.rbox('alu',(0,.0,-.062),(5,.13,.004),.001,1); p.rbox('primer',(0,-.055,-.052),(5,.004,.022),.001,1)
for i in range(11):
    x=-2.4+i*.48; p.rbox('primer',(x,.03,.02),(.012,.14,.20),.002,2)
    for k in range(9): p.lathe('alu',[(0,.002),(.004,.0014),(.0052,0)],8,Matrix.Translation((x+.03,.084,-.12+k*.032))@Matrix.Rotation(pi/2,4,'X'))
for k in range(4): p.tube(('red','black','cord','black')[k],[(-2.5+j*.12,.070-.004*k,.095+.012*k+.008*math.sin(j*.7+k)) for j in range(43)],.0034,8)
ob(p.make('bay')); X=[-1.68+.48*i for i in range(7)]; OFF=[0,.052,-.040,.066,.060,-.03,.06]; TW=[0,.022,-.018,.026,.026,-.015,.02]; GS=[]
for i,x in enumerate(X): g=Gen((x+.0,0,0),straps=False); q=ob(Gen.st,(x,0,0),sc=(1,1.07,1.07)); g.set(0,0,cordto=(GL/2+.03,0,-.14)); GS.append(g)
FL=spot((0,-.9,.2),(0,0,0),34,.55,(1,.95,.86),.012,.5); area((.3,-1.0,.7),(0,0,0),.9,5,(.62,.76,1)); area((0,-1.6,.1),(0,0,0),1.6,11,(.92,.95,1)); rm=area((-1,.0,.6),(0,0,0),.3,2,(1,.6,.3))
def c3(t,x,u):
    for i,g in enumerate(GS):
        k=1.; 
        if i==4: k=smooth((t-31.85)/.75)*1.; 
        g.e.location=(X[i]+OFF[i]*k,-.0005*k,-.0012*k); g.e.rotation_euler=(9*OFF[i]*k,TW[i]*.5*k,TW[i]*k)
    cx=-.62+.95*smooth(u*.95+.03); view(Vector((cx-.10,-.52,.13))+hand(t,1.1),(cx+.06,0,-.005),36,3.5,.55); FL.location=(cx-.30,-.75,.26); aim(FL,(cx+.02+.10*math.sin(2.2*t),0,0))
ANIM.update(c3=c3); EXPO=.75
