"""三版共用同一逐镜时轴和拟用参考。只有本地审看，不含生成、登录或上传。"""
from reels import *
from fittings import look
import math
directions=dict(ln.split(' ',1)for ln in (V/'action.notes').read_text('utf8').splitlines()if ln.strip())
assert set(directions)=={q['sid']for q in tl}
places=get(V/'places.json')
sub=get(V/'voices.json')
def rootset(pl):return review_base(pl)
sun={
 'bank':'八月向晚，夕阳从江面反过来，薄雾里能见对岸青山，褐红的乌桕叶微动。',
 'inn':'江面余晖穿过木格，门口亮，炊烟背后的酒桌暗一档，碗沿带暖光。',
 'yard':'低斜暖光透过篱笆，柴门与屋后留阴影。秋田无雪。',
 'grove':'三更，树影把月光切断，猎物在暗处只露轮廓，借微光辨清人脸。入秋尚未下雪。',
 'shut':'雪后灰白漫射光，门槛的浮雪无人踩过，铜锁上积了灰和薄雪。',
 'guo':'窗纸透进雪光，室内有暖炭，旧织物与木器吸光。',
 'home':'隔扇透着冷色，油灯从侧面照出酒气和眼神，旧桌油亮，角落幽暗。',
 'snow':'门外冷蓝雪光，屋内的黄光擦过门框。细雪在前后景有速度差，脚步留下连续足迹。',
 'pine':'柴屋外，深蓝的雪夜。灯笼照亮一小圈雪和人物手指，松枝压雪，气息可见。',
 'shed':'柴房里只有近处一盏油灯，竹篾和木柴投下不齐的影子，外面是雪光。',
 'deal':'暗雨夜，驿舍窗纸很暗，烛火的反光在银锭边缘，不能照亮整个房间。',
 'raid':'早春深夜，屋檐和土墙被不稳定的火光擦亮，烟逐渐遮住远侧，全程无雪。',
 'road':'天色未明，柳树遮住官道的一侧，湿泥上有细反光，远处火色将尽。',
 'turn':'天将亮，澄灰晨雾贴地，柳条前后错开，追兵从后景进入。',
 'bed':'天亮后细软的天光穿过素帐，油灯将熄。留意包惜弱干裂的嘴唇和疲惫。',
 'stop':'旅店里薄暮压窗，旧麻布泛灰，人物之间隔着一张木桌的宽度。',
 'journey':'早春江南，堤边疏柳，草色刚返青，逆光中有轻尘。',
 'market':'嘉兴午后，檐影分明，铺面由深向浅退开，尘土只起在马蹄旁。',
 'last':'日暮，侧窗余晖照着两副碗筷。远处光影渐暗，人物不看镜头。'}
fx={'bank':'浪拍河岸、绳缆和梨花板','inn':'从门口进来的江风与陶碗轻碰','yard':'院墙外鸡鸣、竹篱轻响','grove':'秋虫、落叶与林中回音','shut':'木门闷声、风卷雪粒','guo':'炉火、棉袄窸窣声','home':'酒桌细响与门外风声','snow':'踏雪和急促的呼吸','pine':'松针抖雪与风声','shed':'柴火爆裂和薄风穿隙','deal':'雨打檐木和金属轻碰','raid':'纷杂的蹄声、惊呼和燃烧的木料','road':'急蹄、缰绳牵动与风中柳叶','turn':'不同距离的马蹄和马嘶','bed':'帘布与门外低语','stop':'店外人声和楼板声','journey':'有远近的马蹄声','market':'街市人语与木轮滚过石板','last':'客栈的脚步和瓷碗声'}
detail={
 'a05':'铜钱从两指间滑进敞开的袋口，袋子由另一只手托住。','a24':'包惜弱双手托住小鸡，避开受伤的翅膀。','a41':'手从坑边拢土，金壶在坑底，逐渐被盖住。','b02':'指腹擦过锁身，灰尘沾在指上。','b12':'在腕脉处略停再松开，不凭空后退。','b23':'杨铁心借转身送枪，轴线连到下一镜。','b24':'两只手从枪头两边夹住，枪身一颤停下，不穿掌。','c02':'五人各拉一弓，拉弦手松开的瞬间弓臂回弹，每弓一箭。','c03':'一支来箭从指缝中被扣住，握住之后箭随手走。','c05':'角弓先掉，人后滑。青年受伤后不能再握弓。','c13':'食中二指轻搭腕上，孕妇不动。','c19':'刀尖落在乌木剑柄，绿皮鞘和金吞口不动。姓名用后期字层，勿生成文字。','c24':'两人各有一把绿鞘短剑。先交叉递出，接稳再松手，两剑互换。','c26':'郭家现在只有杨康这把剑。','c30':'手背试鼻息，不碰到箭杆。','c32':'箭已在地上，布条由两手拉紧。','c33':'门板贴地，先绷紧两条绳再拖动。','d07':'镜头认清公子，把阴谋留给观众，包惜弱并不在场。','d18':'一手控马，一手拉住包惜弱，先抓稳再托起。','d19':'包惜弱骑在前面，李萍落座在后，铁心扶住她再放手。','d29':'双手被缚，换脚发力，段天德应脚后退。','d37':'先相握，再失力滑开，杨铁心的手空了。','e11a':'李萍踩镫借力，先接手后坐稳。','e16b':'追兵扯住衣袖后李萍才失去平衡。','e18':'两名兵卒分执她左右两臂，她回头找人。','e21':'先抛出索圈，套住另一匹马头后绳子才拉直。','e22':'扶住肩背和上臂，切在重心被接住时。','f20':'镜头内始终两只碗。只翻左边一只，扣稳，手收回，右边一只不动。'}
