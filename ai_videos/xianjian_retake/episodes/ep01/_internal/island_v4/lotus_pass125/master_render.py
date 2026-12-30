import raster as r
from raster import np,cv2,H
roots=np.arange(len(r.names))
for _ in range(22):roots=np.where(r.parent[roots]>=0,r.parent[roots],roots)
skip=('少年','还刀','锤头','锤柄','飞沫','回波','锤首','木屑','铜箍','渡叶','换叶站','五符','莲子','残甲','武士','入口方砖','四方机关','落叶痕','旧日客栈','白柱')
screen=np.array([not r.names[i].startswith(skip) for i in roots])
r.film &=screen;r.dry &=screen
print([r.names[i]for i in np.where((r.parent<0)&(np.char.startswith(np.array(r.names),'八角台')))[0]])
out=H/'masters';out.mkdir(exist_ok=True)
cams=[
(3,'松林尽头',(-55.807571,-57.870865,3.484962),(-51.4,-53,.8),25),
(11,'入阵长堤',(-31,-25,10),(-22,-23,.2),32),
(20,'入口八角台',(8,-10,9),(0,0,0),34),
(21,'北侧水口',(-30,43,12),(-15,34,.4),34),
(22,'西侧柱墙',(-30,14,11),(-19,18,.4),24),
(27,'西侧石台',(-15,-13,8),(-23,-6,.3),30),
(31,'裂柱莲蓬',(36,18,4),(39,23,.5),26),
(33,'东岔两叶',(19,1,8),(26,10,.2),34),
(34,'东岸水路',(54,-12,14),(39,-4,.1),31),
(35,'东岸石台',(31,3,6),(37,9,.3),32),
(36,'南折堤',(-4,-53,14),(9,-38,.3),29),
(38,'南侧石台',(29,-31,8),(22,-37,.3),33),
(39,'穿柱水道',(0,33,8),(7,40,.3),31),
(44,'白玉莲台',(2,59,7),(-10,67,2.4),36),
(47,'西北石台',(-7,55,15),(-26,68,.4),29),
(49,'双柱水道',(-36,55,12),(-24,57,.5),27),
(52,'双叶换乘',(-7,6,6),(0,14,.3),33),
(57,'西折石台',(-14,34,14),(-29,43,.3),27),
(60,'支路矮柱',(25,43,5),(18,48,.2),32),
(66,'北侧石台',(31,57,8),(23,64,.3),31),
(71,'入口八角台',(8,-10,9),(0,0,0),34),
(75,'八角台外水口',(10,-4,6),(3,3,.1),32),
(76,'桃花岸线',(22,32,7),(35,35,.9),31),
(80,'桃林石路',(45.5,44.6,1.65),(51,50,1.2),23)]
imgs=[];ms={};record={}
for i,(end,n,eye,t,lens)in enumerate(cams):
 if n not in record:
  f=r.shots[0]['mid'];s=r.samples[f];s.update(eye=eye,target=t,lens=lens)
  image=r.draw(f)[:,:r.w]; assert cv2.imwrite(str(out/f'{i:02}.png'),image)
  record[n]=dict(file=f'{i:02}.png',eye=eye,target=t,lens=lens,layout=r.read(H/'track.json')['layout'])
  im=cv2.resize(image,(338,190),interpolation=cv2.INTER_AREA);cv2.putText(im,str(i),(9,25),0,.7,(0,0,0),3);cv2.putText(im,str(i),(9,25),0,.7,(255,255,255),1);imgs.append(im)
 for j in range(1 if not i else cams[i-1][0]+1,end+1):ms[j]=n
for nn in ('入阵石堤','八角台','裂柱','观音台座','符箱石柱','出阵石路','林道','林中苔石'):
 assert any(r.names[i].startswith(nn)for i in roots[r.film]),nn
anchors={r.names[i]:r.ms[i].tolist()for i in np.unique(roots[r.film])if r.names[i].startswith(('入阵石堤','八角台','裂柱','观音台座','符箱石柱','出阵石路','林道','林中苔石'))}
(out/'index.json').write_text(r.json.dumps(dict(views=record,anchors=anchors,shots=ms),ensure_ascii=False,indent=1),'utf8')
imgs.append(np.zeros_like(imgs[0]))
cv2.imwrite(str(H/'masterview.jpg'),np.vstack([np.hstack(imgs[j:j+4])for j in range(0,len(imgs),4)]))
