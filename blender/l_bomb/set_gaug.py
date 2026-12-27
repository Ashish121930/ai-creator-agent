exec(open(DIR9+'/../l_diver/set_gaug.py').read())
def m3(t,x,u): off(); BX.location=(0,0,-.05); hide([BX],False); BX.scale=(min(1.05,.6+.4*bump(t,341.2,9,7)),)*3; BX.rotation_euler=(0,0,-.75+.95*smooth(u)); view(V3((.0,-3.6+.2*u,.95))+hand(t,2),V3((0,0,.10)),38)
ANIM['m3']=m3
