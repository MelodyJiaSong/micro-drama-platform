from pathlib import Path
import json,hashlib
from PIL import Image
import numpy as np
w=Path(__file__).resolve().parent; b=w.parents[1]
v=json.loads((w/'light.json').read_text('utf8'))
rects={
 'photo/front':[(897,424,1122,665),(781,692,993,823),(1194,306,1326,342),(1245,442,1359,548)],
 'photo/side':[(949,368,1157,664),(837,693,919,793),(1223,188,1361,231),(1221,375,1361,531)],
 'photo/wide':[(905,304,1081,533),(964,573,1143,628),(1171,243,1326,294),(1219,335,1348,437)],
 'm50/house_yuhang/inn_front':[(694,395,777,496),(652,517,810,629),(886,279,954,319),(830,399,915,461)],
 'm50/house_yuhang/inn_side':[(943,385,1025,505),(877,526,970,567),(1073,260,1171,320),(1083,392,1161,483)],
 'm50/house_yuhang/inn_wide':[(906,359,967,456),(843,481,963,531),(1002,267,1063,295),(996,379,1070,439)],
 'm50/house_yuhang/inn_survey_oldside':[(454,342,555,479),(398,495,607,564),(606,229,674,251),(610,354,691,430)],
}
results={}
for scene,boxes in rects.items():
 if scene not in v:continue
 im=Image.open(v[scene]['source']); arr=np.asarray(im.convert('L'));rgb=np.asarray(im.convert('RGB'))
 result={}
 for nm,box in zip(['门口内景','门外院坪','二楼木板','底层格窗'],boxes):
  x,y,r,bt=box; L=arr[y:bt,x:r];col=rgb[y:bt,x:r]
  result[nm]={'box':box,'gray10_50_90':np.percentile(L,[10,50,90]).round(2).tolist(),'medRGB':np.median(col,axis=(0,1)).round(2).tolist(),'clipped':int((L==255).sum())}
 results[scene]=result
 print(scene,[z['gray10_50_90'] for z in result.values()])
(w/'facade.json').write_text(json.dumps(results,ensure_ascii=False,indent=1),'utf-8')