def role(q,k):
 name=q['actorNames'][k];sid=q['sid'];pl=q['place']
 if k=='10'and sid=='e24':return '公子随从'
 if k=='14'and pl=='bank':return '年轻听客'
 if k=='8':return '黑衣青年'if sid<'d01'else '白帽公子'
 if k=='7'and sid<'b28':return '道人'
 if k in ('10','11','12','13'):
  if pl=='grove':return {'10':'内廷侍卫甲','11':'内廷侍卫乙','12':'内廷侍卫丙'}.get(k,'侍卫')
  if pl=='snow':return {'10':'黑衣随骑甲','11':'黑衣随骑乙','12':'黑衣弓手甲','13':'黑衣弓手乙'}[k]
  if pl=='turn' and sid>'e18':return {'10':'扮作义士的黑衣人','11':'追兵','12':'黑衣弓手甲','13':'黑衣弓手乙'}[k]
  return {'10':'军士甲','11':'军士乙','12':'弓手甲','13':'弓手乙'}[k]
 return name
def costume(q,k):
 # Different parts require different headwear, even for extras played by the same stand-in.
 if k=='10'and (q['sid']=='e24' or q['place']=='turn'and q['sid']>'e18'):return '10b'
 return look(int(k),q['sid'])
def support(q,k):
 st=q['actors'][k][3:];m=q['moves'].get(k,'idle');pl=q['place'];sid=q['sid']
 floor='木地板'if pl in 'guo home inn bed deal last shed stop'.split()else '雪地'if pl in ['pine','snow','shut']else '地面'
 if sid=='d18'and k=='6':return '地面借力登鞍'
 if m=='slide' or m=='slip':return '后鞍滑脱'
 if m=='mount':return '踩镫登上后鞍'
 if m=='drag':return '门板承托'
 if m in ('down','crawl'):return floor+'伏卧'
 if m=='spill':return '马鞍滑落至'+floor
 if m=='fall':return '跌向'+floor
 if m=='stand':return '座位起身落地'
 if m=='kick':return '地面起跳再落地'
 if pl=='bed'and k=='6'and 'sit'in st:return '床榻'
 if pl=='grove'and k=='4':return '双拐与地面'
 if not st:return floor
 return dict(sit='凳面',ride='马鞍',pillion='后鞍',kneel=floor+'跪姿',up='树枝')[st[0]]
