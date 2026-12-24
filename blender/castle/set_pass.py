# a vaulted passage under the castle; Tom carries his straw towards the light of the hall
EXPO=1.3; blocks('pst',.70,.34,.014); PW=1.25; Lp=13.
for s in(-1,1): box('pst',(s*(PW+.4),Lp/2-2,1.1),(.8,Lp+6,2.2),STN)
n=14
for k in range(n):
    a,b=pi*k/n,pi*(k+1)/n; P=[(PW*math.cos(a),PW*.80*math.sin(a)+2.1),(PW*math.cos(b),PW*.80*math.sin(b)+2.1)]; bt('pst').add([Vector((x,y,z)) for y in(-5,Lp+1) for x,z in P],[(0,1,3,2)],STN)
for y in(1.2,4.8,8.4): # ribs
    for k in range(n): a,b=pi*k/n,pi*(k+1)/n; p,q=[Vector(((PW-.06)*math.cos(w),y,(PW*.80-.06)*math.sin(w)+2.1)) for w in(a,b)]; d=q-p; box('stone',(p+q)/2,(.16,.26,d.length+.02),(.33,.305,.27),rot=d.to_track_quat('Z','Y').to_matrix())
    for s in(-1,1): box('stone',(s*(PW-.06),y,1.05),(.16,.26,2.1),(.33,.305,.27))
box('flag',(0,Lp/2-2,-.05),(2.6,Lp+6,.1),(.19,.175,.155)); 
for s in(-1,1): box('pst',(s*(PW*.5+.36),Lp,1.7),(PW*.9,.5,3.4),STN)
box('pst',(0,Lp,2.95),(1.0,.5,1.2),STN)
def torch(s,y): cyl('wood',(s*(PW-.03),y,1.52),(s*(PW-.24),y,1.86),.024,(.10,.06,.035),seg=9); cyl('iron',(s*(PW-.20),y,1.80),(s*(PW-.255),y,1.90),.045,IR,r2=.055,seg=12); box('iron',(s*(PW-.02),y,1.58),(.03,.10,.14),IR)
TQ=[(-1,3.0),(1,6.6),(-1,10.2)]; [torch(*q) for q in TQ]; flush()
FT=[Fire((s*(PW-.25),y,1.84),.20,e=9,k=26,name='T%d'%i) for i,(s,y) in enumerate(TQ)]
straw(5200,4,lambda r:(r.normal(0,.55),r.uniform(-3,Lp+1),.004+abs(r.normal(0,.006)))); GL=light('AREA',(0,Lp+.7,1.4),(0,0,.9),75,(1,.50,.18),1.1,'door'); light('AREA',(0,-4.2,2.4),(0,3,1.),16,(.35,.52,1),1.4); sky((.004,.006,.012),(.004,.006,.012),.4)
HZ=haze((0,5,1.6),(2.5,18,3.3),.010,.045)
TOM=Person('boy',2,'short02',None,None,tunic=(.15,.10,.058)); 
def bun(): 
    r=np.random.default_rng(3); n=5200; a=r.uniform(0,2*pi,n); q=.17*np.sqrt(r.random(n)); x=r.normal(0,.21,n); it=iter(range(n)); straw_(n,x,q*np.cos(a)*.9,q*np.sin(a)*.8,r)
def straw_(n,x,y,z,r):
    l=r.uniform(.10,.24,n); w=r.uniform(.0016,.0032,n); d=np.stack([np.cos(r.normal(0,.30,n)),r.normal(0,.28,n),r.normal(0,.28,n)],1)*l[:,None]; s=np.cross(d,r.normal(size=(n,3))); s/=np.linalg.norm(s,axis=1,keepdims=True); s*=w[:,None]; c=np.stack([x,y,z],1); V=np.stack([c-d-s,c+d-s,c+d+s,c-d+s],1).reshape(-1,3); bt('straw').add([Vector(v) for v in V],[(4*i,4*i+1,4*i+2,4*i+3) for i in range(n)],(.40,.29,.13))
BUN=group(lambda:[bun(),cyl('cloth',(-.10,0,-.155),(-.10,0,.155),.004,(.3,.2,.1)),[cyl('sack',(x,.165*math.cos(a),.150*math.sin(a)),(x,.165*math.cos(a+.3),.150*math.sin(a+.3)),.008,(.32,.24,.14),seg=6) for x in(-.14,.14) for a in np.arange(0,6.28,.3)]])
def p1(t,f):
    HZ.default_value=(0,-.10*t,-.10*t); [q.frame(4+(int(t*24)+i*17)%140) for i,q in enumerate(FT)]; a=TOM.a; g=lambda s:walk(a,'07_01',s,.0,1.1,0,pi,t0=.4,speed=1.,carry='bundle',lk=(.06*math.sin(s),-.02),seed=4); warm(a,g,t); TOM.sync(); c,h=a.bund; BUN.location=tuple(c+np.array([0,.02,.05])); BUN.rotation_euler=(0,.03*math.sin(t*6),h); u=ease(t/5.); y=a.Pw[a.I['Head']][1]; view((.62-.15*u,-1.7+.55*t+(y-1.1)*.25,1.35-.25*u),(0,y+1.4,1.05),mix3((27,0,0),(30,0,0),u)[0],4,max(1,y+1.7),t,.010)
ANIM['p1']=p1
