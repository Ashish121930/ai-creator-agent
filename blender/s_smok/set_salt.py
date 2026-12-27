"""grain of salt next to the speck. 1 unit = 1 mm"""
env('studio_small_03_1k',.55,1.0,(.030,.110,.34),(.010,.030,.11)); area((3,-5,6),(0,0,0),2.5,260,(1,.95,.88)); area((-6,2,3.5),(0,0,0),3,170,(.5,.72,1)); area((1,6,1.5),(0,0,.3),2,150,(1,1,1))
sm('salt',(.90,.93,.97),.14,trans=.6,ior=1.5,coat=.6); sm('tblk',(.010,.022,.055),.28,coat=.5); em('hl2',(1,.72,.05),2.); sm('amb',(1.,.62,.12),.25,.7,emit=(1,.55,.08,.8))
p=P_(); p.rbox('tblk',(0,0,-.5),(60,60,1.),0,1); ob(p.make('tab')); r=random.Random(5)
def grain(s,loc,rz): p=P_(); p.rbox('salt',(0,0,s*.48),(s,s*.94,s*.96),s*.06,3); p.rbox('salt',(s*.03,-s*.02,s*.965),(s*.72,s*.70,s*.05),s*.015,2); return ob(p.make('g'),loc,(0,0,rz))
grain(.62,(-.22,0,0),.5); [grain(r.uniform(.35,.6),(r.uniform(-2.6,2.6),r.uniform(1.0,5.0),0),r.random()*3) for _ in range(20)]
Q=(.36,-.30,0); ob(P_().lathe('amb',[(.045*math.sin(a),.045-.045*math.cos(a)) for a in np.linspace(0,pi,16)],24).make('speck'),Q); RG=ob(P_().tube('hl2',[(.12*math.cos(a),.12*math.sin(a),.012) for a in np.linspace(0,2*pi,60)],.010,8,False).make('ring'),Q)
def b4(t,x,u): k=smooth(u); s=max(0,min(1.2,bump(t,12.30,12,8))); hide([RG],s<=.02); RG.scale=(s,)*3; c=V3((.03,-.08,.20)); view(orbit(c,4.2-1.2*k,-.35+.5*k,.50)+hand(t,1.),c,60,8.,None)
ANIM['b4']=b4
