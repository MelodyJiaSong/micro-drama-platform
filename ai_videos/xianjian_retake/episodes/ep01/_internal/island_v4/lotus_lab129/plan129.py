from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent.parent/'lotus_take128'))
from units import *
import copy,shutil,re
from PIL import Image
L=I/'lotus_lab129';N=E/'previews/ep03_lotus_lab129';J=N/'_internal';J.mkdir(exist_ok=True)
g0=doc['seedance']['groups']
cal=read(P/'_internal/calibration.json')
contracts=read(P/'_internal/appearance.json')
state=read(L/'continuity.json')
layout=sha(N/'full.blend');assert layout==read(L/'reopen.json')['layout']
cal.update(layoutSha256=layout,continuity=sha(L/'continuity.json'),predecessor=sha(P/'_internal/calibration.json'))
original={f['name']:f for g in g0 for f in g['inputs']}
notes={
 5:'他从入阵石堤看向彼此相接的青叶，石堤一直在身后。',
 11:'最后一片青叶贴着八角台外缘，踏上时先让观众看见两者如何相接。',
 12:'保持刚才踩过的青叶路一直通到台边。',
 13:'四块砖均为灰色，第一次经过不触发机关。',
 16:'右脚从八角台伸向褐叶，左脚仍踩台边。',17:'左脚最后离开石台，身后是刚离开的八角台。',18:'两只脚不挪窝，让身后台沿从近到远退走。',19:'鞋底和褐叶在同一位置，湿柱的倒影却在后退。',
 20:'灰白石柱从他身旁缓缓掠过。他先低头核对脚下，再循着柱脚的水痕抬眼。叶片载着他前进，两脚与叶脉的相对位置不变。',
 21:'同一丛白灰八棱石柱和湿润青苔从身侧移到船尾方向。荷叶前缘转向石堤。'.replace('船尾方向','身后'),
 22:'褐叶靠上西口时，前脚踏上折堤，露出湿石与水之间的落差。',
 24:'他听见记忆里那个人的交代，手指扣紧锤柄。回忆声后期处理，本人不开口。',
 27:'第一尊沿受力方向整块倾斜，石片逐层剥落。视线留在同一座折堤，不换成孤岛。',
 28:'转场已收好短锤，右手空出，莲蓬生在同一根有裂痕的石柱脚下。',
 35:'水面孤立折堤，维持上一镜的石沿、雾线和柱距。省去路程，右手已经从包里重新抽出短锤。',
 36:'明确跳过赶路，他已把锤子收回包里。',37:'略去赶路，右手已经取出短锤。',
 40:'清晰水面倒映白色莲瓣，脸部倒影被涟漪分开。',41:'右手从胯包抽锤，只抬到肩上。尚未击下。',
 42:'右手承接肩高，顺势向下，距莲瓣一掌急停。只有挥空的衣袖声，保持无撞击、无碎裂。',
 43:'只看玉像，不拍持锤的手。锤仍悬停在莲瓣前。',44:'右手从停住的位置放下，仅此一次，莲瓣没有碰伤。',
 46:'先落脚再发力。石武士的头顶大约是人高的两倍，石台边缘仍和来路相连。',
 47:'保持宽台和不规则碎石堆，脚边大小不一的断甲、断靴仍在原地。',48:'短锤垂在右腿外侧，石台宽度不变。',
 49:'褐叶靠近两片相邻的固定青叶。',50:'从褐叶迈向青叶，不换手。',51:'右手仍提着短柄锤，左臂平衡。',52:'落到对面褐叶后仍能看见身后两片青叶。',53:'保持一褐、两青、一褐的来路和折堤方向。',
 54:'第五尊的膝甲先裂，重心向外偏倒，画面结束前不切成碎块。',55:'承接已经倾斜的第五尊，石身倒下，散成大小不一的断甲和石块，石台宽度始终如一。',
 56:'一条可辨的发丝裂纹越过铜箍，停留半拍。',57:'锤面朝向少年的眼睛，目光再从裂纹转向最后一尊。',
 58:'锤在右手垂低，左手开启柱顶木箱。',59:'左手取符，右手的锤子在画外。',60:'左手将五张符一起装进右胯包，身后的空箱仍敞开。',61:'抬头望向堤端，木箱留在原处。',
 63:'右手主握，左手合拢辅助，直木柄保持刚性。',64:'直木柄不能弯折。石膝先裂，锤首、铜箍、木柄同一击全部崩碎，手掌张开。',
 65:'从同一膝甲裂缝往上碎，石身倾倒。脚旁可辨碎铁、铜片和木屑。沿用第六台的雾面与堤线，画面外是深水。',66:'第六台脚下只剩不规则碎石和锤屑。近水面开阔，没有密排浮叶。',
 67:'褐叶在柱墙边慢下来。远处白光先闪，人物才转头，视线锁定之后褐叶再转向。',68:'仅西北一格亮、灭、再亮，另外三格保持灰色。',69:'褐叶停在固定青叶外缘，不直接靠石台。',70:'上台后两片叶均在身后。',71:'鞋底完全落在闪白砖中央，远离四砖交点，白光才熄灭。青叶不动，仅褐叶消隐。',
 72:'仅首柱露水，远处仍为水面。',73:'从首柱稳住开始，柱子逐根上升，既有柱顶齐平且紧邻。',74:'从岸台迈步试踩，脚下没有跳跃的空隙。',75:'保持紧邻的八棱柱顶和原有桥面高度。',76:'脚步不停，直到石路和岸边湿土同时可见。',77:'前脚由最后一根白柱踏上桃林岸，后脚跟上。苔石刻字从上到下竖排。',
 78:'同一竖排碑刻，先默读。',79:'听到前方树丛里一声近处拨水声，转头停步。只拍他的反应。',80:'保留树丛后水声的方向，停在第一次见面之前。'}
