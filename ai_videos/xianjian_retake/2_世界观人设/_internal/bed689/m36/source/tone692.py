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
 '新版正向':(R/'photos/v13/front.png',626,{
 '背光墙板':[(198,67,236,161),(243,70,280,156),(284,62,324,158),(336,72,346,145)],
 '木地板':[(99,269,166,306),(343,310,420,336),(415,247,502,277)],
 '床面织物':[(165,176,189,186),(201,187,254,193),(276,171,305,188),(287,176,318,193)]
}),
 '新版广角':(R/'photos/v13/wide.png',674,{
 '背光墙板':[(83,76,101,165),(177,82,208,151),(228,104,266,167),(480,114,540,185)],
 '木地板':[(409,331,479,370),(269,314,341,352),(279,241,328,265)],
 '床面织物':[(104,209,151,216),(184,191,220,202),(66,205,81,217)]
}),
 '新版侧向':(R/'photos/v12/side.png',674,{
 '背光墙板':[(146,79,197,170),(200,79,232,170),(517,88,555,171)],
 '木地板':[(93,310,145,364),(505,322,589,361),(195,279,233,325)],
 '床面织物':[(569,224,612,241),(515,222,539,228),(505,204,541,215)]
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
