"""How Old Houses Stayed Cool Before AC (long, 16:9)"""
import os,sys; DIR9=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,DIR9+'/../sk'); sys.path.insert(0,DIR9); WIDE=True; sys.path.insert(0,DIR9+'/../beforeac')
FPS=24
SH=dict(a1=('roof',0,4.95),a2=('tene',4.95,6.9),a3=('roof',6.9,10.4),a4=('tene',10.4,14.0),a5=('tene',14.0,18.8),a6=('num',18.8,23.5),a7=('row',23.5,27.2),a8=('hsec',27.2,30.3),a9=('num',30.3,34.8),a10=('press',34.8,37.7),
b1=('tene',37.7,42.7),b2=('tene',42.7,46.0),b3=('tene',46.0,49.9),b4=('tene',49.9,52.8),b5=('park',52.8,59.0),b6=('roof',59.0,61.8),b7=('tene',61.8,64.9),b8=('pier',64.9,68.1),b9=('pier',68.1,71.9),
c1=('hall',71.9,75.85),c2=('ice',75.85,81.85),c3=('ice',81.85,84.3),c4=('alley',84.3,90.35),c5=('room',90.35,94.6),c6=('room',94.6,99.3),c7=('wh',99.3,105.1),c8=('room',105.1,110.5),c9=('num',110.5,113.0),c10=('tene',113.0,115.7),
d1=('row',115.7,121.6),d2=('row',121.6,126.5),d3=('row',126.5,130.9),d4=('row',130.9,139.1),d5=('hsec',139.1,146.45),d6=('hsec',146.45,155.15),d7=('hsec',155.15,160.25),d8=('num',160.25,165.4),d9=('hsec',165.4,171.9),d10=('hsec',171.9,175.25),d11=('hsec',175.25,178.3),d12=('tene',178.3,182.35),d13=('hsec',182.35,184.4),d14=('hsec',184.4,186.9),
e1=('press',186.9,191.25),e2=('press',191.25,194.3),e3=('press',194.3,197.35),e4=('press',197.35,202.6),e5=('desk',202.6,208.6),e6=('coil',208.6,212.4),e7=('coil',212.4,216.3),e8=('coil',216.3,220.6),e9=('room',220.6,223.9),e10=('num',223.9,232.0),
f1=('hsec',232.0,238.6),f2=('hsec',238.6,241.5),f3=('hsec',241.5,246.7),f4=('row',246.7,249.7),f5=('hsec',249.7,251.6),f6=('num',251.6,254.6),
g1=('roof',254.6,258.4),g2=('cool',258.4,265.2),g3=('roof',265.2,268.2),g4=('hsec',268.2,272.6),g5=('row',272.6,273.8),g6=('hsec',273.8,275.1),g7=('hsec',275.1,276.5),g8=('hsec',276.5,280.4),
h1=('row',280.4,284.9),h2=('hsec',284.9,289.5),i1=('row',289.5,292.8),i2=('num',292.8,295.79))
os.environ['FOGD']='[900,999,0]'
from sk import *
import people
from people import sleeper,breath
A=args(); JOBS=[j.split(':') for j in A.jobs.split(';') if j]; SET=SH[JOBS[0][0]][0]; ANIM={}; EXPO=0.; RN=random.Random(12)
exec(open(DIR9+'/kit.py').read()); exec(open(DIR9+f"/set_{SET}.py").read())
for q in M_FIX: q()
run(A,SH,JOBS,ANIM,EXPO)
