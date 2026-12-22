from boards import *
from urllib.parse import quote
from tools import shot_pack,reference_use
import zipfile,io,csv
role=li.name
c=li;d=show
host='http://127.0.0.1:8766'
def media(f):return host+'/api/media?path='+quote(rel(f))
def link(n):return '/episode-preview?path='+rel(new(n))+'&audio=1'
def stamp(f):return int(Path(f).stat().st_mtime*1000)
def ref(f,name):
 assert f.is_file(),f
 return dict(path=rel(f),label=name)
def view(k):return li/'views'/f'{role}_{k}.png'
sheet=view('views')
castweb=p/'arc_v4_cast/index.html'
casting=chars/'_internal/casting/G189'
vdir=li/'赵灵儿表情对照第八轮'
movie=li/(role+'_turntable.mp4')
home=host+'/drama?drama=ai_videos/xianjian_retake&deck=locals&id=c34'
speech=w/(role+'_ZL75.mp3')
titlemap=json.loads((vdir/'index.html').read_text(encoding='utf8').split('const titles=')[1].split(',$=')[0])
def faces(which):return [ref(vdir/f'ZL75_{id}.png',name)for id,name in titlemap.items()if id.startswith(which)]
def put(f,s):backup(f);txt(f,s)
def commit(f,obj,pretty=None):
 prevtext=f.read_text(encoding='utf8') if f.exists() else ''
 if pretty is None:pretty=2 if prevtext.startswith('{\n  "')else 1 if prevtext.startswith('{\n "')else 0
 out=json.dumps(obj,ensure_ascii=False,indent=pretty)if pretty else json.dumps(obj,ensure_ascii=False,separators=(',',':'))
 if prevtext.strip()!=out:put(f,out+'\n')
def updateobj(f,func):
 before=sha(f);obj=read(f);func(obj);assert sha(f)==before,f;commit(f,obj)
def packs():
 f=ep/'_internal/reference_use.json'
 pack=w/'sample';(pack/'upload').mkdir(exist_ok=True,parents=True)
 rec=dict(file='01_ZL75.png',tag='@图片1',kind='image')
 promote(sheet,pack/rec['file'])
 h=sha(sheet);v=sha(pack/shot_pack.upload_copy(pack,rec))
 def apply(m):
  r=m['assets'][rel(sheet)]
  assert r['use']=='identity' and h not in m['review'] and v not in m['review']
  r.update(sha256=h,upload=v)
  m['allowed'][h]=['identity']
  for k in chosen:
   if get(k).exists():m['review'][sha(get(k))]=rel(get(k))
 updateobj(f,apply)
def setcard(t,shots=False):
 t.pop('previousAudition',None)
 t['summary']='ZL75 · 仙灵岛少宫主。杏眼清澈，鼻尖微翘，嘴角自然上扬。双髻配白珠花，浅蓝飘带垂到背后。白交领、宝蓝暗花长比甲，白裤配蓝带布鞋。'
 t['evidence']='她先看一眼来人，才决定要不要笑。听见逍遥也自幼失去双亲，眼里的警惕慢慢散去。报上名字时，笑先到了眼睛里。问完「你呢」，停一下，等他接话。'
 t['audition']=dict(label='ZL75 · 全身转身试镜',path=rel(video),text='我叫赵灵儿，你呢？',seconds=7,model='seedance2.5',sha256=sha(video))
 t['screenTestAudio']=rel(speech)
 angles=[ref(view(k),n)for k,n in zip(['front','side','back'],['正面','侧面','背面'])]
 t['images']=[ref(src,'ZL75 · 定妆原照'),ref(sheet,'ZL75 · 正侧背全身')]+angles
 t['studies']=dict(title='赵灵儿 · ZL75 定妆',note='第七轮原照为唯一人物母图。全身正面、侧面和背面均取自同一条试镜，过膝衣摆、白裤和绑带布鞋以试镜为准。',groups=[dict(label='六个角度',pictures=faces('A')),dict(label='六种表情',pictures=faces('E')),dict(label='全身定妆',pictures=angles)])
 for name,ids in [('仙灵岛',[(433,'雷下初见'),(443,'门边回望'),(456,'报上名字'),(460,'一言为定')]),('既不回头',[(485,'替他求情'),(522,'欲言又止'),(537,'听见承诺'),(544,'门前送别')]),('再相逢',[(594,'认出故人'),(624,'母亲的消息'),(649,'掌心火'),(686,'你叫我什么')]),('苏州',[(717,'喊不醒'),(725,'终于笑了'),(744,'银钗'),(797,'没问完的话')])]:
  if shots:t['studies']['groups'].append(dict(label=name,pictures=[ref(get(i),v)for i,v in ids]))
