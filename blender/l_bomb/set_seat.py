exec(open(DIR9+'/../s_heli/heli.py').read().split(chr(10))[0])
exec(open(DIR9+'/../s_heli/set_seat.py').read().replace("cross(None,.86)","cross(.86)")); 
def m2(t,x,u): hide([X]); E9.rotation_euler=(0,0,-.9+1.3*smooth(u)); E9.location=(0,0,.45*smooth((t-339.7)/1.3)**2); q=smooth(u); view(V3((0,-3.6+.3*q,1.05))+hand(t,2),V3((0,0,.80+.25*smooth((t-339.7)/1.3))),40)
ANIM['m2']=m2