def put(file,dest):
 dest.parent.mkdir(exist_ok=True,parents=True)
 if not dest.exists()or sha(dest)!=sha(file):shutil.copyfile(file,dest)
 return dest.as_posix()
def build(j,arm=''):
 g=copy.deepcopy(g0[j-1]);row=cal['shots'][j-1];gid=g['id']+arm;g['id']=gid
 root=J/gid;slot=root/'upload';sources=g['inputs']
 shot=g['shots'][0];stage=shot['staging'];oldtag=stage['view']
 geo=next(f for f in sources if f['tag']==oldtag)
 master=sources[1]
 assert master['role'].startswith('场景主图')
 retained=[]
 for f,key in [(master,'本地空景'),(geo,'本地机位')]:
  if arm=='B' and key=='本地机位':continue
  retained.append(dict(f,tag=key,path=put(f['path'],J/'local'/row['camera']/Path(f['path']).name)))
 space=g['space'];space.update(place='荷叶水阵 · 空间校准 129',layout=(N/'full.blend').as_posix(),sha256=layout,localReferences=retained)
 space['master'].update(layoutSha256=layout,tag='本地空景')
 choice=sources[0].copy()
 if j in range(18,23) or j in [28,29,30,31,32,33,34,36,39,49,50,51,52,58,59,60,61,79]:
  src=L/('water-020.png' if arm=='C' else 'water-general.png')
  with Image.open(src)as photo:choice.update(width=photo.width,height=photo.height)
  choice.update(path=src.as_posix(),bytes=src.stat().st_size,sha256=sha(src),name='CAM.020 四柱实景' if arm=='C' else '雨后水道 · 实景外观')
  contract=dict(path=src.as_posix(),sha256=sha(src),tag='@图片1')
  if arm:
   if arm=='A':contracts[row['shot']]={'byGroup':{}}
   contracts[row['shot']]['byGroup'][gid]=contract
  else:contracts[row['shot']]=contract
 files=[choice]+[x for x in sources[2:] if x['kind']=='image' and x!=geo]
 names=[x['name']for x in files]
 if '李逍遥'in names:
  for name in ['灰麻行囊','长身佩刀']:
   if name not in names:files.append(original[name].copy())
 if arm=='B':files.append(geo)
 assert len(files)<=9
 extra=[f for f in sources if f['kind']=='audio']
 for n,f in enumerate(files,1):
  f.update(tag=f'@图片{n}',path=put(f['path'],slot/(f'{n:02}'+Path(f['path']).suffix)))
 for f in extra:f['path']=put(f['path'],slot/'voice.mp3')
 g['inputs']=files+extra
 tag=files[-1]['tag'] if arm=='B'else '本地机位'
 stage['view']=tag
 front='古装真人实景电影，16:9，单镜连续表演。@图片1 提供自然光和环境实景质地，保持湿石、水纹与远山的空间层次。' if 3<=j<77 else '古装真人实景电影，16:9，单镜连续表演。@图片1 提供环境外观、光色和自然材质。'
 prefix=[front]
 if 3<=j<77:prefix.append('雨后散射光，八棱灰白石柱下缘沾苔，荷叶自然卷边、叶脉各异，青叶固定，铜褐叶载人漂行。')
 refs=[x['name']+x['tag']for x in files[1:]if x is not geo]+['声音'+x['tag'] for x in extra]
 if refs:prefix.append('，'.join(refs)+'。')
 if '李逍遥' in names:prefix+=['灰麻包从左肩斜挎到右胯，佩刀带鞘固定在左腰。人物外观沿用定妆，表情、手脚和衣摆由演员自然完成。']
 if arm=='B':prefix+=[tag+' 只标空间位置和遮挡，蓝色代表人、棕色代表包、灰色代表石柱。不沿用色块、轮廓材质或姿态。']
 if arm=='C':prefix+=['按实景图中四根石柱的左右顺序和柱脚水线构图。']
 if '石武士 · 同一尺寸'in names:prefix+=['每尊石武士连发髻高3.25米，不计基台。构图只见当前一尊。']
 if 29<=j<=31:prefix+=['只有一颗雪莲子，直径约一厘米，约为拇指甲宽的三分之二。']
 if 24<=j<=64 and '破天锤'in names:prefix+=['短柄直锤由右手主握，左手只在发力时辅助，不换手。']
 if 65<=j<=80:prefix+=['锤子已经彻底碎掉。']
 if j in (68,72):prefix+=['水面空镜。人留在画外。']
 if j==24:prefix+=['这是记忆插入，后期叠入人声。']
 g['prefix']='\n'.join(prefix)
 def clean(t):
  return t.replace('位置图定在','此处拍到').replace('位置图是','本镜拍到').replace('位置图取','拍到').replace('位置图省略了握柄的双臂','双手握紧短柄').replace('机位图定在','画面拍到').replace('位置图','画面')
 for k in ['positions']:stage[k]=clean(stage[k])
 stage['changes']={k:clean(v)for k,v in stage['changes'].items()}
 shot['text']=clean(shot['text'].replace(oldtag,tag if arm=='B'else '').strip())+notes.get(j,'')
 if j==20:
  shot['text']=(tag+' ' if arm=='B' else '')+stage['positions']+'。开镜先看脚下，两脚仍踩在同一道褐色叶脉上。雨后水纹从叶缘分开，近处一根白柱从肩旁向身后掠过。他微张双臂稳住身体，顺着柱脚抬眼，惊喜地脱口而出「这荷叶自己会动！」镜尾视线落向前方水道。'
  g['title']={'A' :'A · 写实环境图','B':'B · 写实环境图加几何位置图','C':'C · 依据本机位制作的写实图'}[arm]
 if '配乐' not in g['suffix']:g['suffix']+='不要生成背景音乐或配乐。'
 text='\n'.join([g['prefix'],shot['text'],g['suffix']])
 path=root/'prompt.txt';path.write_bytes(text.encode('utf8'));g.update(promptPath=path.as_posix(),promptSha256=sha(path))
 return g
