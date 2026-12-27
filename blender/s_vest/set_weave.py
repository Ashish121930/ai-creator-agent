"""threads up close: the tip pushes, crossing yarns stretch"""
env('studio_small_03_1k',.75,1.0,*BG); EXPO=-.1; area((.12,-.40,.35),(0,0,0),.2,3.0,(1,.95,.88)); area((-.38,-.25,.12),(0,0,0),.2,2.0,(.5,.72,1)); area((.1,.35,.25),(0,0,0),.2,1.6,(1,.8,.6))
sm('yn1',(.92,.62,.09),.5,nor='brushed_n',ns=60,nst=.5,sheen=.3); sm('yn2',(.74,.43,.04),.5,nor='brushed_n',ns=60,nst=.5,sheen=.3); sm('ynh',(1.,.20,.02),.45,emit=(1,.12,.01,.35)); N=26; SP=.0042; HW=N*SP/2; TB=[]; m=130
for fam in(0,1):
    for i in range(N): c=(i-N/2+.5)*SP; TB.append((Tube('ynh' if abs(c)<.0075 else('yn1' if fam else 'yn2'),.00185,m) ,fam,i,c))
B=Bullet(.0062); B.o.rotation_euler=(-pi/2,0,0); s_=np.linspace(-HW*1.02,HW*1.02,m)
def surf(x,z,d): r=np.hypot(x,z); return d*np.exp(-(np.maximum(0,r-.0035)/.0165)**1.25)
def d3(t,x,u):
    y=t-29.45; d=0 if y<0 else .030*(1-math.exp(-1.7*y))
    for o,fam,i,c in TB:
        w=.00125*np.cos(pi*(s_/SP+.5*N-.5+i+fam)); sl=1.0; X_,Z_=(s_,np.full(m,c)) if fam==0 else (np.full(m,c),s_); pull=d*.16*np.exp(-(c/.010)**2)*np.sign(s_)*np.minimum(1,np.abs(s_)/HW); 
        P=np.stack([X_-(pull if fam==0 else 0),surf(X_,Z_,d)+w,Z_-(pull if fam==1 else 0)],1); o.set(P)
    B.set(.16*smooth(y/1.8) if y>0 else 0); B.o.location=(0,-.0062+min(0,y)*.10+(d if y>0 else 0)-.0004,0); q=smooth(u); view(orbit((0,.010,0),.205-.03*q,.62-.28*q,.42-.12*q)+hand(t,.05),V3((0,.012,0)),50)
ANIM['d3']=d3