def article(html,web):
 s=html.replace('_arc_v5','_arc_v6').replace('cast_v5.zip','cast_v6.zip')
 i=s.index('<article id="c34"');j=s.index('</article>',i)
 r=s[i:j].split('</section>')[0]+'</section>'
 u=media(video) if web else 'c34/'+movie.name
 origin=media(src)if web else 'c34/ZL75.png'
 poster=media(view('front')) if web else 'c34/'+view('front').name
 r=re.sub('href="[^"]+\.mp4"','href="'+u+'"',r).replace('ZL60','ZL75').replace('旧版 ZL10 试镜','单独看视频').replace('旧版试镜原声','试镜原声')
 r=r.replace('</nav>',f'<a target="_blank" href="{origin}">定妆原照</a></nav>')
 r+=f'<video controls playsinline preload="metadata" poster="{poster}" src="{u}"></video>'
 return s[:i]+r+s[j:]
def evidence():
 assert sha(src)==read(w/'independent.json')['input']
 assert read(w/'angles.json')['source']==sha(video)
 assert '赵灵儿' in read(w/'transcript.json')['actual_transcription']['text']
 for k in ['front','side','back','views']:promote(w/'views'/view(k).name,view(k))
 promote(view('front'),li/(role+'.png'));promote(video,movie)
 packs()
 updateobj(cc,lambda b:setcard(card(b)))
 updateobj(nav,lambda b:b['casting']['c34'].update(label='赵灵儿 · 已定 ZL75 · 历次选角'))
 promote(src,casting/'v10/ZL75.png')
 for f in [casting/'index.json',casting/'v10/_internal/index.json']:
  def apply(x):
   r=next(v for v in x['roles']if v['character']==role)
   r['caption']='定版 ZL75 · 第七轮原照 · 保留历次选角'
   r['options']=[v for v in r['options'] if v['code']!='ZL75']
   for v in r['options']:
    if v['code']=='ZL60':v.update(trait='前版 · 灵犀',note='第五轮历史定妆，保留对照。')
   r['options'].insert(0,dict(code='ZL75',trait='已选 · 晴光',note='眼里先有笑意，鼻尖轻翘，嘴角舒展。',sha256=sha(src)))
  updateobj(f,apply)
 save(w/'decision.json',dict(selected='ZL75',source=rel(src),character=role,sha256=sha(src),decision='用户指定 ZL75 为唯一参考制作人物卡和视频，并更新故事板与参考图片。',time=ts(),artifacts={rel(f):sha(f)for f in [sheet,view('front'),view('side'),view('back'),li/(role+'.png'),movie,src]}))
 promote(w/'decision.json',casting/'selected/ZL75/selection.json')
 put(castweb,article(castweb.read_text(encoding='utf8'),True).replace('_arc_v6','_arc_v5').replace('cast_v6.zip','cast_v5.zip'))
 t=card(read(cc))
 put(li/(role+'.md'),f"""# 赵灵儿 · 仙灵岛少宫主 · ZL75

{t['summary']}

{t['evidence']}

> 我叫赵灵儿，你呢？

[定妆原照](赵灵儿表情对照第七轮/ZL75.png) · [六个角度](赵灵儿表情对照第八轮/angles.jpg) · [六种表情](赵灵儿表情对照第八轮/expressions.jpg) · [全身三视图](views/{sheet.name}) · [转身试镜]({movie.name}) · [人物卡]({home}) · [实机对照](_internal/game.png)

试镜只参考第七轮原照。原照以外的造型按试镜记录，宝蓝比甲过膝，白裤束脚，白布鞋系蓝带。正面、侧面和背面分别取自试镜的 2.40 秒、4.50 秒和 6.82 秒。试镜同期声独立保留，剧集配音沿用原版。
""")
if __name__=='__main__':evidence()
