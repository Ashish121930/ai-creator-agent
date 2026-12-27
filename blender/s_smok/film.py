"""There's Something Radioactive in Your House (smoke detector Short)"""
import os,sys; DIR9=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,DIR9+'/../sk'); sys.path.insert(0,DIR9)
FPS=30
SH=dict(a1=('room',0,3.5),a2=('det',3.5,5.0),b1=('det',5.0,7.2),b2=('det',7.2,9.5),b3=('reac',9.5,11.4),b4=('salt',11.4,13.9),c1=('cham',13.9,16.8),c2=('cham',16.8,20.9),c3=('cham',20.9,25.15),
d1=('det',25.15,26.7),d2=('cham',26.7,30.3),d3=('det',30.3,32.1),d4=('det',32.1,34.9),e1=('room',34.9,37.1),e2=('room',37.1,40.5),f1=('det',40.5,42.7),f2=('det',42.7,46.7),f3=('det',46.7,48.8),g1=('det',48.8,52.4),g2=('room',52.4,55.0))
from sk import *
A=args(); JOBS=[j.split(':') for j in A.jobs.split(';') if j]; SET=SH[JOBS[0][0]][0]; ANIM={}; EXPO=0.
exec(open(DIR9+'/det.py').read()); exec(open(DIR9+f'/set_{SET}.py').read())
os.environ['TMB']='40' if SET in('det','room','reac') else '14'
run(A,SH,JOBS,ANIM,EXPO); 
