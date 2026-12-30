from inventory import *
import re,math
catalog=list(assets.values())
paths={a['path']:a['id'] for a in catalog}
def src(i):return Path(catalog[i]['path'])
bg={p.stem.split('_')[0]:p for p in map(Path,read(w/'world.json').values())}
def new(k):return lib/'places'/k/'master.png'
def path(i):return new(i) if isinstance(i,str) else src(i)
alts={14:'road',23:452,27:'fish',33:'kitchen',60:296,61:325,63:350,64:340,65:331,66:266,74:317,75:351,76:323,78:257,79:343,80:'grave',88:237,90:243,10:'fish',11:370,12:371}
defaults={'s23':414,'ep02_s31':1597,'s34':312,'s1':243,'s7':357,'s27':'road','s30':452,'s33':1600,'s36':317,'s42':254,'s45':21,'s46':'night','s47':'night','s48':297,'s116':246,'s117':246,'s119':'yard','s120':246,'s125':247,'s151':249,'s184':250,'s194':252,'s235':'blood','s252':248,'s284':'altar','s304':'roof','s366':'hill','s403':'capital','s424':'home','s439':'home','s491':'canal','s498':'home','s525':'mount','s556':'tower'}
labels={'night':'水月宫夜廊','road':'余杭客栈门前','kitchen':'余杭客栈后厨','fish':'早市鱼棚','yard':'林府月下后园','grave':'仙灵岛墓地','blood':'将军冢血池','altar':'鬼阴坛','roof':'扬州屋脊','hill':'蛤蟆山野店前','capital':'京城戏台街口','home':'尚书府后院','canal':'运河边','mount':'蜀山大殿','tower':'锁妖塔入口'}
def backdrop(k,sid,a,b,n):
 refs=[assets[r['id']] for r in a['references'] if assets[r['id']]['category']=='背景']
 code=defaults.get(k)
 if refs:
  p=Path(refs[0]['path']);label=p.stem.partition('_')[2] or refs[0]['title']
  m=re.match(r'bg(\d+)_',p.stem)
  if m and int(m[1]) in alts:code=alts[int(m[1])];p=path(code)
 elif code is not None:
  p=path(code);label=labels.get(code,scenes[k]['title'].split(' · ')[0])
 else:raise ValueError((k,a['id']))
 if k=='s1':
  if n<5:p=src(238 if n<2 else 240);label='云海剑崖'
  elif n<18:p=src(244 if n<9 else 243);label='瀑布下岩洞'
  elif not refs:p=src(381);label='客栈卧房'
 if k=='s45':p=src(21);label='水月宫前殿'
 if k=='s46' or k=='s47':p=new('night');label='水月宫夜廊'
 if k=='s48':p=src(297 if n==0 else 296);label='仙灵岛下山石阶' if n==0 else '岛边滩头'
 if k=='s119':p=new('yard');label='林府月下后园'
 if k=='s34' or k=='s35' or k=='s37':p=src(309 if '荷叶' in b['detail'] else 312);label='莲池石阵'
 if k=='s36' and 'c2_illness-01' in a['characterPackages'].values():p=src(414);label='婶婶卧房'
 if k=='s151' and n==0:p=src(248);label='白河村'
 if k=='s194' and n<=1:p=src(251);label='黑水镇'
 return p,label
def anchors(label):
 for pat,x,y in [
 ('前殿|大殿|鬼阴坛|寺|神庙|塔','左柱','供案'),('夜廊|后园|木廊|廊|楼梯','廊柱','栏杆'),('房|卧|内室','床沿','窗棂'),('厅|堂|客栈|馆|药铺','柜台','门洞'),('后厨','灶台','木架'),('莲池|石阵|莲|观音','石柱','莲叶'),('林|径|古树|田|山|墓地','树干','山石'),('水|海|河|船|渡|码头|滩','岸线','泊舟'),('云|崖|洞|冢|血池','崖壁','岩脊'),('市|铺|摊|镇|街|巷|门|坊','檐柱','街沿'),('擂台','旗杆','台阶')]:
  if re.search(pat,label):return (x,y)
 return '左侧边界','后景边界'
