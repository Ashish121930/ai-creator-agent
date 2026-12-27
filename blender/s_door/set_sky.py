_h=open(HERE_+'/set_high.py').read(); exec(_h[:_h.index('def g2')]); EXPO=-.55
def b1(t,x,u): p=Vector((0,3000-230*x,1525)); put(p,.02,.02*math.sin(x)); k=smooth(u); view(p+Vector((30-6*k,-66+8*k,11-3*k)),p+Vector((0,0,-1.0)),34)
ANIM['b1']=b1
def e1(t,x,u): p=Vector((-900,1600-190*x,1290-100*x-9*x*x)); put(p,-.17,.08*smooth(u)); view(p+Vector((19-4*u,48,12+3*u)),p+Vector((0,-3,-4)),33)
ANIM['e1']=e1
def f3(t,x,u): p=Vector((500,4200-215*x,1530)); put(p,.0,.04*math.sin(x*.8)); k=smooth(u); view(p+Vector((20+6*k,40+20*k,5+10*k)),p+Vector((0,0,-.5)),33)
ANIM['f3']=f3
