"""1945: a tall tower in fog, a bomber coming out of it"""
os.environ['TMB']='40'; FC=(.50,.53,.57); env('rooitou_park_1k',.55,2.,FC,FC); sm('lime',(.46,.43,.38),.85,grime=.25,gs=.05); sm('winb',(.05,.055,.065),.3,coat=.4); sm('olive',(.20,.20,.13),.55,grime=.2); sm('nose',(.35,.42,.46),.08,alpha=.5,coat=1); em('flash',(1,.55,.18),0.)
def tower(p,x,y,k=1.,h0=0):
    T=[(40,28,0,20),(32,23,20,90),(28,20,90,230),(24,17,230,290),(18,14,290,318),(9,9,318,338),(5.5,5.5,338,352)]
    for w,d,a,b in T:
        p.rbox('lime',(x,y,(a+b)/2*k-h0),(w*k,d*k,(b-a)*k),.4*k,1)
        if b<=318:
            n=int(w/2.4)
            for i in range(n):
                q=-w/2+(i+.5)*w/n; [p.rbox('winb',(x+q*k,y+s*(d/2+.02)*k,(a+b)/2*k-h0),(1.0*k,.12*k,(b-a-1.6)*k),0,1) for s in(-1,1)]
            n=int(d/2.4)
            for i in range(n): q=-d/2+(i+.5)*d/n; [p.rbox('winb',(x+s*(w/2+.02)*k,y+q*k,(a+b)/2*k-h0),(.12*k,1.0*k,(b-a-1.6)*k),0,1) for s in(-1,1)]
    for z in range(6,318,4):
        w,d=[(w,d) for w,d,a,b in T if a<=z<b][0]; p.rbox('lime',(x,y,z*k-h0),((w+.24)*k,(d+.24)*k,1.5*k),0,1)
    p.tube('lime',[(x,y,350*k-h0),(x,y,382*k-h0)],[1.6*k,.4*k],12)
p=P_(); tower(p,0,0); r=random.Random(3)
for i in range(60):
    x,y=r.uniform(-260,260),r.uniform(-60,330)
    if abs(x)<34 and abs(y)<40 or (y<30 and abs(x)<60): continue
    h=r.uniform(40,150); w=r.uniform(22,42); p.rbox('lime',(x,y,h/2),(w,w*r.uniform(.7,1.2),h),.5,1); n=int(w/4); [p.rbox('winb',(x-w/2+(j+.5)*w/n,y-w*.62,h/2),(1.8,w*.02+.3,h-6),0,1) for j in range(n)]
ob(p.make('city'))
def bomber():
    p=P_(); q=Matrix.Rotation(-pi/2,4,'X')   # nose toward +y
    p.lathe('olive',[(0,8.2),(.5,7.9),(.95,6.9),(1.15,5.0),(1.18,1),(1.0,-3),(.62,-6.5),(.25,-8.2),(0,-8.3)],28,q); p.lathe('nose',[(0,8.35),(.55,8.0),(1.0,6.95),(1.02,6.6)],24,q); p.rbox('nose',(0,3.9,1.12),(1.3,2.0,.75),.3,4)
    for s in(-1,1):
        V=[(0,2.6,-.1),(s*3.3,2.4,.1),(s*10.3,1.3,.35),(s*10.3,.1,.35),(s*3.3,-.9,.1),(0,-1.1,-.1)]; o=[(a,b,c+.16) for a,b,c in V]+[(a,b,c-.16) for a,b,c in V]; F=[(0,1,2,3,4,5),(11,10,9,8,7,6)]+[(k,6+k,6+(k+1)%6,(k+1)%6) for k in range(6)]; p.add(o,F if s<0 else [f[::-1] for f in F],'olive',False)
        p.lathe('olive',[(0,4.6),(.55,4.4),(.78,3.6),(.75,1.0),(.45,-2.2),(0,-3.0)],22,Matrix.Translation((s*3.1,0,-.15))@q); [p.rbox('blk',(s*3.1+1.05*math.cos(a)*0,4.7,-.15),(3.7,.05,.16),.02,1,Matrix.Rotation(a,3,'Y')) for a in(0.3,1.35,2.4)]; p.rbox('olive',(s*2.9,-7.6,1.05),(.16,1.7,2.3),.07,2)
    p.rbox('olive',(0,-7.6,.45),(6.0,1.5,.16),.06,2); return ob(p.make('b25'))
PL=bomber(); fogify(['lime','winb'],70,420,FC,.93); fogify(['olive','blk'],70,300,FC,.95); PF=Puffs(26,(.50,.53,.57),.75); PO=Puffs(60,(1.,.36,.05),1.5); PS=Puffs(70,(.05,.05,.052),.03); ro=np.random.default_rng(8).uniform(0,1,(70,5)); r2=np.random.default_rng(4).uniform(0,1,(26,5)); FLs=point((0,-16,286),0.,(1,.55,.2),6.)
def fog(t,sz,al,box): P=np.stack([box[0]+(r2[:,0]-.5)*box[3]+3*t*(r2[:,3]-.3),box[1]+(r2[:,1]-.5)*box[4],box[2]+(r2[:,2]-.5)*box[5]],1); PF.set(P,sz*(.6+.8*r2[:,4]),al,t*.12)
HZ=287.
def e1(t,x,u): PL.location=(0,0,-900); k=smooth(u); view(V3((-95+20*k,-215,120+45*k))+hand(t,30),V3((0,0,208+20*k)),30); fog(t,34,.30,(0,-60,150,300,60,260)); PO.off(); PS.off(); FLs.data.energy=0
ANIM['e1']=e1
TH_=36.62
def e2(t,x,u):
    y=t-34.6; d=(TH_-t)*62.; PL.location=(.0,-14-max(d,-3),HZ+min(6,max(0,d)*.05)); PL.rotation_euler=(0,.06*math.sin(t*2),0); PL.hide_render=t>TH_+.02; k=smooth(u); h=t-TH_
    view(V3((62-8*k,-118+10*k,HZ-12+4*k))+hand(t,20*(1+3*math.exp(-3*h)*(h>0))),V3((4,-10-34*(1-smooth(y/1.9)),HZ-2)),32)
    if h<0: fog(t,13,.20,(10,-55,HZ-5,130,40,90)); PO.off(); PS.off(); FLs.data.energy=0
    else:
        PF.off(); f=math.exp(-2.6*h); FLs.data.energy=2.2e5*f; s=ro[:60]; a=s[:,0]*2*pi; R_=15*(1-np.exp(-3.2*h))*(.2+.8*s[:,1]); PO.set(np.stack([R_*np.cos(a),-15-R_*s[:,2],HZ+R_*np.sin(a)*.8+3*h],1),1.6+5.5*(1-math.exp(-3*h))*(.4+s[:,4]),.85*smooth(h/.05)*math.exp(-3.0*max(0,h-.10)),t*.3); s=ro; a=s[:,0]*2*pi; R_=17*(1-np.exp(-2.4*h))*(.2+.8*s[:,1]); PS.set(np.stack([R_*np.cos(a)*.9,-15.5-R_*.8*s[:,2],HZ+R_*np.sin(a)*.6+9*h*(1+s[:,3])],1),2.+8*(1-math.exp(-2*h))*(.4+s[:,4]),.72*smooth((h-.10)/.35),t*.2)
ANIM['e2']=e2
