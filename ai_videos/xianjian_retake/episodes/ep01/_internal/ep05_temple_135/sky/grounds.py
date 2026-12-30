"""Read the same surveyed mesh that was loaded by the v2 Unity production."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from timeline import *
from stage import height,WORK as OLD_WORK,U as ORIGINAL
import struct,numpy as np,math,shutil,os
Y=Z/'sky';KIT=Path('.audit/xj138/Temple');RENDERS=KIT.parent/'frames'
S3=E/'previews/ep05_temple_sky_30'
V3=E/'previews/ep05_shilipo_temple_v3'
TWO=E/'previews/ep05_temple_sky'
LOG=KIT.parent/'qc'
LOG.mkdir(parents=True,exist_ok=True)
def load_ground():
 parts=[]
 with open(KIT/'Assets/Resources/temple.bytes','rb')as file:
  for i in range(struct.unpack('<i',file.read(4))[0]):
   name=file.read(struct.unpack('<i',file.read(4))[0]).decode()
   c=struct.unpack('<3fii',file.read(20))
   v=np.frombuffer(file.read(12*c[3]),'<f4').reshape(-1,3);t=np.frombuffer(file.read(12*c[4]),'<i4').reshape(-1,3)
   parts.append((name,c[:3],v,t))
 return parts
XC=-5.35;YC=-6.94;ANGLE=-111.5
def survey(x,z):
 a=math.radians(ANGLE)
 return (XC+x*math.cos(a)+z*math.sin(a),YC-x*math.sin(a)+z*math.cos(a))
def locate(e,n):
 a=math.radians(ANGLE)
 return ((e-XC)*math.cos(a)-(n-YC)*math.sin(a),(e-XC)*math.sin(a)+(n-YC)*math.cos(a))
if __name__=='__main__':
 ground=height(load_ground())
 for x,y in [(XC,YC),(-.154,-7.124),(.127,-1.96),(.127,-3.7),survey(1.362,-.267),survey(-.15,-.046),survey(.16,.069)]:
  print((x,y),round(ground(x,y),5),locate(x,y))
 for i,frame,sec,x,z,v in get(PARTIAL/HERO/'keyframes.json')['impacts']:
  print(i,x,z,round(ground(*survey(x,z))-ground(XC,YC),3),end=' / ')
 print('surfaces',[(p[0],len(p[3])) for p in load_ground() if p[0].startswith('ground')])
