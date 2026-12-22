from cast_compare import *
import runpy
dest=work/'retake_B'
dest.mkdir(exist_ok=True)
filming=ep/'filming.json'
files=[bp,pp,cc,nav,reg,filming]
def baseline(f):
 p=dest/'before'/f.name
 if not p.exists():
  p.parent.mkdir(exist_ok=True)
  shutil.copyfile(f,p)
 return read(p)
def snapshot():
 for f in files:baseline(f)
 for job in baseline(pp)['content']['scenes'][0]['groups']+baseline(pp)['content']['scenes'][0]['shots']:
  p=pack(job['id'])
  if not (dest/'before'/job['id']).exists():
   shutil.copytree(p,dest/'before'/job['id'])
key='c1B_选角近照'
face='男伙计二十二岁。脸以选角近照为准，三视图只取肩腰比例、马尾、米白布带与服装。眉弓自然舒展，保留眼尾弧度、颊部浅酒窝和下颌宽度。微笑时先提嘴角，双颊带动下眼睑，瞳孔仍看得见，眉间放松。笑时不压眉、不挤成一条缝，不拉尖下巴，眼下肤色自然。'
start='他绕过挡住视线的岩柱，才看见碎石正封住前方亮口'
react='他立刻压低重心向外侧避开落石，急收剑身，贴着弯道外壁擦出一串火星'
stop='剑尖沿岩面滑入斜缝，剑身骤停'
lock={'start':[start],'bridge':[react],'end':[stop]}
boots='两只黑靴一前一后，前脚在剑身中段，后脚在护手前的平刃上。双膝一起屈伸，两脚始终压实同一柄长剑。转弯只换重心，后脚不抬起。'
entry='前一击震裂岩檐，碎石声由身后滚向前方。刚出水幕，他看见分叉的水道，敏捷地向右绕过第一根石笋。远处有一道亮口，他顺水道向亮处切弯。'
cave=entry+start+'。'+react+'。'+stop+'。'+'这时两脚才脱离剑面，他借惯性跌到外侧宽岩台，屈膝撑地。银剑留在斜缝，红柄在他头顶颤动。'
angle='开场以靴底斜侧全景交代两个落脚点，随人入弯转为后侧跟拍，岩柱短暂遮挡视线，转出时再交代落石封口。最后转回侧全景，同时看清火星、剑尖和双脚。外壁从侧边掠入，绝无朝着可见墙面直飞的等待。'
reach='他起身去够红柄，指尖只差一寸。紫袖掠过，婶婶从梦外叫他。'
room='枕头在床的画左端，床沿横向，右窗晨光，床前过道通到画右。婶婶在床边靠脚端的右前景，朝左看他，始终站在床前地面，绝不从他背后出现。右手低握同一把铁锅铲，左手空着。木剑靠在床头柜旁。'
bed={
2:('枕边抓空','他面向床外侧卧，脸颊陷在画左的圆枕里，肩还贴着床。露在被外的手顺着梦里够剑的动作一抓，攥空了，眼睛仍闭着，含糊说梦话。','床沿高度近景，从松开的指尖移到压着枕头的脸，肩、肘、腕连在画内。'),
3:('床边反问','婶婶在床脚一侧俯身看他，学他的腔调反问，尾音落下才用铲背轻敲床沿一次。他仍躺着。','顺枕边仰拍她的中近景，左下留被角，锅铲低于腰。'),
4:('一惊坐起','敲击声让他睁眼，先找声音，认出她，撑肘翻身坐起。婶婶仍在画右近处，给他让出落脚处。','回到斜侧双人中景，从肩离枕到手掌撑床完整可见。'),
5:('滑到床前','被角随腰一滑，他从床沿滑坐到地上，手肘搭回床沿，仰着脸把喊疼变成撒娇。婶婶低头看着他。','顺动作下摇，保留两人高低差，拍清支撑手和两只脚。'),
6:('怪床脚','他收腿屈膝，单手一按床沿，木楔松出来一点。他低头一看，有了借口，赶忙抬眼赖床。','跟视线切床脚，手仍在床沿，他没有站起来。')}
def hnum(h):return int(h['id'].split('st')[-1])
def replace_act(t,act):return t.split('表演：')[0]+'表演：'+act+'\n声音：'+t.split('声音：',1)[1]
def revise(job):
 grp='_g'in job['id'];n=0 if grp else hnum(job); k=int(job['id'].split('_g')[-1]) if grp else 0
 if n==24:return
 refs=job['refs'];t=job['text']
 photo=next((ref for ref in refs if ref['key']=='c1B_中性正脸'),None)
 if photo:
  photo.update(key=key,path=rel(look))
  t=t.replace('c1B_中性正脸',key)
  t=re.sub('同一位二十二岁男伙计，.*?体态与服装依三视图。',face,t)
  t=t.replace('和人说话时较多用眼神和嘴角，不挤眼、不咧嘴傻笑，保留自然肤色与真实眼神光。','')
  t=t.replace('话时微眯眼','话时眼神放松')
 if k==2:
  t=t.replace('开场青年已站在飞剑上疾飞，',boots+'开场青年已站在飞剑上疾飞，').replace('双膝微屈','双膝微屈')
  t=t.replace('迎风刚露一点得意','迎风抬眼，嘴角刚泛起一丝得意，眉头放松')
 if n==23:t=replace_act(t,'青年向画右飞跃，双脚落剑即飞。'+boots)
 if k==3 or n==25:
  job['duration']=15 if k==3 else 11
  if k==3:
   refs[:]=[q for q in refs if q['kind']=='audio' or q['key'] in ['c1_李逍遥',key,'p26_梦中飞剑','bg90_玄岩深洞']]
  t='真人武侠电影，清晨瀑布后的湿岩廊，天光从左后照入，水雾贴地。背景图仅取岩质、光色和落地岩台，弯前看不见弯后。剑尖向右，红柄在左。'+face+boots+angle+'\n表演：'+cave
  if k==3:t+=reach+'切在衣袖遮镜处。\n声音：'+job['text'].split('声音：',1)[1]
  else:t+='结束在抬头看剑。\n声音：风啸、石块砸落、刮擦短响、卡剑脆响、落地声依次发生。无对白、音乐、字幕。'
  t='\n'.join([job['id'],f"时长：{job['duration']}秒",'比例：16:9','参考：'+'、'.join(chr(96)+r['key']+'=>@'+chr(96)for r in refs),t])
 if k==4 or n in bed:
  m='写实古装电影，客栈卧房清晨。'+face+'\n空间与连续性：'+room
  act=''.join(row[1]+row[2] for row in bed.values()) if k==4 else bed[n][2]+bed[n][1]
  if n==4:
   refs[:]=[ref for ref in refs if ref['kind']!='audio']
   job['duration']=4
  if n==5:
   refs.append(next(ref for ref in baseline(pp)['content']['scenes'][0]['shots'][6]['refs']if ref['kind']=='audio'))
   job['duration']=7
  sound='无对白，只有衣料摩擦声和一声吸气。' if n==4 else ((baseline(pp)['content']['scenes'][0]['shots'][6]['text']if n==5 else t).split('声音：',1)[1])
  t='\n'.join([job['id'],f"时长：{job['duration']}秒",'比例：16:9','参考：'+'、'.join(chr(96)+r['key']+'=>@'+chr(96)for r in refs),m,'表演：'+act,'声音：'+sound])
 if k==6 or n==14:
  t=t.replace('低声拿回家吃饭逗她','低声拿回家吃饭逗她，先看她的眼睛，等她松口气才抿唇轻笑').replace('低声问回家吃饭的事。','低声问回家吃饭的事，见她松口气才抿唇轻笑。')
 job['text']=t
 assert not shot_pack.model_problems(job,'seedance2.5'),(job['id'],shot_pack.model_problems(job,'seedance2.5'))
def prepare():
 snapshot()
 source=baseline(pp);scene=source['content']['scenes'][0]
 for j in scene['groups']+scene['shots']:revise(j)
 save(dest/'candidate.json',source)
 save(dest/'lock.json',lock)
 print('draft',len(scene['groups']+scene['shots']))
if __name__=='__main__':prepare()
