"""Read-only color sampling. Regions are chosen from the review contact sheet and reference photographs."""
import sys,json,hashlib, numpy as np
from PIL import Image
from pathlib import Path
R=Path(__file__).resolve().parent
film=R.parents[2]/'episodes/ep01/_internal/input_completion/film689.jpg'
rows={'试剪抽帧':(film,1440,{
 '背光墙板':[(731,247,772,338),(10,450,62,519),(180,670,282,762),(1105,68,1152,147)],
 '木地板':[(445,661,571,720),(575,635,621,687)],
 '床面织物':[(876,355,907,374),(758,379,793,390),(37,586,80,596),(930,63,981,74),(160,558,181,572),(877,537,926,554)]
}),
 '旧版正向':(R/'../hd114/yuhang/bed/front.png',674,{
 '背光墙板':[(318,159,339,199),(363,152,395,180),(610,84,632,173),(397,165,411,190)],
 '木地板':[(491,300,531,330),(206,285,241,308)],
 '床面织物':[(335,225,401,242),(364,217,409,228)]
}),
 '新版正向':(R/'photos/v3/front.png',674,{
 '背光墙板':[(209,71,243,156),(381,90,397,164),(431,97,465,191),(364,169,401,209)],
 '木地板':[(103,302,183,347),(391,319,447,358)],
 '床面织物':[(221,199,283,205),(307,192,341,209)]
}),
 '新版广角':(R/'photos/v8/wide.png',674,{
 '背光墙板':[(83,75,101,173),(267,82,302,163),(455,118,535,187),(112,162,159,189)],
 '木地板':[(422,339,491,369),(240,327,290,355)],
 '床面织物':[(104,206,151,214),(176,191,231,203),(66,204,81,213)]
}),
 '新版侧向':(R/'photos/v7/side.png',674,{
 '背光墙板':[(141,78,197,165),(214,76,244,164),(536,81,585,181)],
 '木地板':[(92,314,145,364),(509,327,588,353)],
 '床面织物':[(573,226,614,248),(510,225,538,230)]
})}
def lab(rgb):
 a=rgb/255
 a=np.where(a>.04045,((a+.055)/1.055)**2.4,a/12.92)
 xyz=(a @ np.asarray([[.4124564,.3575761,.1804375],[.2126729,.7151522,.072175],[.0193339,.119192,.9503041]]).T)/[.95047,1,1.08883]
 x,y,z=np.where(xyz>(6/29)**3, np.cbrt(xyz),xyz*841/108+4/29)
 return np.array([116*y-16,500*(x-y),200*(y-z)])
base={};out={}
for name,(file,width,components)in rows.items():
 img=np.asarray(Image.open(file).convert('RGB'))
 z=img.shape[1]/width
 reg={}
 for label,boxes in components.items():
  samples=[]
  for x1,y1,x2,y2 in boxes:
   roi=img[round(y1*z):round(y2*z),round(x1*z):round(x2*z)].reshape(-1,3)
   samples.append(np.median(roi,axis=0))
  rgb=np.median(samples,axis=0)
  value=lab(rgb)
  if name=='试剪抽帧':base[label]=value
  diff=value-base[label]
  reg[label]=dict(samples=boxes,sRGB=[int(round(q))for q in rgb],lab=value.round(1).tolist(),dL=round(float(diff[0]),1),ab=round(float(np.linalg.norm(diff[1:])),1))
 out[name]=dict(path=file.resolve().relative_to(Path.cwd()).as_posix(),sha256=hashlib.sha256(file.read_bytes()).hexdigest(),width=width,measurement=reg)
 print(name,[(k,v['sRGB'],v['dL'],v['ab'])for k,v in reg.items()])
(R/sys.argv[1]/'palette.json').write_text(json.dumps(dict(method='sRGB D65 转 Lab，选区 RGB 中位数取等权中位数。dL 为明度差，ab 为色度平面欧氏距离。采样区域、透视及曝光不同，只用于对照趋势。',samples=out),ensure_ascii=False,indent=2),'utf8')
