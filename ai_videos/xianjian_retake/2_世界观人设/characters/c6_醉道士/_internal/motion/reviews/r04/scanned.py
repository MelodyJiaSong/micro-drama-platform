from contact import *
for p in r.glob('forest_*.png'):
 frame=cv.imdecode(np.fromfile(p,dtype=np.uint8),1)
 cv.imencode('.jpg',frame,[cv.IMWRITE_JPEG_QUALITY,87])[1].tofile(p.with_suffix('.jpg'))
for key in ['altar','forest']:
 p=b/key
 rows=list(csv.DictReader((p/'scan.csv').open()))
 for row in rows:
  t=int(row['ms'])
  if key=='altar' and 17500<t<38200 or key=='forest' and (85000<t<115000 or t>260000) and (int(row['flash'])>0 or float(row['ratio'])>.28 or int(row['delta_ms'])>280):
   print(*[row[k] for k in ['frame','ms','delta_ms','changed_px','flash','mean']])
