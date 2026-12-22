import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[6]
sys.path.insert(0,str(ROOT/'.cache/production281_python'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

BASE=Path(__file__).resolve().parent
TOPIC=BASE.parents[2]
data=json.loads((BASE/'grid_mesh_metric.json').read_text(encoding='utf-8'))
x=np.array(data['x_east_m'])/1000
y=np.array(data['y_north_m'])/1000
z=np.array(data['elevation_m'])/1000
xx,yy=np.meshgrid(x,y)
out=TOPIC/'assets/concepts'
records=[]
for mode in ['points','mesh','surface']:
 fig=plt.figure(figsize=(16,9),dpi=120,facecolor='#061421')
 ax=fig.add_axes([-.05,-.09,1.1,1.18],projection='3d',computed_zorder=False)
 ax.set_facecolor('#061421')
 if mode=='points':
  ax.scatter(xx[::2,::2],yy[::2,::2],z[::2,::2],c=z[::2,::2],cmap='winter',s=1.5,alpha=.85,depthshade=False)
 elif mode=='mesh':
  ax.plot_wireframe(xx,yy,z,rstride=3,cstride=3,color='#4baab4',linewidth=.45,alpha=.8)
 else:
  ax.plot_surface(xx,yy,z,cmap='viridis',rstride=1,cstride=1,linewidth=0,antialiased=True,shade=True)
  ax.plot_wireframe(xx,yy,z,rstride=8,cstride=8,color='#7bbdb6',linewidth=.25,alpha=.35)
 ax.set_box_aspect((np.ptp(x),np.ptp(y),np.ptp(z)*3))
 ax.view_init(elev=43,azim=-62)
 ax.set_axis_off()
 path=out/f'bathymetry_{mode}_v2.png'
 fig.savefig(path,facecolor=fig.get_facecolor())
 plt.close(fig)
 records.append({'path':path.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'mode':mode})
(BASE/'still_receipt.json').write_text(json.dumps({'source':'grid_mesh_metric.json','source_sha256':hashlib.sha256((BASE/'grid_mesh_metric.json').read_bytes()).hexdigest(),'vertical_exaggeration':3,'points_are':'samples of a raster; not raw sonar echoes','files':records,'video_generated':False},indent=2),encoding='utf-8')
print('Saved 3 data-derived terrain stills; vertical exaggeration 3x; no video.')
