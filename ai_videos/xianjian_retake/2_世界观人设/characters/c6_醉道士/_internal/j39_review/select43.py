import subprocess,json,shutil,hashlib,uuid,datetime
from pathlib import Path
w=Path(__file__).resolve().parent;c=w.parents[1];g=c.parent/'_internal/casting/G003'
drama=c.parents[2];root=drama.parents[1];repo=c.parents[1]/'_internal';nav=repo/'review_navigation.json';cc=repo/'continuity.json'
dst=c/'_internal/J43_selected';dst.mkdir(exist_ok=True)
def rel(f):return f.relative_to(root).as_posix()
def read(p):return json.loads(p.read_text('utf-8-sig'))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def put(f,x):
 b=w/'pre_choice'/f.relative_to(drama)
 if f.exists()and not b.exists():b.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(f,b)
 t=f.with_suffix('.tmp.'+uuid.uuid4().hex);t.write_text(x,encoding='utf8',newline='\n');t.replace(f)
def write(f,x,small=True):put(f,json.dumps(x,ensure_ascii=False,separators=(',',':')if small else None,indent=None if small else 2)+(''if small else '\n'))
gallery=read(g/'index.json');role=gallery['roles'][0];source=g/gallery['edition']/'J43.png'
assert sha(source)==sha(w/'J39C.png')==next(p['sha256']for p in role['options']if p['code']=='J43')
sheet=dst/'J43.png';shutil.copy2(source,sheet)
tiles={'J43_views':(0,0,887,887),'front':(0,0,365,887),'side':(368,0,211,887),'back':(586,0,301,887),'identity':(888,0,441,442),'amused':(1331,0,443,442),'laughing':(888,444,441,443),'focused':(1331,444,443,443)}
for name,(x,y,width,height)in tiles.items():
 subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(sheet),'-vf',f'format=rgb24,crop={width}:{height}:{x}:{y}:exact=1','-frames:v','1',str(dst/(name+'.png'))],check=True)
def pic(name,label):return dict(label=label,path=rel(dst/(name+'.png')))
doc=read(cc);person=next(q for a in doc['groups']for q in a['cards']if q['id']=='c6')
assert person['role'].endswith(('J39','J43'))
original=next(q for a in (read(w/'pre_choice'/cc.relative_to(drama)) if (w/'pre_choice'/cc.relative_to(drama)).exists() else doc)['groups']for q in a['cards']if q['id']=='c6')
previous=original['images'][0].copy();previous['label']='J39 · 前版三视图'
person.update(role='酒剑仙 · J43',summary='酒剑仙定妆 J43。讨酒时眼角带笑，谈起剑法，眉峰压低，目光不再游移。声音沿用 A。早期试镜与第一集已拍镜头仍为 J39。',evidence='G003 门前讨酒、G005 饮尽桂花酒、G006 约定学剑。深灰旧袍，灰布高髻，细髭尖须。暗红绳从本人左肩垂至左腰，只挂一只双节葫芦。',images=[pic('J43_views','J43 · 正侧背'),pic('identity','J43 · 自然正脸'),pic('front','正面'),pic('side','侧面'),pic('back','背面'),pic('J43','J43 · 多视图原图'),previous])
person['studies']=dict(title='J43 · 定妆与神态',note='讨酒时笑意先到眼角。说到教剑，笑声停住，目光才落到逍遥脸上。',groups=[dict(label='定妆全图',pictures=[pic('J43','左侧看服装与葫芦位置，右侧看四种神态')]),dict(label='表情',pictures=[pic(k,n)for k,n in [('identity','平静'),('amused','讨酒'),('laughing','开怀'),('focused','谈剑')]]),dict(label='前后对照',pictures=[pic('J43_views','J43 · 本次定稿'),previous])])
person['audition']['label']='J39 · 前版试镜，保留作声音对照'
person['voiceOptions']['takes'][0]['label']='A · 沿用原声线'
for q in person['images']:assert (root/q['path']).exists()
links=read(nav);links['casting']['c6']['label']='酒剑仙 · 已选 J43 · 历次选角'
role['caption']='已定妆 J43「剑师敛笑」。左侧是正面、侧面和背面，右侧是平静、讨酒、开怀和谈剑。其余版本留作对照。'
for p in role['options']:
 if p['code']=='J43':p['trait']='已选 · 剑师敛笑'
role['options'].sort(key=lambda x:x['code']!='J43')
write(dst/'decision.json',dict(choice='J43',instruction='好就J43吧',when=datetime.datetime.now().isoformat(timespec='seconds'),source=rel(source),sheet=sha(source),identity=sha(dst/'identity.png'),wardrobe=rel(dst/'J43_views.png'),voice='A',usage='只取正脸和服装三视图作为后续身份依据。表情和整版只供审看。保留 J39 原试镜和历史拍摄资料。',files={q.name:sha(q)for q in dst.glob('*.png')}),False)
write(g/'index.json',gallery,False);write(cc,doc);write(nav,links)
p=drama/'README.md';s=p.read_text('utf8');put(p,s.replace('酒剑仙沿用 J39，暂用 A 的十句对白。','酒剑仙[定妆 J43](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=cast&id=c6)，十句对白沿用声线 A。旧试镜及第一集已拍镜头保留 J39。'))
f=c/'c6_醉道士.md'
put(f,'# 醉道士 · 酒剑仙 J43\n\n[人物卡与实机对照](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=cast&id=c6) · [多视图原图](_internal/J43_selected/J43.png) · [自然正脸](_internal/J43_selected/identity.png) · [正侧背](_internal/J43_selected/J43_views.png) · [前版试镜](_internal/J39/c6_醉道士/c6_醉道士_turntable.mp4)\n\n'+person['evidence']+'\n\n他央求时故意把话说得很轻，听到“酒”就露出笑眼。问起学剑，笑声突然停了，目光落到逍遥脸上。\n\n## 连戏\n\n- 从大堂望向院子，他倚画面右侧门柱，右膝屈起，左腿伸向门口。只起身一次，穿过门槛走向院子。\n- 第五场喝空的是客人退回的白瓷壶。第六场约定明晚三更去十里坡山神庙。\n- 后续身份与服装看 J43 的自然正脸和正侧背。整版及四种神态只供审看。对白沿用声线 A，第一集原片及之前的七秒试镜仍是 J39。\n')
print(sha(sheet),rel(dst))