@functools.lru_cache(None)
def library(pl):
 s=scene(pl,True);base=rootset(pl);m=get(base/'master/binding.json');cal=get(base/'camera.json')
 assert m['model']==s['model']==cal['binding']['model'] and m['sequence']==s['sequence']==cal['binding']['sequence']
 assert m['mode']=='sky'and m['px']==2560 and m['spp']==16 and not m['dof']
 allphotos={};track={};fixed=sorted(set(s['anchors']))
 for row in s['cuts']:
  key=row['key'];pic=base/'master'/('%03d.jpg'%row['n']);measurements=cal['shots'][key]
  assert measurements[2]['frame']==(row['start']+row['end'])//2
  with Image.open(pic)as im:
   assert im.size==(2560,1440)
   im.verify()
  h=sha(pic);allphotos[key]=h
  track[key]=dict(sid=row['sid'],src=rel(pic),sha256=h,sample=measurements[2],start=measurements[0],end=measurements[-1])
 assert len(allphotos)==len(list((base/'master').glob('*.jpg')))
 preference=['地形 · 前岸','水域 · 流向与波纹','茅舍 · 台基与檐柱','茅舍 · 瓦面正脊','门','地板','室内 · 地板与木梁','火盆','木桌','酒桌','木床','床榻','柜','窗扇','床柱','碗','碗口','篱笆','屋檐','木梁','灯笼','树干','老干','鸡笼','村舍','瓦当','柴架','桌面','楼 · 台基与檐柱','后墙','纸窗','枕头','檐柱','近景 · 林木','铜锁','船','水上 · 船舷桅帆']
 anchors=[n for n in preference if n in fixed]
 if len(anchors)<4:anchors+=list(n for n in fixed if '.'not in n and n not in anchors)[:6]
 anchors=list(dict.fromkeys(anchors))[:10];assert anchors
 file=base/'wide.json'
 ref=dict(layout=rel(base/(pl+'.blend')),layoutSha256=s['model'],anchors=anchors,measure=sha(base/'camera.json'),tool=sha(V/('match.py'if pl in get(V/'matched.json')else'render3.py')),views=track)
 if file.is_file():
  wide=get(file);assert wide['binding']['model']==s['model']and wide['image']==sha(base/'wide.jpg')
  ref['overview']=dict(path=rel(base/'wide.jpg'),sha256=wide['image'],pose=wide['binding'])
 dump(base/'master/source.json',ref)
 return s,ref,allphotos
def copyref(src,out,h):
 out.parent.mkdir(exist_ok=True,parents=True)
 if not out.exists():shutil.copyfile(src,out)
 if sha(out)!=h:raise ValueError(f'拟用参考有改动，须保留上一版再替换 {out}')
def describe(q,prev,camera):
 k=q['sid'];pl=q['place'];c={};changes={};rows=[];ends=[]
 for j,actor in camera['start']['actors'].items():
  x,y,z=actor['xyz'];u,v,b=camera['end']['actors'][j]['xyz'];name=role(q,j)
  roleid=('c'+j if int(j)<10 else 'ep01_'+j+'_'+name)
  place=support(q,j);last=prev.get((pl,roleid));c[roleid]=place
  if last!=None and last!=place:
   if k in detail:changes[roleid]=detail[k]
   elif q['moves'].get(j)in ('walk','stand','leave','sink','mount','down','slip','fall','spill','drag'):
    changes[roleid]=directions[k]
   else:changes[roleid]=f'剪切后{ name }由{last}转到{place}，按本镜起始姿态衔接'
  prev[pl,roleid]=place
  rows.append(f'{name}({x:.2f},{y:.2f})朝{actor["bearing"]:.0f}°，{place}')
  if math.hypot(x-u,y-v)>.35:ends.append(f'{name}移至({u:.2f},{v:.2f})')
 if not rows:positions='空镜，沿雪上的门板拖痕与脚印看向柴门，不入人'
 else:positions='布景平面位置以米计，朝负Y为0°。'+'，'.join(rows)+('。收尾'+'，'.join(ends)if ends else '')
 return dict(view='@视频1',range=[0,q['frames']/24.],positions=positions,contacts=c,changes=changes)
