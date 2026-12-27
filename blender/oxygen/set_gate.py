# they got there too late
from jetlib import *
world((.016,.026,.055),1.); setem(MT['win'],3.); sm('tile',(.20,.205,.215),.22,grime=.2,gs=.5); sm('asph',(.035,.036,.038),.5); sm('wallg',(.50,.50,.49),.6); em('lamp',(1,.93,.82),5.); em('sgn',(1,.62,.12),2.6); sm('bagr',(.35,.03,.03),.4,coat=.3); sm('bagb',(.03,.05,.09),.45,coat=.2)
J=empty((0,-19,2.0),(0,0,pi/2)); ob(jet(),par=J); ob(gear_mesh(),par=J)
p=P_(); p.rbox('tile',(0,3,-.05),(14,12,.1),0,1).rbox('asph',(0,-60,-1.75),(400,110,.1),0,1).rbox('wallg',(0,3,3.6),(14,12,.1),0,1)
for i in range(-4,5): p.rbox('alu',(i*1.55,-2.4,1.75),(.07,.14,3.6),.01,2)
for z in(.05,1.05,3.45): p.rbox('alu',(0,-2.4,z),(14,.12,.07),.01,2)
for x in(-3,0,3): p.rbox('lamp',(x,1.0,3.53),(.25,5,.03),0,1)
p.add([(-7,-2.42,0),(7,-2.42,0),(7,-2.42,3.5),(-7,-2.42,3.5)],[(0,1,2,3)],'glass',False)
p.rbox('wallg',(3.9,-2.1,1.75),(1.9,.5,3.6),.02,2).rbox('psudark',(3.9,-1.83,1.05),(1.15,.05,2.1),.01,2).rbox('steelh' if 0 else 'alu',(3.50,-1.78,1.05),(.03,.05,.30),.01,2).rbox('psudark',(3.9,-1.82,2.62),(1.4,.05,.42),.02,2)
for x,m in((.55,'bagr'),(-.72,'bagb')): p.rbox(m,(x,-.72,.36),(.38,.25,.58),.05,4); p.tube('steel2',[(x-.12,-.60,.6),(x-.12,-.52,1.02),(x+.12,-.52,1.02),(x+.12,-.60,.6)],.010,8); [p.lathe('tire',[(0,-.012),(.03,-.012),(.03,.012),(0,.012)],16,Matrix.Translation((x+s*.14,-.62,.03))@Matrix.Rotation(pi/2,4,'Y')) for s in(-1,1)]
ob(p.make('hall')); cu=bpy.data.curves.new('t','FONT'); cu.body='GATE CLOSED'; cu.size=.165; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.materials.append(MT['sgn']); cu.font=bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'); ob(cu,(3.9,-1.79,2.62),(pi/2,0,pi))
area((0,1.5,3.4),(0,-.5,1),3,120,(1,.93,.84)); area((-14,-18,11),(0,-32,1),8,9000,(1,.86,.66)); area((14,-18,11),(4,-32,1),8,7000,(.7,.84,1))
Ma=Pax('asm'); Wb=Pax('aff')
def n4(t,x,u):
    J.location=(4.5+1.5*x,-33,2.0); stand(Ma.a,t,.02,-.95,0,.10,seed=3,lk=(.12,.05),worry=.5); stand(Wb.a,t,-1.18,-.80,0,.25,seed=8,lk=(.15,.02),worry=.7); view(Vector((-.95+.25*u,2.75-.25*u,1.62))+hand(t),(.62,-2.4,1.52),27,4,3.6)
ANIM.update(n4=n4); EXPO=.35
