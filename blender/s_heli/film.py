"""How Do You Eject From a Helicopter? (Short)"""
import os,sys; DIR9=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,DIR9+'/../sk'); sys.path.insert(0,DIR9)
FPS=30
SH=dict(a1=('airc',0,3.45),a2=('studc',3.45,5.25),a3=('studc',5.25,7.95),b1=('seat',7.95,12.0),b2=('air',12.0,14.95),b3=('air',14.95,17.5),c1=('air',17.5,21.75),c2=('air',21.75,23.55),c3=('hub',23.55,26.0),c4=('air',26.0,28.1),c5=('air',28.1,30.75),c6=('air',30.75,33.6),c7=('air',33.6,37.95),
d1=('airc',37.95,40.95),d2=('airc',40.95,43.5),d3=('studc',43.5,47.9),d4=('airc',47.9,50.6),e1=('air',50.6,53.75),f1=('air',53.75,55.45),f2=('air',55.45,56.55),f3=('airc',56.55,57.75),f4=('air',57.75,59.2))
from sk import *
A=args(); JOBS=[j.split(':') for j in A.jobs.split(';') if j]; SET=SH[JOBS[0][0]][0]; ANIM={}; EXPO=0.; RN=random.Random(12)
os.environ['TMB']='40' if SET in('air','hub') else '14'
exec(open(DIR9+'/heli.py').read()); exec(open(DIR9+f'/set_{SET}.py').read())
run(A,SH,JOBS,ANIM,EXPO)
