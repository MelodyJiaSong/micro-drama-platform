"""逐格真实落脚图，按左、右脚旁的地物纹理分簇，留待肉眼复核。"""
from sitewalk import *
from collections import Counter
from PIL import Image,ImageDraw
dest=root/'traversal'/'steps18'
dest.mkdir(exist_ok=True)
index={}
tex=np.load(root/'map6.npy')
table={(x+y+h,y-x):int(t)for(y,x,h),t in np.ndenumerate(tex)}
for name in ['moat']+['lotus'+str(j)for j in [200,203,204,206,207,210,215,219,222,225,226,231,234,237,238,246]]:
 f=root/'traversal'/name/'survey.json'
 data=read(f)
 if all(tuple(pos)in index for pos in data['seen']):continue
 p=Play(drama/data['checkpoint'],dest/name)
 try:
  def note(pt):
   if pt in index:return
   row=p.log[-1];assert row.get('frame')
   path=p.out/row['frame']
   raw=np.array(Image.open(path).convert('RGB'),dtype='float32')
   ys,xs=np.mgrid[:200,:320]
   crop=raw[(np.abs(ys-111)*1.72+np.abs(xs-160)<12)&((np.abs(xs-160)>5)|(ys>112))]
   c=np.median(crop,axis=0);r,g,b=c
   col='green' if g>1.08*r else'copper'if r>b*1.81 and r>g*1.37 else'water' if max(c)<47 else'light'if min(c)>102 else'stone'
   t=table[pt];index[pt]=dict(cell=[int(k)for k in pt],bottom=t&255,top=(t>>16)&255,frame=path.relative_to(root).as_posix(),sha=row['sha256'],rgb=[float(u)for u in c],estimate=col)
  m,pt=p.act('R\nG....',True);assert m==18;note(pt)
  for a,k,b in data['trace']:
   assert tuple(a)==pt
   m,pt=p.act('G'+str(k)+'....',tuple(b)not in index)
   assert m==18 and pt==tuple(b);note(pt)
  print(name,len(index),flush=True)
 finally:p.close()
dump(dest/'surveyed.json',list(index.values()))
stat=Counter()
for item in index.values():stat[(item['estimate'],item['bottom'],item['top'])]+=1
print('区域分类',Counter(i['estimate']for i in index.values()),stat.most_common(40),flush=True)
canvas=Image.new('RGB',(1200,1040),'#10212d');pen=ImageDraw.Draw(canvas)
for (u,v),row in index.items():
 x=(u-20)*10;y=(v+40)*10
 pen.rectangle([x,y,x+9,y+9],fill=dict(green='#68944a',water='#2a81c2',light='#d5d9d6',copper='#d5722b',stone='#806a57')[row['estimate']])
for a in range(30,140,10):
 for b in range(-30,61,10):
  pen.text(((a-20)*10,(b+40)*10),str(a)+','+str(b),fill='#fff3c5')
canvas.save(dest/'steps.png')