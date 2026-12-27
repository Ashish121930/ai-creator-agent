_k=dict(globals()); DS=DIR9; DIR9=DS+'/../s_sub'; exec(open(DIR9+'/kit.py').read()); exec(open(DIR9+'/set_sea.py').read()); DIR9=DS
def m2(t,x,u): off(); L1.data.energy=900; L1.location=(3.4,-17,9.5); q=smooth(u); view(V3((38-12*q,-50+6*q,10-2*q))+hand(t,10),V3((1,-6+3*q,6)),32); snow((24,-34,8),t)
ANIM['m2']=m2