palette=[('#117cef','蓝圆','circle'),('#ef8c12','橙菱','diamond'),('#9b55d0','紫方','square'),('#19a879','绿三角','tri'),('#d53564','绯红六边','hex')]
def design():
 allplans={}
 for k,sc,sid,n,a,b,f,v in iterate():
  if k=='s44':continue
  p,label=backdrop(k,sid,a,b,n)
  text=b['detail'];cast=a['characterPackages']
  priority={'李逍遥':0,'赵灵儿':1,'姥姥':2,'林月如':3,'刘晋元':4}
  ordered=sorted(cast,key=lambda who:priority.get(who,10+int(cast[who].split('_')[0][1:])))
  if k=='s45':ordered=sorted(ordered,key=lambda who:['李逍遥','赵灵儿','姥姥'].index(who))
  left=sorted(ordered,key=lambda who:({'李逍遥':-2,'赵灵儿':-1,'姥姥':2}.get(who,0)))
  colors={};actors=[];count=len(left)
  for name in ordered:
   i=priority.get(name,0)
   while i in colors.values():i=(i+1)%5
   colors[name]=i
  for j,name in enumerate(left):
   color,mark,shape=palette[colors[name]]
   x=round((j-(count-1)/2)*1.08,2)
   if k=='s45':x={'李逍遥':-1.18,'赵灵儿':-.13,'姥姥':1.08}[name]
   y=round((.26 if j%2 else -.08),2)
   target=next((x for x in a['speakers'] if x!=name and x in left),None)
   if not target and count>1:target=left[-1] if j<count/2 else left[0]
   face='右前' if target and j<left.index(target) else '左前' if target else ('前方偏右' if n%2 else '前方偏左')
   small='绿叶' in name;child=any(wd in name for wd in ['小虎','孩子','小宝','二宝','小童','小弟','小豆子'])
   pose='lying' if cast[name]=='c2_illness-01' else ('seated' if '坐' in text and name in text and '起身' not in text else 'standing')
   height=.66 if small else 1.32 if child else 1.78 if name=='李逍遥' else 1.65
   if pose=='seated':height*=.74
   if pose=='lying':height=.88
   actors.append(dict(name=name,pid=cast[name],x=x,y=y,h=round(height,2),pose=pose,color=color,shape=shape,mark=mark,face=face,target=target))
  focus=next((a['x'] for a in actors if a['name'] in b['detail'][:5]),next((s['x'] for s in actors if s['name'] in a['speakers']),0))
  close=len(actors)==1 and (a['speakers'] or re.search('特写|眼|脸|头|笑',text))
  lens=(55 if close else 41 if count<=2 else 35 if count==3 else 30)+(n%4)*1.1
  dist=(3.45 if close else 4.55 if count==1 else 5.65 if count<=3 else 6.7)+.1*(n%3)
  cx=round(focus*.21+(.13 if n%2 else -.13)+(n//4)*.018,3)
  eye=1.37 if close else 1.13 if count>0 else 1.36
  if count and max(s['h'] for s in actors)<1.4:eye=.74
  if k=='s45' and count==1:cx=focus;lens=52
  propnames=[Path(assets[r['id']]['path']).stem.split('_',1)[-1] for r in a['references'] if assets[r['id']]['category']=='道具']
  plan=dict(id=a['id'],key=sid+'_'+a['id'],num=n+1,place=label,source=p.as_posix(),anchors=anchors(label),actors=actors,props=propnames[:3],cx=cx,eye=eye,lens=round(lens+(int(sid[1:])%17)*.067+(n%9)*.08,3),dist=round(dist,2),close=bool(close),detail=text,title=a['title'],speakers=a['speakers'],subtitle=b.get('subtitle',''),part=sc['part'])
  allplans.setdefault(k,[]).append(plan)
 return allplans
if __name__=='__main__':
 out=design();save(w/'design.json',out)
 print(len(out),sum(map(len,out.values())),collections.Counter(Path(r['source']).parent.name for rows in out.values() for r in rows if not Path(r['source']).exists()))
 policy=read(ep/'_internal/reference_use.json')
 print(set(r['source'] for rows in out.values() for r in rows if r['source'] in paths and assets[paths[r['source']]]['sha256'] in policy['review']))


