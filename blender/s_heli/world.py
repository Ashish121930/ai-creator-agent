env('spruit_sunrise_1k',.95,2.4,(.055,.20,.62),(.80,.86,.90)); EXPO=-.05; SUN=bpy.data.lights.new('sun','SUN'); SUN.energy=3.; SUN.color=(1,.92,.82); SUN.angle=.012; so=ob(SUN); so.rotation_euler=(.80,.35,.3)
sm('gras',(.10,.15,.045),1.,grime=.5,gs=.012); sm('leaf',(.035,.080,.022),.95,grime=.4,gs=.25); sm('dirt',(.24,.19,.13),1.,grime=.4,gs=.05); sm('hpad',(.11,.115,.125),.85); sm('pntw',(.62,.62,.62),.6); FC=(.70,.74,.76)
import cv2; _r=np.random.default_rng(8); NG=150; GS=3000.; hz=np.zeros((NG,NG),np.float32)
for k,w in((5,120),(9,60),(20,18),(45,5)): hz+=w*cv2.resize(_r.uniform(-1,1,(k,k)).astype(np.float32),(NG,NG),interpolation=cv2.INTER_CUBIC)
ax=np.linspace(-GS,GS,NG); XX,YY=np.meshgrid(ax,ax); dd=np.hypot(XX,YY); hz=(hz+60)*np.clip((dd-90)/700,0,1)**1.3; hz+=np.clip((dd-1700)/1000,0,1)**1.2*(330+130*cv2.resize(_r.uniform(-1,1,(26,26)).astype(np.float32),(NG,NG),interpolation=cv2.INTER_CUBIC)); V=[(float(x),float(y),float(z)) for x,y,z in zip(XX.ravel(),YY.ravel(),hz.ravel())]; F=[(j*NG+i,j*NG+i+1,(j+1)*NG+i+1,(j+1)*NG+i) for j in range(NG-1) for i in range(NG-1)]; sm('gra2',(.17,.20,.055),1.,grime=.5,gs=.012); sm('gra3',(.045,.085,.028),1.,grime=.5,gs=.02); sm('crop',(.30,.23,.07),1.,grime=.4,gs=.02); sm('watr',(.012,.055,.085),.07)
_pc=cv2.resize(_r.integers(0,70,(48,48)).astype(np.float32),(NG-1,NG-1),interpolation=cv2.INTER_NEAREST)
_kind=lambda f: ['gras','gras','gra2','gra3','crop','gras','dirt'][int(_pc[f//(NG-1),f%(NG-1)])%7]
p=P_(); [p.add(V,[q for i,q in enumerate(F) if _kind(i)==k],k) for k in('gras','gra2','gra3','crop','dirt')]; ob(p.make('ground')); p=P_()
for i in range(520):
    d=45+1100*_r.random()**1.6; a=_r.uniform(0,2*pi); x,y=d*math.cos(a),d*math.sin(a); g=cv2.remap(hz,np.float32([[(x+GS)/(2*GS)*(NG-1)]]),np.float32([[(y+GS)/(2*GS)*(NG-1)]]),cv2.INTER_LINEAR)[0,0]; h=_r.uniform(7,14); w=h*_r.uniform(.20,.27); T=Matrix.Translation((x,y,float(g)-.3))@Matrix.Rotation(_r.uniform(0,6),4,'Z'); [p.lathe('leaf',[(0,h*z0-.10*h),(w*q,h*z0),(w*q*.42,h*(z0+.17)),(0,h*(z0+.36))],9,T) for z0,q in((.10,1.),(.30,.80),(.49,.58),(.66,.36))]
ob(p.make('trees'))
def _gz(x,y): return float(cv2.remap(hz,np.float32([[(x+GS)/(2*GS)*(NG-1)]]),np.float32([[(y+GS)/(2*GS)*(NG-1)]]),cv2.INTER_LINEAR)[0,0])
_rx=lambda y: 130+90*math.sin(y/230)+35*math.sin(y/71)
_Y=np.linspace(-1600,1600,400); p=P_(); p.add([(_rx(y)+o,float(y),_gz(_rx(y)+o,float(y))+1.5) for y in _Y for o in(-18,18)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(_Y)-1)],'watr'); ob(p.make('river'))
_TM=[]
for k in range(3):   # instanced forest: three tree meshes, thousands of copies
    p=P_(); h=1.; w=(.20,.25,.31)[k]; [p.lathe('leaf',[(0,h*z0-.10*h),(w*q,h*z0),(w*q*.42,h*(z0+.17)),(0,h*(z0+.36))],9,Matrix.Identity(4)) for z0,q in((.10,1.),(.30,.80),(.49,.58),(.66,.36))]; _TM.append(p.make('tm%d'%k))
_n=0
while _n<4500:
    cx,cy=_r.uniform(-900,900,2)
    for j in range(int(_r.integers(8,60))):
        x,y=cx+_r.normal(0,28),cy+_r.normal(0,28)
        if abs(x-_rx(y))<28 or math.hypot(x,y)<40: continue
        o=ob(_TM[int(_r.integers(3))]); hh=float(_r.uniform(6,13)); o.matrix_world=Matrix.Translation((float(x),float(y),_gz(x,y)-.3))@Matrix.Rotation(float(_r.uniform(0,6)),4,'Z')@Matrix.Scale(hh,4); _n+=1
fogify(['gras','gra2','gra3','crop','dirt','watr','leaf'],150,3200,FC,.93)
