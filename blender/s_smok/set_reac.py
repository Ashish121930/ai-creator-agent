"""reactor pool: blue glow under water"""
env('empty_warehouse_01_1k',.05,0,(.01,.05,.16),(.0,.10,.42)); em('chk',(.05,.42,1.),9.); em('chw',(.45,.80,1.),14.); sm('rod',(.35,.42,.50),.3,.9); sm('poolw',(.10,.22,.34),.5,grime=.2)
p=P_(); p.rbox('poolw',(0,0,-2.9),(9,9,.2),0,1); [p.rbox('poolw',(x,y,0),(.2 if x else 9,.2 if y else 9,7),0,1) for x,y in((-4.4,0),(4.4,0),(0,4.4))]
for i in range(-4,5):
    for j in range(-4,5):
        if i*i+j*j<20: p.rbox('rod',(i*.30,j*.30,-1.5),(.235,.235,2.2),.02,2); p.rbox('chw' if (i+j)%2 else 'chk',(i*.30,j*.30,-.395),(.15,.15,.02),.005,1); p.tube('rod',[(i*.30,j*.30,-.4),(i*.30,j*.30,-.16)],.03,8)
p.rbox('rod',(0,0,-2.66),(3.3,3.3,.18),.03,2); p.rbox('rod',(0,0,-.62),(3.2,3.2,.08),.02,2)
for a,b in((1.7,0),(-1.7,0),(0,1.7)): p.tube('rod',[(a,b,-2.6),(a,b,3)],.05,10)
ob(p.make('core')); point((0,0,-1.0),900,(.05,.35,1),.9); point((0,0,.3),500,(.10,.45,1),.6); point((0,-1.5,-1.6),420,(.05,.35,1),.5); PF=Puffs(60,(.04,.30,1.),1.0); q=np.random.default_rng(2).uniform(-1,1,(60,4)); BU=Dots('chw',.014,90,2); bq=np.random.default_rng(5).uniform(0,1,(90,4))
def b3(t,x,u): k=smooth(u); view(V3((-2.2+1.2*k,-3.9+.8*k,2.5-.6*k))+hand(t,3),V3((0,0,-.75)),30); PF.set(np.stack([q[:,0]*1.9,q[:,1]*1.9,-.9+q[:,2]*1.2+.1*np.sin(t+q[:,3]*9)],1),1.0+.5*np.abs(q[:,3]),.085,t*.3); f=(bq[:,0]+t*.35)%1; BU.set(np.stack([(bq[:,1]-.5)*2.6+.04*np.sin(t*4+bq[:,3]*20),(bq[:,2]-.5)*2.6,-.4+2.8*f],1))
ANIM['b3']=b3
