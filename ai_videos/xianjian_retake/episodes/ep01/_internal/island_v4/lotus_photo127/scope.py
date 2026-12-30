from base import *
from tools import production_checklist as pc
from tools import video_review as vr
from datetime import datetime
pr=read(H/'conform/review-ready/scope.json')
prior=read(W/'remaining/scope.json')
state=D/pc.STATE
source=Z/'preview.json';d=read(source)
before=read(F/'reviewed-before-notes.json')
assert sha(F/'reviewed-before-notes.json')==read(F/'observer-b.json')['source']
assert d['items']==doc['items']==before['items']
assert all(a['inputs']==b['inputs'] and a['shots']==b['shots'] and a['suffix']==b['suffix'] for a,b in zip(d['seedance']['groups'],before['seedance']['groups']))
assert prior['uploadFailedOnly']['state']=='upload_failed'and not prior['uploadFailedOnly']['credit_count']
assert {p.parent.name for p in W.glob('M*/original.mp4')}==set(pr['groups'])-set(prior['groups'])
old='641368b3f67647d8b57a05701d4dbc34'
assert not (vr.QUEUE/old/'clicked.json').exists()
assert set(prior['groups'])=={r['group']for r in vr.load(old)['plan']['rows']}
strong={
 3:'蓝色人形直接出现在石堤上。补真人背影定妆，保留越肩揭开池面的连续动作。',
 4:'断堤和叶面呈硬质模型，水面平涂。还原长年积水的旧石和有卷边的青叶。',
 5:'一串同尺寸的浅绿圆垫吞掉了池水纵深。重拍带雾、不同叶缘和露珠的远景。',
 7:'第一步踩上了成排铜盘，接不住相邻青叶特写。只踏第一片固定青叶。',
 10:'下一步又变成铜色圆垫，背景有塑料花。保持青叶湿润的叶脉与脚下受力。',
 11:'整条绿叶路变成了铜盘列，漂叶被提前使用。保留能走的惊喜反应。',
 12:'石台外圈和上台前的叶路像同色模型，恢复四砖与湿石之间的质地差别。',
 13:'近景台面干净光滑得像灌模，砖纹与相邻镜头不接。踏上湿石，四砖都暗。',
 14:'俯拍时岸边、水色和背景圆叶过于规整。沿用八角台定稿和雨后天光。',
 15:'铜褐叶与平板台岸像摆件。以同一湿石边界衔接蹲下观察。',
 16:'压叶时石边过于光洁。统一平台质地，脚下叶缘随受力带起水纹。',
 17:'离岸时背景多枚塑料绿片和光滑积木石台。保持脚与同一褐叶同步。',
 18:'人物落脚到水上，旧替换条没有完整交代后望离岸。保留同期反应，褐叶始终托住人。',
 20:'人物身后出现平贴圆叶和模型柱。保留台词，柱墙带水线与倒影。',
 21:'人和叶分离，失去支撑。后望寻找落点时脚始终随叶一起走。',
 22:'靠岸石台和青叶像平板模型。按同机位石台轮廓和湿石细节接上落脚。'}
reasons={f'M{k:03}':'重拍。'+v for k,v in strong.items()}
assert set(reasons)==set(pr['groups'])-set(prior['groups'])
for key,reason in prior['groups'].items():
 reasons[key]=('未拍成。上次止于上传，未取得成片。'if key=='M023'else'未拍摄。')+reason
keep=pr['keep'];assert not set(keep)&set(reasons) and len(reasons)==72
secs=sum(g['seconds'] for g in d['seedance']['groups'] if g['id']in reasons)
assert secs==289
for k in keep:assert (H/'conform'/(k+'.mkv')).is_file()
assert read(F/'guard.json')['source']==sha(source)
oldrec=read(H/'conform/review-ready/sync-speech.json')
for key,item in oldrec['lines'].items():
 g=next(a for a in d['seedance']['groups']if a['id']==key)
 assert g['shots'][0]['text'].replace(g['shots'][0]['staging']['view'],'@图片1')==item['text']
 assert item['instruction']==g['suffix']and item['voice']==g['inputs'][-1]['sha256']
assert all(read(F/'measure.json')[str(j)]['checks']for j in (3,33,34,36,50,51,72,77,79))
notes=dict(appearance='定稿图仅提供外观。第二张空景按同机位标定边界，位置图随镜绑定，角色由单独定妆处理。仅供审看的双层预演不上传。',
 changes=['M077 去除横切桃树的平面，露出碑身。M079 反打改回水面和柱列。','M003、034、036 加大路石和水色差。M072 柱顶标高约0米，水面-0.215米。','M068、071 的青色仅为位置信号，定稿和提示词均要求西北单格闪白光。','M010、033、050、051 的体块重心不是鞋底。保留前后脚分别踩实的动作说明，须在回片逐帧核脚底。M070、074 先踩实再移重。','M005、011 加入叶缘、叶径、虫孔的自然差异，M073 逐柱保持高差并区分水痕、崩角及苔斑。'],
 limitation='已证实外观文件、机位与提示词绑定关系。不能据此判定未来成片的材质、脚下受力或对白已达标。')
dump(F/'inspection.json',dict(source=sha(source),previous=sha(F/'reviewed-before-notes.json'),**notes))
dump(F/'scope.json',dict(source=source.as_posix(),sha256=sha(source),revision=127,groups=reasons,redo=list(strong),keep=keep,remaining=list(prior['groups']),seconds=secs,estimated=secs*20,prior=old))
print('scope',len(strong),len(prior['groups']),len(keep),secs,sha(source))