def group(q,prev):
 pl=q['place'];s,lib,allphotos=library(pl)
 k=q['sid'];n=q['n'];gid=f'G{n:03}';key=q['key'];root=V/'groupsE'/gid;up=root/'upload';record=lib['views'][key]
 stage=describe(q,prev,record)
 inputs=[];people=[];byref={}
 def add(src,tag,filename,role,expected,width,height,seconds=None):
  p=up/filename
  copyref(src,p,expected)
  d=dict(tag=tag,name=filename,kind='video'if seconds else'image',role=role,path=rel(p),bytes=p.stat().st_size,sha256=expected,width=width,height=height)
  if seconds:d['seconds']=seconds
  inputs.append(d);byref[tag]=rel(src)
 add(R/record['src'],'@图片1','01_view.jpg','场景主图 · 逐镜同位空景，固定透视和建筑关系',record['sha256'],2560,1440)
 for index,j in enumerate(sorted(q['actors'],key=lambda k:(int(k)!=q['lead'],int(k))),2):
  name=role(q,j);code=costume(q,j);where=V/'fittings'/code;asset=where/'reference.png';test=get(where/'check.json')
  assert test['size']==[1024,1536] and test['sha256']==sha(asset)
  tag='@图片'+str(index)
  add(asset,tag,f'{index:02}_look{code}.png',name+' · 本集全身造型参考，面貌、衣层与色彩',test['sha256'],1024,1536)
  people.append(tag+' '+name)
 v=qclip(n);receipt=get(v.with_suffix('.json'))
 assert receipt['binding']['original']==s['model'] and receipt['binding']['key']==key
 a=receipt['file'];assert a['frames']==q['frames']and not a['audio']
 add(v,'@视频1',v.name,'白模视频 · 取镜头运动、相对位置、朝向、动作节奏与遮挡',a['sha256'],1920,1080,a['duration'])
 prefix='写实南宋古装武侠，横屏。@图片1 只取场地透视与建筑关系，真实木纹、风化和生活痕迹。'+('入夜了。门外灯影晃过，床边只亮一盏油灯，白皮帽在灯影里很醒目。'if k in ('e23','e24')else'天色泛白，冷光从柴门透进来，灯芯已灭。'if k=='c39'else'积雪反光，院门已有第一道天光。'if k=='c40'else'晨光穿过窗纸照到热粥。'if k in ('c41','c42')else'数月后，早春夜里，灯影压在低处。'if k.startswith('d')and pl=='home'else sun[pl])
 if people:prefix+='造型对照如下，按动作和景别决定是否入画。'+'，'.join(people)+'。'
 seconds=q['frames']/24.;lens=record['sample']['lens'];focal=('%g'%lens)+'mm'
 line=f'单镜，{q["location"]}，{q["time"]}。参考{focal}。按真人自然速度拍摄，取{q["frames"]}帧，24帧每秒，约{seconds:.2f}秒。@视频1 全段只定机位、走位与节奏，前后留剪辑余量。'+stage['positions']+'。'+directions[k]
 for note in dict.fromkeys([detail.get(k,'')]+list(stage['changes'].values())):
  if note and note not in line:line+=note+('。' if note[-1]not in '。？！'else'')
 speeches=[]
 for c in sub:
  if c['sid']!=k:continue
  speaker=c['speaker']+('（画外）' if str(c['who'])not in q['actors']else'')
  speeches.append(f'{(c["enter"]-q["frame"])/24:.2f}秒起，{speaker}说“{c["words"]}”')
 line+=('，'.join(speeches)if speeches else '无对白。')+' 现场声保留'+fx[pl]+'。'
 suffix='手指落点、道具重量与脚底支撑可信，保持目光方向和人物特征。无慢动作、重复发力、字幕、题字、现代物件或配乐。'
 master=dict(tag='@图片1',layoutSha256=s['model'],anchors=lib['anchors'],views=allphotos,view=key)
 space=dict(place=pl,mode='video',layout=lib['layout'],sha256=s['model'],why=directions[k]+'核对完整镜内走位与相对遮挡。',master=master)
 msg='\n'.join((prefix,line,suffix));target=root/'prompt.txt'
 write(target,msg);dump(root/'reference_sources.json',dict(item=n,boardSid=k,selection=byref,shotMeasuredBy=rel(rootset(pl)/'camera.json'),middle=record['sample']['frame'],model=s['model']))
 assert len(inputs)<=10 and len(msg)<1600
 return dict(id=gid,title=key+' · '+q['title'],seconds=max(4,math.ceil(seconds)),prefix=prefix,suffix=suffix,promptPath=rel(target),promptSha256=sha(target),inputs=inputs,space=space,shots=[dict(item=n,text=line,staging=stage)])
def make_groups(extract):
 prev={};gs=[]
 for q in tl:
  if extract and q['place']not in extract:continue
  g=group(q,prev);gs.append(g)
  if len(gs)%20==0:print('复核到',g['id'],flush=True)
 if not extract:
  assert len(gs)==len(tl)
  dump(V/'inputs.json',gs)
  dump(V/'filming.json',dict(project='射雕英雄传',episode='ep01',edition='3E',status='review',fps=24,shots=[{k:val for k,val in q.items()if k not in ('action','pic','base','cast')}|dict(action=directions[q['sid']],camera=library(q['place'])[1]['views'][q['key']],group=g['id'])for q,g in zip(tl,gs)]))
 print(len(gs),'组，共',sum(len(a['inputs'])for a in gs),'份本地原件')

if __name__=='__main__':make_groups(sys.argv[1:])