groups=[]
for i in range(1,81):
 if i==20:
  a,b,c=[build(i,k) for k in 'ABC']
  a['alternatives']=[b,c];groups.append(a)
 else:groups.append(build(i))
write(J/'appearance.json',contracts);cal.update(appearanceSha256=sha(J/'appearance.json'))
registered=E/'_internal/appearance'/(layout+'.json')
assert not registered.exists() or sha(registered)==sha(J/'appearance.json')
put(J/'appearance.json',registered)
write(J/'calibration.json',cal)
for g in [*groups,b,c]:g['space'].update(calibration=(J/'calibration.json').as_posix(),calibrationSha256=sha(J/'calibration.json'))
result=copy.deepcopy(doc);result.update(title='第 3 集 · 荷叶水阵 · 机位对照 129',tagline='80 镜完整预演，S34 st17 可以切换三套拟上传资料。仅这一个镜头准备试拍，其他组供审稿。')
result['seedance']['groups']=groups
result['items'][58]['image']=(L/'charms-box.png').as_posix()
result['video']=(N/'review.mp4').as_posix()
result['sha256']=result['seedance']['cutSha256']=sha(N/'review.mp4')
result['editVersion']=hashlib.sha256((sha(J/'calibration.json')+result['sha256']+a['promptSha256']).encode()).hexdigest()[:12]
result['pairedPreview']=dict(path=(N/'paired.mp4').as_posix(),sha256=sha(N/'paired.mp4'),cutSha256=result['sha256'])
link='/episode-preview?path='+N.as_posix()+'&v='+result['editVersion']
result['navigation']=[dict(label='机位试拍 A/B/C',href=link+'&view=seedance&scene=s34&shot=st17')]+[dict(label=x['label'],href=link+'&scene='+x['href'].split('&scene=')[-1])for x in doc['navigation'] if '&scene='in x['href']]
(N/'preview.json').write_bytes(json.dumps(result,ensure_ascii=False,separators=(',',':')).encode('utf8'))
print(link,len(groups),len(a['inputs']),len(b['inputs']),len(c['inputs']))