_h=open(HERE_+'/set_high.py').read(); exec(_h[:_h.index('def g2')]); EXPO=-.55
def l3(t,x,u): p=Vector((0,3000-225*x,1525+0*x)); put(p,.05,.05*math.sin(x)); k=smooth(u); view(p+Vector((38-14*k,-52+30*k,8+2*k)),p+Vector((0,-1,-.5)),40)
ANIM['l3']=l3
