# thousands of the same planes to check
from jetlib import *
world((.38,.56,.86),.75); setem(MT['win'],.02); [setem(MT[k],.0) for k in('navr','navg','land')]; setem(MT['win'],.03); sm('conc',(.30,.295,.28),.8,nor='plastic_n',ns=.5,nst=.4,grime=.35,gs=.03); sm('yel',(.55,.38,.03),.6); sm('grassy',(.09,.13,.05),.95,grime=.4,gs=.02)
p=P_(); p.add([(-2500,-2500,0),(2500,-2500,0),(2500,2500,0),(-2500,2500,0)],[(0,1,2,3)],'grassy',False); p.rbox('conc',(0,0,-.05),(860,760,.14),0,1)
for i in range(-12,13): p.rbox('yel',(i*46,0,.03),(.35,700,.01),0,1)
ob(p.make('g')); jm=jet(); gm=gear_mesh()
for i in range(-9,10):
    for j in range(-7,8):
        e=empty((i*46+(23 if j%2 else 0),j*50,3.65)); ob(jm,par=e); ob(gm,par=e)
SUN=bpy.data.lights.new('sun','SUN'); SUN.energy=3.6; SUN.color=(1,.92,.80); SUN.angle=.01; so=ob(SUN); so.rotation_euler=(.75,.35,.6)
def p1(t,x,u): a=smooth(u); view(Vector((36+20*a,-60-24*a,15+92*a*a+10*a)),Vector((8-6*a,-14+30*a,2)),30-3*a,None)
ANIM.update(p1=p1); EXPO=-.55
