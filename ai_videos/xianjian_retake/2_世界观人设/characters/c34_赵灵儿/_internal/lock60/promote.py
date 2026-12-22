from paint import *
from split import get
import zipfile,datetime,re
sys.path.insert(0,str(root))
from tools.character_sheet import compose
assets=c.parent.parent
cc=assets/'_internal/continuity.json';nav=assets/'_internal/review_navigation.json';casting=c.parent/'_internal/casting/G189';castweb=p/'arc_v4_cast/index.html'
views=c/'views';role=c.name;sheet=views/(role+'_views.png')
selected=c/'赵灵儿表情对照第五轮/ZL60.png'
assert sha(selected)==sha(src)
chosen=[i for group in groups for i in group]
def backup(f):
 t=w/'before'/f.relative_to(d)
 if f.is_file() and not t.exists():
  t.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,t);assert sha(t)==sha(f)
def put(f,data):
 backup(f);f.parent.mkdir(exist_ok=True,parents=True)
 tmp=f.with_suffix(f.suffix+'.zl60tmp')
 if isinstance(data,Path):shutil.copyfile(data,tmp)
 else:tmp.write_text(data,encoding='utf8',newline='\n')
 tmp.replace(f)
def commit(f,o,compact=True):
 txt=json.dumps(o,ensure_ascii=False,separators=(',',':')) if compact else json.dumps(o,ensure_ascii=False,indent=2)
 put(f,txt+'\n')
def ref(f,name):return dict(path=rel(f),label=name)
def view(t):return views/f'{role}_{t}.png'
def pics():
 for k in ['front','side','back']:
  img=w/(k+'.png');put(view(k),img)
  if k=='front':put(c/(role+'.png'),img)
 backup(sheet);print(compose(views,role)['status']);assert compose(views,role)['status']=='current'
 for j in range(4):
  ff('-i',src,'-vf',f'crop=620:620:{j%2*627+3}:{j//2*627+3}','-frames:v',1,w/f'look{j}.png')
 design=[ref(w/f'look{j}.png','ZL60 · '+v)for j,v in enumerate(['浅笑','惊喜','偷笑','开怀'])]
 angles=[ref(view(t),'ZL60 · '+name)for t,name in [('front','正面'),('side','侧面'),('back','背面')]]
 obj=read(cc);card=next(row for g in obj['groups']for row in g['cards']if row['id']=='c34')
 card.update(summary='ZL60 · 清亮杏眼，双髻配白珠花和淡蓝飘带。白交领、宽袖，宝蓝暗花长比甲垂至膝上，浅蓝细腰绳，白束脚裤配蓝边布鞋。',evidence='先看她的眼睛。初见时警惕，听到逍遥也自幼失去双亲，目光放软。报上名字时，她忍不住先笑了。语气清亮亲切，说完「你呢」等他回应。')
 if 'audition'in card:
  card['previousAudition']=card.pop('audition')
  card['previousAudition']['label']='旧版 ZL10 · 历史试镜'
 card.pop('screenTestAudio',None)
 card['images']=[ref(sheet,'ZL60 · 正侧背全身'),ref(selected,'ZL60 · 定版原图')]+angles+design[:1]
 card['studies']=dict(title='赵灵儿 · ZL60 定妆',note='定版原图取自第五轮。表情与三视图用于核对故事板。旧版转身试镜仅作历史留存。',groups=[dict(label='四种表情',pictures=design),dict(label='全身定妆',pictures=angles)])
 commit(cc,obj)
 nd=read(nav);nd['casting']['c34']['label']='赵灵儿 · 已定 ZL60 · 历次选角';commit(nav,nd)
 for f in [casting/'index.json',casting/'v10/_internal/index.json']:
  ix=read(f);rec=ix['roles'][0];assert rec['character']==role
  rec['caption']='定版 ZL60 · 三款融合 · 保留历次选角'
  rec['options']=[q for q in rec['options']if q['code']!='ZL60']
  for q in rec['options']:
   if q['code']=='ZL10':q['trait']='前版 · 晴光扑面'
  rec['options'].insert(0,dict(code='ZL60',trait='已选 · 灵犀',note='灵儿正式定妆，ZL43、ZL45、ZL48 三款融合。',sha256=sha(src)))
  put(casting/'v10/ZL60.png',src);commit(f,ix,False)
 decision=dict(selected='ZL60',source=rel(selected),character=role,sha256=sha(src),decision='用户确定 ZL60 为赵灵儿定版。',time=datetime.datetime.now().isoformat(timespec='seconds'),artifacts={rel(f):sha(f)for f in [sheet,view('front'),view('side'),view('back'),c/(role+'.png'),selected]})
 save(w/'decision.json',decision);put(casting/'selected/ZL60/selection.json',w/'decision.json')
 put(c/(role+'.md'),f"""# 赵灵儿 · 仙灵岛少宫主 · ZL60

{card['summary']}

{card['evidence']}

> 我叫赵灵儿，你呢？

[定版四格](赵灵儿表情对照第五轮/ZL60.png) · [全身三视图](views/{role}_views.png) · [实机对照](_internal/game.png) · [声音参考](views/{role}_audio.mp3)

[人物卡](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=locals&id=c34) · [仙灵岛](http://127.0.0.1:8766/episode-preview?path={rel(board(3,5))}&audio=1) · [既不回头](http://127.0.0.1:8766/episode-preview?path={rel(board(4,5))}&audio=1)

本轮定版涵盖人物静态图和故事板。[此前的转身试镜](_internal/recast_ZL10/c34_ZL10_turntable.mp4) 为旧版 ZL10。
""")
 print('card',cc.stat().st_size)
if __name__=='__main__':pics()
