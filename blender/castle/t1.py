from common import *
F=Fire(); F.frame(int(sys.argv[1])); box('ground',(0,0,-.05),(6,6,.1),(.3,.3,.3)); flush(); sky((.02,.02,.03),(.01,.01,.02),1)
if len(sys.argv)>2: haze((0,2.7,5),(10,20.4,11))
view((0,-3,.8),(0,0,.6),35,8); r=S.render; r.engine='CYCLES'; c=S.cycles; c.samples=16; c.use_denoising=True; r.resolution_x=480; r.resolution_y=400; r.filepath=os.path.abspath('prev/t%d.png'%len(sys.argv)); bpy.ops.render.render(write_still=True)
