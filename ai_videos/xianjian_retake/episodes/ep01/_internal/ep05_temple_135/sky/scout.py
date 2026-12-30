from grounds import *
from cad_stage import read
from survey_take import sheet
def angles(folder):
 # Survey eye positions are outside the eaves or on the temple apron.
 folder.mkdir(parents=True,exist_ok=True)
 h=height(load_ground()); rows=[]
 for east,north,ex,ny in [
 (-6.50,-6.95,3.675,-2.9),(-6.50,-6.95,2.50,-2.7),(-5.5,-6.85,4.2,-3.0),
 (-4.2,-6.05,5.6,-2.57),(-4.2,-5.87,5.68,-3.55),(-4.69,-5.26,5.37,-2.91),
 (-5.8,-5.39,5.0,-2.565),(-5.2,-6.11,3.67,-2.63),
 (-5.4,-7.25,-8.8,4.1),(-5.6,-6.25,-9.5,4.22),(-6.55,-6.45,-9.52,5.1),
 (-7.4,-6.47,-10.87,5.7),(-7.35,-7.1,-11.95,5.28),(-8.4,-6.72,-11.82,5.1),
 (-8.3,-6.69,-10.71,5.43),(-7.6,-7.5,-9.61,4.72),(-7.1,-8.3,-8.69,4.38),
 (-6.81,-7.24,-9.1,2.73),(-6.46,-7.1,-10.76,1.32),
 (-6.51,-7.3,-9.34,2.91),(-5.9,-7.91,-10.52,2.21),
 (-5.1,-7.46,-12.23,1.03),(-4.29,-7.08,-11.45,.491),(-5.32,-7.48,-13.62,.791),
 (-5.1,-6.47,-14.4,.24),(-4.1,-6.10,-13.5,-1.14),(-4.4,-5.77,-13.8,-1.942),
 (-5.6,-6.35,-14.65,-.857),(-6.54,-5.6,-13.44,1.603),(-4.56,-6.55,-12.2,1.174)]:
  direction=math.degrees(math.atan2(east-ex,north-ny))
  dist=math.hypot(east-ex,north-ny)
  for frame,ht,ty in [(413,1.79,2.016),(518,4.68,1.45)]:
   rows.append([east,north,round(h(east,north),5),round(direction,4),frame,0,ht,round(-dist,5),-.65 if ex>0 else -1.294,ty,0,28])
 (folder/'takes.txt').write_text('\n'.join(','.join(map(str,row))for row in rows)+'\n',encoding='ascii')
 print('angles',len(rows))
def inspect(folder):
 paths=sorted((folder/'scout').glob('*.jpg'))
 for i in range(2):sheet(paths[i::2],A/(folder.name+'-'+str(i)+'.jpg'),246,5)
if __name__=='__main__':
 folder=RENDERS/sys.argv[1]
 if 'view' in sys.argv:inspect(folder)
 else:angles(folder)
