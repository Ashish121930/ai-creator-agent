"""the airliner on its wheels, built from set_sky's jet()"""
from parts import *
RN=random.Random(12); _src=open(HERE_+'/set_sky.py').read(); exec(_src[_src.index("em('win'"):_src.index("J=empty()")])
sm('tire',(.02,.02,.021),.8); sm('white',(.80,.80,.79),.6)
def gear_mesh():
    p=P_()
    for x,y,w in((-2.86,1.3,.40),(2.86,1.3,.40),(0,-14.6,.24)):
        r_=.56 if x else .36; z=-3.65+r_; p.tube('steel2',[(x,y,z),(x*.96,y,-1.3)],.10 if x else .07,12); p.tube('steel2',[(x,y,z+.3),(x*.8,y-.8,-1.4)],.05,10)
        for s in(-1,1): M_=Matrix.Translation((x+s*w*.95,y,z))@Matrix.Rotation(pi/2,4,'Y'); p.lathe('tire',[(r_*.55,-.16),(r_*.9,-.18),(r_,-.10),(r_,.10),(r_*.9,.18),(r_*.55,.16)],32,M_); p.lathe('alu',[(0,.10),(r_*.4,.09),(r_*.56,.15)],24,M_); p.lathe('alu',[(0,-.10),(r_*.4,-.09),(r_*.56,-.15)],24,M_)
        p.tube('steel2',[(x-w,y,z),(x+w,y,z)],.06,10)
    return p.make('gear')
def hole_mesh():
    em('holein',(1,.66,.36),.16); p=P_(); r=1.905; ZS=np.linspace(-.72,.95,12); f=lambda z:r*math.sqrt(max(0,1-(z/1.94)**2)); p.add([(f(z),y,z) for y in(4.6,5.75) for z in ZS],[(k,k+1,13+k,12+k) for k in range(11)],'dark',False); p.add([(f(z)+.006,y,z) for y in(4.72,5.63) for z in np.linspace(-.1,.80,8)],[(k,k+1,9+k,8+k) for k in range(7)],'holein',False); return p.make('hole')
